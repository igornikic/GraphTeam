from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr
import bcrypt
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from db.neo4jdb import get_session

# JWT
SECRET_KEY = "your_super_secret_key_here"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 600

router = APIRouter(prefix="/auth", tags=["Auth"])

# Req/Res Models
class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str = "student"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: str
    name: str
    email: EmailStr
    role: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

# Helper functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def get_user_by_email(email: str):
    query = "MATCH (u:User {email:$email}) RETURN u"
    with get_session() as session:
        record = session.run(query, email=email).single()
        if record:
            u = dict(record["u"].items())
            u.pop("password", None)
            return u
        return None
    
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        role: str = payload.get("role")

        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        user = get_user_by_email(email)
        if not user:
            raise HTTPException(status_code=401, detail="User not found")

        return {"id": user["id"], "email": email, "role": role, "name": user["name"]}

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

def get_current_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return current_user

# Endpoints
@router.post("/register", response_model=Token)
def register(user: UserRegister):
    if get_user_by_email(user.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = hash_password(user.password)
    query = """
    CREATE (u:User {
        id: randomUUID(),
        name:$name,
        email:$email,
        password:$password,
        role:$role,
        createdAt: date()
    })
    RETURN u
    """
    with get_session() as session:
        record = session.run(
            query,
            name=user.name,
            email=user.email,
            password=hashed_password,
            role=user.role
        ).single()
        db_user = dict(record["u"].items())
        db_user.pop("password", None)

    token = create_access_token({"sub": db_user["email"], "role": db_user["role"]})
    return {"access_token": token, "token_type": "bearer", "user": db_user}

@router.post("/login", response_model=Token)
def login(user: UserLogin):
    db_user = get_user_by_email(user.email)
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    query = "MATCH (u:User {email:$email}) RETURN u.password AS password"
    with get_session() as session:
        record = session.run(query, email=user.email).single()
        hashed_pw = record["password"] if record else None

    if not hashed_pw or not verify_password(user.password, hashed_pw):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": db_user["email"], "role": db_user["role"]})
    return {"access_token": token, "token_type": "bearer", "user": db_user}

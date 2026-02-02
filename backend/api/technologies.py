from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from db.neo4jdb import get_session
from api.auth import get_current_user

router = APIRouter(prefix="/technologies", tags=["Technologies"])

# Req Models
class SkillCreate(BaseModel):
    name: str

@router.get("/" , status_code=status.HTTP_200_OK)
def list_technologies(current_user: dict = Depends(get_current_user)):
    query = "MATCH (t:Technology) RETURN t"
    with get_session() as session:
        return [dict(r["t"].items()) for r in session.run(query)]
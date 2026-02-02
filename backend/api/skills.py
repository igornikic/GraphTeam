from fastapi import APIRouter, Depends, status
from db.neo4jdb import get_session
from api.auth import get_current_user

router = APIRouter(prefix="/skills", tags=["Skills"])

@router.get("/", status_code=status.HTTP_200_OK)
def list_skills(current_user: dict = Depends(get_current_user)):
    query = "MATCH (s:Skill) RETURN s ORDER BY s.name"
    
    with get_session() as session:
        return [dict(r["s"].items()) for r in session.run(query)]

from fastapi import APIRouter, Depends, status
from db.neo4jdb import get_session
from api.auth import get_current_user

router = APIRouter(prefix="/courses", tags=["Courses"])

@router.get("/", status_code=status.HTTP_200_OK)
def list_courses(current_user=Depends(get_current_user)):
    query = "MATCH (c:Course) RETURN c"
    with get_session() as session:
        result = session.run(query)
        return [dict(r["c"]) for r in result]
    
@router.get("/my", status_code=status.HTTP_200_OK)
def list_user_courses(current_user=Depends(get_current_user)):
    query = """
    MATCH (u:User {id:$user})-[:ENROLLED_IN]->(c:Course)
    RETURN c
    """
    with get_session() as session:
        records = session.run(query, {"user": current_user["id"]})
        courses = [{"code": r["c"]["code"], "name": r["c"]["name"]} for r in records]
        return courses
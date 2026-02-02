from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from db.neo4jdb import get_session
from api.auth import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

class CourseAction(BaseModel):
    course_code: str

# Helper functions
def user_to_dict(u):
    # bez passworda
    return {
        "id": u["id"],
        "name": u["name"],
        "email": u["email"],
        "role": u["role"],
    }

@router.get("/me")
def me(current_user=Depends(get_current_user)):
    query = "MATCH (u:User {id:$id}) RETURN u"
    with get_session() as session:
        record = session.run(query, {"id": current_user["id"]}).single()
        return user_to_dict(record["u"])


@router.get("/me/courses")
def my_courses(current_user=Depends(get_current_user)):
    query = """
    MATCH (u:User {id:$user})-[:ENROLLED_IN]->(c:Course)
    RETURN c
    """
    with get_session() as session:
        result = session.run(query, {"user": current_user["id"]})
        return [dict(r["c"]) for r in result]

@router.get("/me/skills")
def my_skills(current_user=Depends(get_current_user)):
    query = """
    MATCH (u:User {id:$user})-[r:HAS_SKILL]->(s:Skill)
    RETURN s.name AS name, r.level AS level, r.since AS since
    """
    with get_session() as session:
        result = session.run(query, {"user": current_user["id"]})
        return [dict(r) for r in result]

@router.get("/me/teams")
def my_teams(current_user=Depends(get_current_user)):
    query = """
    MATCH (t:Team)-[r:HAS_MEMBER]->(u:User {id:$user})
    RETURN t, r.role AS role
    """
    with get_session() as session:
        result = session.run(query, {"user": current_user["id"]})
        teams = []
        for record in result:
            t = record["t"]
            teams.append({
                "id": t["id"],
                "team_name": t["name"],
                "project_title": t["projectTitle"],
                "description": t.get("description"),
                "min_size": t["minSize"],
                "max_size": t["maxSize"],
                "locked": t["locked"],
                "role": record["role"]
            })
        return teams

@router.post("/me/courses/enroll")
def enroll_course(data: CourseAction, current_user=Depends(get_current_user)):
    query = """
    MATCH (u:User {id:$user}), (c:Course {code:$course})
    MERGE (u)-[:ENROLLED_IN]->(c)
    RETURN c
    """
    with get_session() as session:
        record = session.run(
            query,
            {"user": current_user["id"], "course": data.course_code}
        ).single()
        if not record:
            raise HTTPException(400, "Course not found")
        return dict(record["c"])


@router.post("/me/courses/leave")
def leave_course(data: CourseAction, current_user=Depends(get_current_user)):
    query = """
    MATCH (u:User {id:$user})-[r:ENROLLED_IN]->(c:Course {code:$course})
    DELETE r
    RETURN c
    """
    with get_session() as session:
        record = session.run(
            query,
            {"user": current_user["id"], "course": data.course_code}
        ).single()
        if not record:
            raise HTTPException(400, "Not enrolled in course")
        return dict(record["c"])
    
# Invitations

@router.get("/me/invitations")
def my_invitations(current_user=Depends(get_current_user)):
    query = """
    MATCH (t:Team)-[:INVITED]->(u:User {id:$user})
    RETURN t
    """
    with get_session() as session:
        result = session.run(query, {"user": current_user["id"]})
        return [
            {
                "id": r["t"]["id"],
                "team_name": r["t"]["name"],
                "project_title": r["t"]["projectTitle"]
            }
            for r in result
        ]


@router.post("/me/invitations/{team_id}/accept")
def accept_invite(team_id: str, current_user=Depends(get_current_user)):
    query = """
    MATCH (t:Team {id:$team})-[i:INVITED]->(u:User {id:$user})
    DELETE i
    CREATE (t)-[:HAS_MEMBER {role:'MEMBER'}]->(u)
    RETURN t
    """
    with get_session() as session:
        record = session.run(query, {"team": team_id, "user": current_user["id"]}).single()
        if not record:
            raise HTTPException(400, "Invitation not found")
        return {"detail": "Joined team"}


@router.post("/me/invitations/{team_id}/decline")
def decline_invite(team_id: str, current_user=Depends(get_current_user)):
    query = """
    MATCH (t:Team {id:$team})-[i:INVITED]->(u:User {id:$user})
    DELETE i
    """
    with get_session() as session:
        session.run(query, {"team": team_id, "user": current_user["id"]})
        return {"detail": "Invitation declined"}

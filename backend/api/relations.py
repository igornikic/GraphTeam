from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, validator
from db.neo4jdb import get_session
from api.auth import get_current_user

router = APIRouter(prefix="/relations", tags=["Relations"])

# Req Models

class UserSkillRelation(BaseModel):
    user_id: str
    skill_name: str
    level: int
    since: int

    @validator("level")
    def validate_level(cls, v):
        if v < 1 or v > 10:
            raise ValueError("Level must be between 1 and 10")
        return v

class CollaborationCreate(BaseModel):
    from_user: str
    to_user: str
    times: int

    @validator("times")
    def validate_times(cls, v):
        if v < 1:
            raise ValueError("Times must be >= 1")
        return v

# Endpoints

@router.post("/user-skill")
def add_skill_to_user(data: UserSkillRelation, current_user: dict = Depends(get_current_user)):
    if current_user["id"] != data.user_id:
        raise HTTPException(403, "Cannot add skills to other users")

    query = """
    MATCH (u:User {id:$user_id})
    MATCH (s:Skill {name:$skill})
    MERGE (u)-[r:HAS_SKILL]->(s)
    SET r.level = $level,
        r.since = $since
    RETURN u { .id, .name, .email, .role } AS user,
           r.level AS level,
           r.since AS since,
           s.name AS skill
    """
    with get_session() as session:
        record = session.run(
            query,
            user_id=data.user_id,
            skill=data.skill_name,
            level=data.level,
            since=data.since
        ).single()

        if not record:
            raise HTTPException(400, "Skill or User not found")

        return record
from fastapi import APIRouter, HTTPException, Depends, status
from neo4j.exceptions import ConstraintError
from pydantic import BaseModel, Field
from enum import Enum

from db.neo4jdb import get_session
from api.auth import get_current_admin

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(get_current_admin)])

# Enums
class UserRole(str, Enum):
    admin = "admin"
    user = "student"

# Req models
class SkillCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)

class TechnologyCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)

class CourseCreate(BaseModel):
    code: str = Field(..., min_length=2, max_length=20)
    name: str = Field(..., min_length=2, max_length=100)

class RoleUpdate(BaseModel):
    role: UserRole

# Helper functions
def user_to_dict(u):
    # bez passworda
    return {
        "id": u["id"],
        "name": u["name"],
        "email": u["email"],
        "role": u["role"],
    }

# Skills
@router.post("/skills", status_code=status.HTTP_201_CREATED)
def create_skill(skill: SkillCreate):
    query = """
    CREATE (s:Skill {name: $name})
    RETURN s
    """

    try:
        with get_session() as session:
            result = session.run(query, name=skill.name).single()
            node = result["s"]
            return node["name"]

    except ConstraintError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Skill '{skill.name}' already exists"
        )
    
@router.delete("/skills/{name}", status_code=status.HTTP_200_OK)
def delete_skill(name: str):
    query = """
    MATCH (s:Skill {name:$name})
    WITH s
    DETACH DELETE s
    RETURN s
    """

    with get_session() as session:
        result = session.run(query, name=name).single()

        if not result:
            raise HTTPException(status_code=404, detail="Skill not found")

        return {"detail": f"Skill '{name}' deleted"}

# Technologies
@router.post("/technologies", status_code=status.HTTP_201_CREATED)
def create_technology(tech: TechnologyCreate):
    query = """
    CREATE (t:Technology {name:$name})
    RETURN t
    """
    try:
        with get_session() as session:
            result = session.run(query, name=tech.name).single()
            node = result["t"]
            return node["name"]

    except ConstraintError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Technology '{tech.name}' already exists"
        )


@router.delete("/technologies/{name}", status_code=status.HTTP_200_OK)
def delete_technology(name: str):
    query = """
    MATCH (t:Technology {name:$name})
    WITH t
    DETACH DELETE t
    RETURN t
    """

    with get_session() as session:
        result = session.run(query, name=name).single()

        if not result:
            raise HTTPException(status_code=404, detail="Technology not found")

        return {"detail": f"Technology '{name}' deleted"}


# Courses
@router.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course: CourseCreate):
    query = """
    CREATE (c:Course {code:$code, name:$name})
    RETURN c
    """

    try:
        with get_session() as session:
            result = session.run(
                query,
                code=course.code,
                name=course.name
            ).single()

            node = result["c"]
            return {
                "code": node["code"],
                "name": node["name"]
            }

    except ConstraintError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Course '{course.code}' already exists"
        )


@router.delete("/courses/{code}", status_code=status.HTTP_200_OK)
def delete_course(code: str):
    query = """
    MATCH (c:Course {code:$code})
    WITH c
    DETACH DELETE c
    RETURN c
    """

    with get_session() as session:
        result = session.run(query, code=code).single()

        if not result:
            raise HTTPException(status_code=404, detail="Course not found")

        return {"detail": f"Course '{code}' deleted"}


# Users 
@router.get("/users/")
def list_users(admin=Depends(get_current_admin)):
    query = "MATCH (u:User) RETURN u"
    with get_session() as session:
        return [
            user_to_dict(record["u"])
            for record in session.run(query)
        ]
    
@router.delete("/users/{user_id}", status_code=status.HTTP_200_OK)
def delete_user(user_id: str):
    query = """
    MATCH (u:User {id:$id})
    WITH u
    DETACH DELETE u
    RETURN u
    """

    with get_session() as session:
        result = session.run(query, id=user_id).single()

        if not result:
            raise HTTPException(status_code=404, detail="User not found")

        return {"detail": f"User '{user_id}' deleted"}

@router.patch("/users/{user_id}/role", status_code=status.HTTP_200_OK)
def change_user_role(user_id: str, update: RoleUpdate):
    query = """
    MATCH (u:User {id:$id})
    SET u.role = $role
    RETURN u
    """

    with get_session() as session:
        result = session.run(
            query,
            id=user_id,
            role=update.role.value
        ).single()

        if not result:
            raise HTTPException(status_code=404, detail="User not found")

        node = result["u"]
        return {
            "id": node["id"],
            "role": node["role"]
        }


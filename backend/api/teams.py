from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, validator
from db.neo4jdb import get_session
from api.auth import get_current_user
from uuid import uuid4
from typing import List

router = APIRouter(prefix="/teams", tags=["Teams"])

# Req Models
class RequiredSkill(BaseModel):
    name: str
    min_level: int

class TeamCreate(BaseModel):
    course_code: str
    team_name: str
    project_title: str
    description: str | None = None
    min_size: int
    max_size: int
    technologies: list[str]
    required_skills: list[RequiredSkill] = []

    @validator("max_size")
    def check_sizes(cls, v, values):
        if "min_size" in values and v < values["min_size"]:
            raise ValueError("max_size must be >= min_size")
        return v

# Helper functions
def team_to_dict(t):
    return {
        "id": t["id"],
        "team_name": t["name"],
        "project_title": t["projectTitle"],
        "locked": t["locked"],
        "min_size": t["minSize"],
        "max_size": t["maxSize"],
        "course": {"code": t.get("courseCode"), "name": t.get("courseName")}  # dodato
    }
    
def is_leader(session, team_id: str, user_id: str) -> bool:
    query = """
    MATCH (t:Team {id:$team})-[:HAS_MEMBER {role:'LEADER'}]->(u:User {id:$user})
    RETURN u
    """
    return session.run(query, {"team": team_id, "user": user_id}).single() is not None

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_team(data: TeamCreate, current_user=Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(403, "Only students can create teams")

    team_id = str(uuid4())

    # Filter tehnologija
    techs = list(set([t.strip() for t in data.technologies if t.strip()]))
    if not techs:
        raise HTTPException(400, "At least one technology must be selected")

    # Filter skillova
    skill_map = {}
    for s in data.required_skills:
        if s.name.strip():
            lvl = max(1, min(5, s.min_level))
            skill_map[s.name.strip()] = lvl
    skills = [{"name": k, "min_level": v} for k, v in skill_map.items()]
    if not skills:
        raise HTTPException(400, "At least one required skill must be selected")


    # Filtriraj duplikate tehnologija
    techs = list(set([t.strip() for t in data.technologies if t.strip()]))

    # Filtriraj skillove i ogranici level na 1-5
    skill_map = {}
    for s in data.required_skills:
        if s.name.strip():
            lvl = max(1, min(5, s.min_level))
            skill_map[s.name.strip()] = lvl
    skills = [{"name": k, "min_level": v} for k, v in skill_map.items()]

    query = """
    // Kreiranje tima
    MATCH (c:Course {code: $course})
    CREATE (t:Team {
        id: $id,
        name: $team_name,
        projectTitle: $project_title,
        description: $description,
        minSize: $min_size,
        maxSize: $max_size,
        locked: false,
        createdAt: date()
    })
    CREATE (t)-[:FOR_COURSE]->(c)
    WITH t

    // Dodavanje lidera
    MATCH (u:User {id: $user})
    CREATE (t)-[:HAS_MEMBER {role:'LEADER'}]->(u)
    WITH t

    // Dodavanje tehnologija
    UNWIND $techs AS tech_name
    MATCH (tech:Technology {name: tech_name})
    CREATE (t)-[:USES]->(tech)
    WITH t

    // Dodavanje required skillova
    UNWIND $skills AS rs
    MATCH (s:Skill {name: rs.name})
    CREATE (t)-[:REQUIRES_SKILL {minLevel: rs.min_level}]->(s)

    RETURN t
    """

    with get_session() as session:
        record = session.run(
            query,
            {
                "id": team_id,
                "user": current_user["id"],
                "course": data.course_code,
                "team_name": data.team_name,
                "project_title": data.project_title,
                "description": data.description,
                "min_size": data.min_size,
                "max_size": data.max_size,
                "techs": techs,
                "skills": skills,
            },
        ).single()

        if not record:
            raise HTTPException(400, "Failed to create team. Check course and techs.")

        return {
            "id": team_id,
            "team_name": data.team_name,
            "project_title": data.project_title,
            "description": data.description,
            "min_size": data.min_size,
            "max_size": data.max_size,
            "course_code": data.course_code,
            "technologies": techs,
            "required_skills": skills,
        }

@router.get("/")
def list_teams(current_user=Depends(get_current_user)):
    """
    Lista svih timova - dostupno studentima i adminima
    """
    query = """
    MATCH (t:Team)-[:FOR_COURSE]->(c:Course)
    RETURN t, c
    """
    with get_session() as session:
        records = session.run(query)
        teams = []
        for r in records:
            t = r["t"]
            c = r["c"]
            d = team_to_dict(t)
            d["course"] = {"code": c["code"], "name": c["name"]}
            teams.append(d)
        return teams

@router.get("/{team_id}")
def get_team(team_id: str, current_user=Depends(get_current_user)):
    query = """
    MATCH (t:Team {id:$team})-[:FOR_COURSE]->(c:Course)
    OPTIONAL MATCH (t)-[m:HAS_MEMBER]->(u:User)
    OPTIONAL MATCH (t)-[rs:REQUIRES_SKILL]->(s:Skill)
    RETURN t, c,
           collect(DISTINCT {
             id: u.id,
             name: u.name,
             role: m.role
           }) AS members,
           collect(DISTINCT {
             name: s.name,
             min_level: rs.minLevel
           }) AS required_skills
    """
    with get_session() as session:
        record = session.run(query, {"team": team_id}).single()
        if not record:
            raise HTTPException(404, "Team not found")

        team = record["t"]
        course = record["c"]

        return {
            "id": team["id"],
            "team_name": team["name"],
            "project_title": team["projectTitle"],
            "description": team.get("description"),
            "min_size": team["minSize"],
            "max_size": team["maxSize"],
            "locked": team["locked"],
            "course": {"code": course["code"], "name": course["name"]},  # dodato
            "members": [m for m in record["members"] if m["id"] is not None],
            "required_skills": [s for s in record["required_skills"] if s["name"]],
        }

# Join Team
@router.post("/{team_id}/join")
def join_team(team_id: str, current_user=Depends(get_current_user)):
    query = """
    MATCH (t:Team {id: $team})
    WHERE t.locked = false

    MATCH (u:User {id: $user})-[:ENROLLED_IN]->(:Course)<-[:FOR_COURSE]-(t)
    WHERE NOT (t)-[:HAS_MEMBER]->(u)

    // Provera kapaciteta 
    WITH t, u
    MATCH (t)
    OPTIONAL MATCH (t)-[:HAS_MEMBER]->(m)
    WITH t, u, COUNT(m) AS members
    WHERE members < t.maxSize

    // Provera skilova
    OPTIONAL MATCH (t)-[r:REQUIRES_SKILL]->(req:Skill)
    WITH t, u, collect({needed: r.minLevel, actual: [(u)-[s:HAS_SKILL]->(req) | s.level][0]}) AS skill_checks

    // Za svaki element liste, ako needed postoji mora postojati actual koji je > ili =
    WHERE ALL(check IN skill_checks WHERE 
        check.needed IS NULL OR 
        (check.actual IS NOT NULL AND check.actual >= check.needed)
    )

    CREATE (t)-[:HAS_MEMBER {role:'MEMBER'}]->(u)
    RETURN t
    """
    

    with get_session() as session:
        record = session.run(query, {"team": team_id, "user": current_user["id"]}).single()
        if not record:
            raise HTTPException(400, "Team is full, locked, already member, not enrolled, or skills not met")

        return team_to_dict(record["t"])


# Lock Team
@router.post("/{team_id}/lock")
def lock_team(team_id: str, current_user=Depends(get_current_user)):
    with get_session() as session:
        if current_user["role"] != "admin" and not is_leader(session, team_id, current_user["id"]):
            raise HTTPException(403, "Only leader or admin can lock team")

        record = session.run(
            """
            MATCH (t:Team {id:$team})
            SET t.locked = true
            RETURN t
            """,
            {"team": team_id},
        ).single()

        if not record:
            raise HTTPException(404, "Team not found")
        
        # Create colab relation
        session.run(
            """
            MATCH (t:Team {id:$team})-[:HAS_MEMBER]->(u1:User)
            MATCH (t)-[:HAS_MEMBER]->(u2:User)
            WHERE u1.id < u2.id
            MERGE (u1)-[r:COLLABORATED_WITH]->(u2)
            SET r.times = coalesce(r.times, 0) + 1,
                r.lastDate = date()
            """,
            {"team": team_id},
        )

        return team_to_dict(record["t"])

# Remove Member
@router.post("/{team_id}/remove/{user_id}")
def remove_member(team_id: str, user_id: str, current_user=Depends(get_current_user)):
    with get_session() as session:
        if current_user["role"] != "admin" and not is_leader(session, team_id, current_user["id"]):
            raise HTTPException(403, "Only leader or admin can remove members")

        record = session.run(
            """
            MATCH (t:Team {id:$team})-[r:HAS_MEMBER]->(u:User {id:$user})
            WHERE r.role <> 'LEADER'
            DELETE r
            RETURN t
            """,
            {"team": team_id, "user": user_id},
        ).single()

        if not record:
            raise HTTPException(400, "User is not a member of this team")

        return team_to_dict(record["t"])

# Leave Team
@router.post("/{team_id}/leave")
def leave_team(team_id: str, current_user=Depends(get_current_user)):
    query = """
    MATCH (t:Team {id:$team})-[r:HAS_MEMBER]->(u:User {id:$user})
    RETURN t, r.role AS role
    """
    with get_session() as session:
        record = session.run(query, {"team": team_id, "user": current_user["id"]}).single()
        
        if not record:
            raise HTTPException(400, "You are not a member of this team")
        
        if record["role"] == "LEADER":
            raise HTTPException(400, "Leader cannot leave the team")
        
        session.run(
            """
            MATCH (t:Team {id:$team})-[r:HAS_MEMBER]->(u:User {id:$user})
            DELETE r
            """,
            {"team": team_id, "user": current_user["id"]}
        )
        
        return team_to_dict(record["t"])


# Delete Team
@router.delete("/{team_id}")
def delete_team(team_id: str, current_user=Depends(get_current_user)):
    with get_session() as session:
        if current_user["role"] != "admin" and not is_leader(session, team_id, current_user["id"]):
            raise HTTPException(403, "Only leader or admin can delete team")

        session.run("MATCH (t:Team {id:$team}) DETACH DELETE t", {"team": team_id})
        return {"detail": "Team deleted"}

# Invite User to Team
@router.post("/{team_id}/invite/{user_id}")
def invite_user(team_id: str, user_id: str, current_user=Depends(get_current_user)):
    with get_session() as session:
        if current_user["role"] != "admin" and not is_leader(session, team_id, current_user["id"]):
            raise HTTPException(403, "Only leader or admin can invite users")

        query = """
        MATCH (t:Team {id:$team}), (u:User {id:$user})
        OPTIONAL MATCH (t)-[:HAS_MEMBER]->(u)
        WITH t, u
        WHERE u IS NOT NULL
        AND NOT (t)-[:HAS_MEMBER]->(u)
        MERGE (t)-[:INVITED]->(u)
        RETURN u
        """

        record = session.run(
            query,
            {"team": team_id, "user": user_id}
        ).single()

        if not record:
            raise HTTPException(400, "User already in team or does not exist")

        return {"detail": "User invited"}

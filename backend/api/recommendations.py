from fastapi import APIRouter, Depends
from db.neo4jdb import get_session
from api.auth import get_current_user

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])

# Recommends users based on the number of shared skills
@router.get("/by-skills/{user_id}")
def find_users_with_shared_skills(user_id: str, limit: int = 5, current_user: dict = Depends(get_current_user)):
    query = """
    MATCH (u:User {id:$user_id})-[:HAS_SKILL]->(s)<-[r:HAS_SKILL]-(other:User)
    WHERE u <> other AND other.role <> 'admin'
    RETURN other { .id, .name, .email } AS user,
           count(s) AS common_skills
    ORDER BY common_skills DESC
    LIMIT $limit
    """
    with get_session() as session:
        result = session.run(query, user_id=user_id, limit=limit)
        return [dict(r.items()) for r in result]

# Recommends users based on previous team collaborations
@router.get("/by-teams/")
def find_users_with_shared_teams(limit: int = 5, current_user=Depends(get_current_user)):
    query = """
    MATCH (me:User {id:$user_id})-[r:COLLABORATED_WITH]-(other:User)
    WHERE me <> other AND other.role <> 'admin'
    RETURN other { .id, .name, .email } AS user,
           sum(r.times) AS shared_teams
    ORDER BY shared_teams DESC
    LIMIT $limit
    """
    with get_session() as session:
        result = session.run(query, user_id=current_user["id"], limit=limit)
        return [dict(r.items()) for r in result]


# Returns collaboration paths explaining how two users are connected
@router.get("/colab-path/{user_a}/{user_b}")
def find_collab_paths_between_users(user_a: str, user_b: str, current_user: dict = Depends(get_current_user)):
    query = """
    MATCH path = (a:User {id:$a})-[:COLLABORATED_WITH*1..2]-(b:User {id:$b})
    RETURN path
    """
    with get_session() as session:
        result = session.run(query, a=user_a, b=user_b)
        return [r["path"] for r in result]

# Recommends users by total skill level score
@router.get("/by-skill-level/{user_id}")
def find_users_by_shared_skill_levels(user_id: str, limit: int = 5, current_user: dict = Depends(get_current_user)):
    query = """
    MATCH (u:User {id:$user_id})-[:HAS_SKILL]->(s)<-[r:HAS_SKILL]-(other:User)
    WHERE u <> other AND other.role <> 'admin'
    RETURN other { .id, .name, .email } AS user,
           sum(r.level) AS score
    ORDER BY score DESC
    LIMIT $limit
    """
    with get_session() as session:
        result = session.run(query, user_id=user_id, limit=limit)
        return [dict(r.items()) for r in result]

# Finds users whose skills best match a teams requirements
@router.get("/users-for-team/{team_id}")
def find_users_matching_team_requirements(
    team_id: str,
    limit: int = 5,
    current_user=Depends(get_current_user),
):
    query = """
    // 1. Pronalazenje tima i njegovih zahteva
    MATCH (t:Team {id:$team})
    MATCH (t)-[req:REQUIRES_SKILL]->(s:Skill)
    MATCH (t)-[:FOR_COURSE]->(c:Course)
    WITH t, c, collect({skill:s, min:req.minLevel}) AS reqs, 
         count(req) AS total_required

    // Pronalazenje korisnika na istom kursu
    MATCH (u:User)-[:ENROLLED_IN]->(c)
    
    // Ne preporucuj admine, clanove tima
    WHERE NOT (t)-[:HAS_MEMBER]->(u) 
      AND u.role <> 'admin' 
      AND u.id <> $current_user_id

    // 3. Provera vestina
    OPTIONAL MATCH (u)-[has:HAS_SKILL]->(s2:Skill)
    WITH u, reqs, total_required,
        sum(
        CASE 
            WHEN any(r IN reqs WHERE r.skill = s2 AND has.level >= r.min) 
            THEN 1 
            ELSE 0 
        END
        ) AS matched

    // 4. Filtriranje onih koji imaju bar jedan match i racunanje scora
    WHERE matched > 0

    RETURN u {
        .id,
        .name,
        .email,
        .role
    } AS user,
    matched,
    total_required,
    toFloat(matched) / total_required AS score

    ORDER BY score DESC
    LIMIT $limit
    """

    with get_session() as session:
        result = session.run(
            query,
            team=team_id,
            limit=limit,
            current_user_id=current_user["id"],
        )
        return [dict(r) for r in result]
    
# Finds teams that best match a users skill set
@router.get("/teams-for-user/{user_id}")
def find_teams_matching_user_skills(
    user_id: str,
    limit: int = 5,
    current_user=Depends(get_current_user),
):
    query = """
    MATCH (u:User {id: $user})
    // Povezujemo korisnika sa timovima na istom kursu koji nisu zakljucani
    MATCH (u)-[:ENROLLED_IN]->(c:Course)<-[:FOR_COURSE]-(t:Team)
    WHERE t.locked = false AND NOT (t)-[:HAS_MEMBER]->(u)

    // Izvlacimo zahteve tima
    MATCH (t)-[req:REQUIRES_SKILL]->(s:Skill)
    OPTIONAL MATCH (u)-[has:HAS_SKILL]->(s)

    WITH t,
        count(req) AS total_required,
        sum(
        CASE
            WHEN has IS NOT NULL AND has.level >= req.minLevel THEN 1
            ELSE 0
        END
        ) AS matched

    // Korisnik mora da ispunjava sve zahteve tima
    WHERE total_required > 0 AND matched = total_required

    RETURN t {
        .id,
        .name,
        .projectTitle,
        .minSize,
        .maxSize,
        .status,
        .locked
    } AS team,
    matched,
    total_required,
    1.0 AS score

    ORDER BY t.name ASC 
    LIMIT $limit
    """
    with get_session() as session:
        result = session.run(
            query,
            user=user_id,
            limit=limit,
        )
        return [dict(r) for r in result]
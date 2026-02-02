from neo4j import GraphDatabase
import bcrypt

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "12345678")

driver = GraphDatabase.driver(URI, auth=AUTH)

def run(query, params=None):
    with driver.session() as session:
        session.run(query, params or {})

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

# Reset 

def clear_db():
    run("MATCH (n) DETACH DELETE n")

def create_indexes():
    run("CREATE INDEX IF NOT EXISTS FOR (u:User) ON (u.id)")
    run("CREATE INDEX IF NOT EXISTS FOR (t:Team) ON (t.id)")

# Nodes

def create_nodes():
    users = [
        ("u1","Ana","admin","ana@example.com","pass1"),
        ("u2","Marko","admin","marko@example.com","pass2"),
        ("u3","Ivana","student","ivana@example.com","pass3"),
        ("u4","Nikola","student","nikola@example.com","pass4"),
        ("u5","Jelena","student","jelena@example.com","pass5"),
        ("u6","Petar","student","petar@example.com","pass6"),
        ("u7","Milan","student","milan@example.com","pass7"),
        ("u8","Sara","student","sara@example.com","pass8"),
    ]

    for u in users:
        run("""
        CREATE (:User {
            id:$id, name:$name, email:$email,
            role:$role, password:$password,
            createdAt:date()
        })
        """, {
            "id": u[0],
            "name": u[1],
            "role": u[2],
            "email": u[3],
            "password": hash_password(u[4])
        })

    run("""
    UNWIND ['Python','React','Neo4j','Docker','ML','UX', 'Time management', 'Problem solving', 'Leadership', 'Communication'] AS s
    CREATE (:Skill {name:s})
    """)

    run("""
    UNWIND ['React','FastAPI','Neo4j','Docker'] AS t
    CREATE (:Technology {name:t})
    """)

    run("""
    CREATE (:Course {code:'CS101', name:'Algorithms'}),
           (:Course {code:'CS102', name:'Databases'})
    """)

# Relations

def create_relationships():
    run("""
    MATCH (u:User),(s:Skill)
    WHERE
      (u.id='u1' AND s.name IN ['ML','Docker', 'Python']) OR
      (u.id='u3' AND s.name IN ['ML','Python']) OR
      (u.id='u4' AND s.name IN ['Docker','Neo4j']) OR
      (u.id='u5' AND s.name IN ['ML','UX']) OR
      (u.id='u6' AND s.name IN ['UX','React']) OR
      (u.id='u7' AND s.name IN ['Python','React']) OR
      (u.id='u8' AND s.name IN ['Docker','React'])
    CREATE (u)-[:HAS_SKILL {level:4, since:2021}]->(s)
    """)

def enroll_students():
    run("""
    MATCH (u:User {role:'student'}),(c:Course)
    WHERE
      (u.id IN ['u3','u4','u5'] AND c.code='CS102')
      OR
      (u.id IN ['u6','u7','u8'] AND c.code='CS101')
    CREATE (u)-[:ENROLLED_IN]->(c)
    """)

# Teams 

def create_teams():
    # TEAM 1
    run("""
    MATCH (c:Course {code:'CS102'})
    MATCH (u:User {id:'u3'})
    CREATE (t:Team {
        id:'team1',
        name:'Graph Masters',
        projectTitle:'Team Matcher',
        description:'Neo4j powered recommender system',
        minSize:2,
        maxSize:4,
        locked:false,
        createdAt:date()
    })
    CREATE (t)-[:FOR_COURSE]->(c)
    CREATE (t)-[:HAS_MEMBER {role:'LEADER'}]->(u)
    """)

    run("""
    MATCH (t:Team {id:'team1'})
    UNWIND ['Neo4j','FastAPI'] AS tech
    MATCH (tec:Technology {name:tech})
    CREATE (t)-[:USES]->(tec)
    """)

    run("""
    MATCH (t:Team {id:'team1'})
    UNWIND [
        {name:'Python', min:3},
        {name:'ML', min:2},
        {name:'Neo4j', min:2}
    ] AS rs
    MATCH (s:Skill {name:rs.name})
    CREATE (t)-[:REQUIRES_SKILL {minLevel:rs.min}]->(s)
    """)

    # TEAM 2
    run("""
    MATCH (c:Course {code:'CS101'})
    MATCH (u:User {id:'u6'})
    CREATE (t:Team {
        id:'team2',
        name:'Frontend Ninjas',
        projectTitle:'UI Platform',
        description:'React focused frontend project',
        minSize:2,
        maxSize:5,
        locked:false,
        createdAt:date()
    })
    CREATE (t)-[:FOR_COURSE]->(c)
    CREATE (t)-[:HAS_MEMBER {role:'LEADER'}]->(u)
    """)

    run("""
    MATCH (t:Team {id:'team2'})
    UNWIND ['React'] AS tech
    MATCH (tec:Technology {name:tech})
    CREATE (t)-[:USES]->(tec)
    """)

    run("""
    MATCH (t:Team {id:'team2'})
    UNWIND [
        {name:'React', min:3},
        {name:'UX', min:2}
    ] AS rs
    MATCH (s:Skill {name:rs.name})
    CREATE (t)-[:REQUIRES_SKILL {minLevel:rs.min}]->(s)
    """)

    # TEAM 3
    run("""
    MATCH (c:Course {code:'CS102'})
    MATCH (u:User {id:'u4'})
    CREATE (t:Team {
        id:'team3',
        name:'Data Wizards',
        projectTitle:'ML Analytics',
        description:'Machine learning and data pipelines',
        minSize:2,
        maxSize:4,
        locked:false,
        createdAt:date()
    })
    CREATE (t)-[:FOR_COURSE]->(c)
    CREATE (t)-[:HAS_MEMBER {role:'LEADER'}]->(u)
    """)

    run("""
    MATCH (t:Team {id:'team3'})
    UNWIND ['Python','Docker'] AS tech
    MATCH (tec:Technology {name:tech})
    CREATE (t)-[:USES]->(tec)
    """)

    run("""
    MATCH (t:Team {id:'team3'})
    UNWIND [
        {name:'Python', min:3},
        {name:'ML', min:3}
    ] AS rs
    MATCH (s:Skill {name:rs.name})
    CREATE (t)-[:REQUIRES_SKILL {minLevel:rs.min}]->(s)
    """)

    # TEAM 4
    run("""
    MATCH (c:Course {code:'CS102'})
    MATCH (leader:User {id:'u3'})
    MATCH (tech:Technology {name:'Neo4j'})
    CREATE (team:Team {
        id:'team4',
        name:'AI Pioneers',
        projectTitle:'Smart Recommender',
        description:'Neo4j and ML project',
        minSize:2,
        maxSize:4,
        locked:false,
        createdAt:date()
    })
    CREATE (team)-[:FOR_COURSE]->(c)
    CREATE (team)-[:HAS_MEMBER {role:'LEADER'}]->(leader)
    CREATE (team)-[:USES]->(tech)
    """)

    run("""
    MATCH (team:Team {id:'team4'})
    UNWIND ['u4','u5'] AS uid
    MATCH (u:User {id:uid})
    CREATE (team)-[:HAS_MEMBER {role:'MEMBER'}]->(u)
    """)

    # Ovo kreira COLLABORATED_WITH za sve clanove svakog tima
    run("""
    MATCH (t:Team)-[:HAS_MEMBER]->(u1)
    MATCH (t)-[:HAS_MEMBER]->(u2)
    WHERE u1.id < u2.id
    MERGE (u1)-[r:COLLABORATED_WITH]->(u2)
    SET r.times = coalesce(r.times,0)+1,
        r.lastDate = date()
    SET t.locked = true
    """)

# Constraints

def add_constraints():
    run("""
    CREATE CONSTRAINT skill_name_unique
    IF NOT EXISTS
    FOR (s:Skill)
    REQUIRE s.name IS UNIQUE
    """)

    run("""
    CREATE CONSTRAINT tech_name_unique
    IF NOT EXISTS
    FOR (t:Technology)
    REQUIRE t.name IS UNIQUE
    """)

    run("""
    CREATE CONSTRAINT course_code_unique
    IF NOT EXISTS
    FOR (c:Course)
    REQUIRE c.code IS UNIQUE
    """)

# Main 

if __name__ == "__main__":
    clear_db()
    create_indexes()
    create_nodes()
    create_relationships()
    enroll_students()
    create_teams()
    add_constraints()
    driver.close()
    print("✅ Database seeded with realistic test data (with team-based collaborations)")

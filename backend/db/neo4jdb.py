from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "12345678")

driver = GraphDatabase.driver(
    URI,
    auth=AUTH
)

def get_session():
    return driver.session()

def close_driver():
    driver.close()

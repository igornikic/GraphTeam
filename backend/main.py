from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from db.neo4jdb import close_driver

from api.test import router as test_router
from api.users import router as users_router
from api.teams import router as teams_router
from api.relations import router as relations_router
from api.courses import router as courses_router
from api.technologies import router as technologies_router
from api.skills import router as skills_router
from api.recommendations import router as recommendations_router
from api.admin import router as admin_router
from api.auth import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    close_driver()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(test_router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(skills_router)
app.include_router(courses_router)
app.include_router(technologies_router)
app.include_router(relations_router)
app.include_router(recommendations_router)
app.include_router(teams_router)
app.include_router(admin_router)

@app.on_event("shutdown")
def shutdown_event():
    close_driver()
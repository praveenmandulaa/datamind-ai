from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    auth,
    database,
    health,
    users,
    workspaces,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(database.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(workspaces.router)
api_router.include_router(admin.router)

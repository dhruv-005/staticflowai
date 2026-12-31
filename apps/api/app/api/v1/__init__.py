"""StaticFlowAI API v1 Router"""

from fastapi import APIRouter

v1_router = APIRouter(prefix="/v1", tags=["v1"])
from app.api.v1.requirement_ingestion import router as requirement_ingestion_router

# Include authentication routes
from app.api.v1.auth import router as auth_router
from app.api.v1.projects import router as projects_router
v1_router.include_router(auth_router, prefix="/auth", tags=["auth"])
v1_router.include_router(projects_router, prefix="/projects", tags=["projects"])
v1_router.include_router(auth_router, prefix="/auth", tags=["auth"])
v1_router.include_router(requirement_ingestion_router, prefix="/requirement-ingestion", tags=["generation"])

# Include organization routes
from app.api.v1.organizations import router as organizations_router
v1_router.include_router(organizations_router, prefix="/organizations", tags=["organizations"])
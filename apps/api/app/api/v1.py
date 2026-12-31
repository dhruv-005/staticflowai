from fastapi import APIRouter
try:
    from app.api.v1 import router as requirement_ingestion_router
    v1_router = APIRouter()
    v1_router.include_router(requirement_ingestion_router, prefix="/generation", tags=["generation"])
    from app.api.v1.auth import router as auth_router
    v1_router.include_router(auth_router, prefix="/auth", tags=["auth"])
    from app.api.v1.projects import router as projects_router
    v1_router.include_router(projects_router, prefix="/projects", tags=["projects"])
    from app.api.v1.orginations import router as organizations_router
    v1_router.include_router(organizations_router, prefix="/organizations", tags=["organizations"])

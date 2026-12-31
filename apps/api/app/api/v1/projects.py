"""StaticFlowAI Project Management v1"""

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.auth.schemas import UserProfile
from app.auth.service import AuthenticationService, get_auth_service
from app.core.dependencies import get_db
from app.core.logging import get_logger
from app.rbac import check_organization_ownership, check_organization_membership
from apps.api.app.models import User, Organization, OrganizationMembership, Project
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/projects", tags=["projects"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


@router.post("/{organization_id}", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_project(
    organization_id: str,
    payload: dict,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Create a new project under an organization."""
    name = payload.get("name")
    description = payload.get("description", "")
    
    if not name:
        raise ValidationError(
            code="VALIDATION_ERROR",
            message="Project name is required",
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    # Verify organization membership
    if not check_organization_membership(current_user_id, organization_id, db):
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of this organization",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Verify organization ownership for project creation
    if not check_organization_ownership(current_user_id, organization_id, db):
        raise ValidationError(
            code="ORGANIZATION_OWNER_REQUIRED",
            message="Only organization owners can create projects",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Create project
    project = Project(
        name=name,
        description=description,
        organization_id=uuid.UUID(organization_id),
        is_active=True,
        created_by=uuid.UUID(current_user_id),
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    
    return {
        "id": str(project.id),
        "name": project.name,
        "description": project.description,
        "organization_id": str(project.organization_id),
        "is_active": project.is_active,
        "created_at": project.created_at.isoformat() if project.created_at else None,
        "updated_at": project.updated_at.isoformat() if project.updated_at else None,
    }


@router.get("/{organization_id}", response_model=list[dict])
async def list_projects(
    organization_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """List projects under an organization."""
    # Verify organization membership
    if not check_organization_membership(current_user_id, organization_id, db):
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of this organization",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Get projects under the organization
    projects = db.query(Project).filter(
        Project.organization_id == uuid.UUID(organization_id),
        Project.is_active == True
    ).all()
    
    result = []
    for project in projects:
        result.append({
            "id": str(project.id),
            "name": project.name,
            "description": project.description,
            "organization_id": str(project.organization_id),
            "is_active": project.is_active,
            "created_at": project.created_at.isoformat() if project.created_at else None,
            "updated_at": project.updated_at.isoformat() if project.updated_at else None,
        })
    
    return result


@router.get("/{project_id}", response_model=dict)
async def retrieve_project(
    project_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Retrieve a project by ID."""
    project = db.query(Project).filter(Project.id == uuid.UUID(project_id)).first()
    if not project:
        raise NotFoundError(code="PROJECT_NOT_FOUND", message="Project not found")
    
    # Verify organization membership
    if not check_organization_membership(current_user_id, str(project.organization_id), db):
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of the organization that owns this project",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    return {
        "id": str(project.id),
        "name": project.name,
        "description": project.description,
        "organization_id": str(project.organization_id),
        "is_active": project.is_active,
        "created_at": project.created_at.isoformat() if project.created_at else None,
        "updated_at": project.updated_at.isoformat() if project.updated_at else None,
    }


@router.patch("/{project_id}", response_model=dict)
async def update_project(
    project_id: str,
    payload: dict,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
    ):
    """Update a project."""
    project_id_uuid = uuid.UUID(project_id)
    
    # Get the project
    project = db.query(Project).filter(Project.id == project_id_uuid).first()
    if not project:
        raise NotFoundError(code="PROJECT_NOT_FOUND", message="Project not found")
    
    # Verify organization membership
    if not check_organization_membership(current_user_id, str(project.organization_id), db):
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of the organization that owns this project",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Update permitted fields
    if "name" in payload:
        project.name = payload["name"]
    if "description" in payload:
        project.description = payload["description"]
    
    db.commit()
    db.refresh(project)
    
    return {
        "id": str(project.id),
        "name": project.name,
        "description": project.description,
        "organization_id": str(project.organization_id),
        "is_active": project.is_active,
        "updated_at": project.updated_at.isoformat() if project.updated_at else None,
    }


@router.post("/{project_id}/archive", response_model=dict)
async def archive_project(
    project_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
    ):
    """Archive a project."""
    project_id_uuid = uuid.UUID(project_id)
    
    # Get the project
    project = db.query(Project).filter(Project.id == project_id_uuid).first()
    if not project:
        raise NotFoundError(code="PROJECT_NOT_FOUND", message="Project not found")
    
    # Verify organization membership
    if not check_organization_membership(current_user_id, str(project.organization_id), db):
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of the organization that owns this project",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Archive the project
    project.is_active = False
    project.archived_at = datetime.now(timezone.utc)
    db.commit()
    
    return {"detail": "Project archived"}
    
@router.post("/{project_id}/restore", response_model=dict)
async def restore_project(
    project_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
    ):
    """Restore an archived project."""
    project_id_uuid = uuid.UUID(project_id)
    
    # Get the project
    project = db.query(Project).filter(Project.id == project_id_uuid).first()
    if not project:
        raise NotFoundError(code="PROJECT_NOT_FOUND", message="Project not found")
    
    # Verify organization membership
    if not check_organization_membership(current_user_id, str(project.organization_id), db):
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of the organization that owns this project",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Restore the project
    project.is_active = True
    project.archived_at = None
    db.commit()
    
    return {"detail": "Project restored"}
    
@router.delete("/{project_id}", response_model=dict)
async def delete_project(
    project_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
    ):
    """Delete a project."""
    project_id_uuid = uuid.UUID(project_id)
    
    # Get the project
    project = db.query(Project).filter(Project.id == project_id_uuid).first()
    if not project:
        raise NotFoundError(code="PROJECT_NOT_FOUND", message="Project not found")
    
    # Verify organization membership
    if not check_organization_membership(current_user_id, str(project.organization_id), db):
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of the organization that owns this project",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Soft delete - deactivate instead of permanent deletion
    project.is_active = False
    db.commit()
    
    return {"detail": "Project deactivated"}

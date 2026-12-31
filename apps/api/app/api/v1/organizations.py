"""StaticFlowAI Organization Routes v1"""

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from uuid import UUID
from app.rbac import OrganizationRole
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.auth.schemas import UserProfile, UserRegister
from app.auth.service import AuthenticationService, get_auth_service
from app.core.dependencies import get_db
from app.core.logging import get_logger
from app.core.exceptions import (
    StaticFlowAIError, NotFoundError, ValidationError
)
from app.rbac import OrganizationRole, check_organization_ownership, check_organization_membership
from apps.api.app.models import User, Organization, OrganizationMembership, AuthenticationSession
from app.core.security import verify_password_hash, get_password_hash
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/organizations", tags=["organizations"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_organization(
    payload: dict,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Create a new organization."""
    name = payload.get("name")
    description = payload.get("description", "")
    
    if not name:
        raise ValidationError(
            code="VALIDATION_ERROR",
            message="Organization name is required",
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    # Normalize organization name
    name = name.strip()
    
    # Check for existing organization with same name
    existing = db.query(Organization).filter(Organization.name == name).first()
    if existing:
        raise ValidationError(
            code="DUPLICATE_ORGANIZATION",
            message="An organization with this name already exists",
            status_code=status.HTTP_409_CONFLICT
        )
    
    # Create organization
    organization = Organization(
        name=name,
        description=description,
        is_active=True,
    )
    db.add(organization)
    db.commit()
    db.refresh(organization)
    
    # Create owner membership
    owner_membership = OrganizationMembership(
        user_id=uuid.UUID(current_user_id),
        organization_id=organization.id,
        role=OrganizationRole.OWNER,
        is_active=True,
    )
    db.add(owner_membership)
    db.commit()
    
    return {
        "id": str(organization.id),
        "name": organization.name,
        "description": organization.description,
        "is_active": organization.is_active,
        "created_at": organization.created_at.isoformat() if organization.created_at else None,
        "updated_at": organization.updated_at.isoformat() if organization.updated_at else None,
    }


@router.get("")
async def list_organizations(
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """List organizations accessible to the authenticated user."""
    user_id = uuid.UUID(current_user_id)
    
    # Get organizations where user is a member
    memberships = db.query(OrganizationMembership).filter(
        OrganizationMembership.user_id == user_id,
        OrganizationMembership.is_active == True
    ).all()
    
    organizations = []
    for mem in memberships:
        org = db.query(Organization).filter(Organization.id == mem.organization_id).first()
        if org and org.is_active:
            organizations.append({
                "id": str(org.id),
                "name": org.name,
                "description": org.description,
                "plan": org.plan,
                "is_active": org.is_active,
                "created_at": org.created_at.isoformat() if org.created_at else None,
                "updated_at": org.updated_at.isoformat() if org.updated_at else None,
                "role": mem.role,
            })
    
    return organizations


@router.get("/{organization_id}")
async def retrieve_organization(
    organization_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Retrieve an organization by ID."""
    user_id = uuid.UUID(current_user_id)
    organization_id = uuid.UUID(organization_id)
    
    # Verify membership
    membership = db.query(OrganizationMembership).filter(
        OrganizationMembership.user_id == user_id,
        OrganizationMembership.organization_id == organization_id,
        OrganizationMembership.is_active == True
    ).first()
    
    if not membership:
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of this organization",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    if not org or not org.is_active:
        raise NotFoundError(code="ORGANIZATION_NOT_FOUND", message="Organization not found")
    
    return {
        "id": str(org.id),
        "name": org.name,
        "description": org.description,
        "plan": org.plan,
        "is_active": org.is_active,
        "created_at": org.created_at.isoformat() if org.created_at else None,
        "updated_at": org.updated_at.isoformat() if org.updated_at else None,
    }


@router.patch("/{organization_id}")
async def update_organization(
    organization_id: str,
    payload: dict,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Update an organization."""
    user_id = uuid.UUID(current_user_id)
    organization_id = uuid.UUID(organization_id)
    
    # Verify ownership
    if not check_organization_ownership(user_id, str(organization_id), db):
        raise ValidationError(
            code="ORGANIZATION_OWNER_REQUIRED",
            message="Only the organization owner can update organization details",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Update permitted fields
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    if "name" in payload:
        org.name = payload["name"]
    if "description" in payload:
        org.description = payload["description"]
    
    db.commit()
    db.refresh(org)
    
    return {
        "id": str(org.id),
        "name": org.name,
        "description": org.description,
        "is_active": org.is_active,
        "updated_at": org.updated_at.isoformat() if org.updated_at else None,
    }


@router.delete("/{organization_id}")
async def delete_organization(
    organization_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Delete an organization."""
    user_id = uuid.UUID(current_user_id)
    organization_id = uuid.UUID(organization_id)
    
    # Verify ownership
    if not check_organization_ownership(user_id, str(organization_id), db):
        raise ValidationError(
            code="ORGANIZATION_OWNER_REQUIRED",
            message="Only the organization owner can delete the organization",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Soft delete - deactivate instead of permanent deletion
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    org.is_active = False
    db.commit()
    
    return {"detail": "Organization deactivated"}

"""StaticFlowAI Organization Membership Routes v1"""

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.auth.schemas import UserProfile
from app.auth.service import AuthenticationService, get_auth_service
from app.core.dependencies import get_db
from app.core.logging import get_logger
from app.core.exceptions import (
    StaticFlowAIError, NotFoundError, ValidationError
)
from app.rbac import OrganizationRole, check_organization_membership, check_organization_ownership
from app.database.models import User, Organization, OrganizationMembership, AuthenticationSession
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/organizations", tags=["organizations"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


@router.get("/{organization_id}/members", response_model=list[dict])
async def list_members(
    organization_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """List organization members."""
    # Verify organization membership
    if not check_organization_membership(current_user_id, organization_id, db=db):
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of this organization",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Get all members
    members = db.query(OrganizationMembership).filter(
        OrganizationMembership.organization_id == uuid.UUID(organization_id),
        OrganizationMembership.is_active == True
    ).all()
    
    result = []
    for mem in members:
        user = db.query(User).filter(User.id == mem.user_id).first()
        if user:
            result.append({
                "id": str(mem.id),
                "user_id": str(mem.user_id),
                "email": user.email,
                "full_name": user.full_name,
                "role": mem.role,
                "is_active": mem.is_active,
                "joined_at": mem.created_at.isoformat() if mem.created_at else None,
            })
    
    return result


@router.get("/{organization_id}/members/{membership_id}", response_model=dict)
async def retrieve_member(
    organization_id: str,
    membership_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Retrieve a member by ID."""
    # Verify organization membership
    if not check_organization_membership(current_user_id, organization_id, db=db):
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of this organization",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Get the membership
    membership = db.query(OrganizationMembership).filter(
        OrganizationMembership.id == uuid.UUID(membership_id),
        OrganizationMembership.organization_id == uuid.UUID(organization_id),
        OrganizationMembership.is_active == True
    ).first()
    
    if not membership:
        raise NotFoundError(code="MEMBER_NOT_FOUND", message="Member not found")
    
    user = db.query(User).filter(User.id == membership.user_id).first()
    if not user:
        raise NotFoundError(code="USER_NOT_FOUND", message="User not found")
    
    return {
        "id": str(mem.id),
        "user_id": str(mem.user_id),
        "email": user.email,
        "full_name": user.full_name,
        "role": mem.role,
        "is_active": mem.is_active,
        "joined_at": mem.created_at.isoformat() if mem.created_at else None,
    }


@router.patch("/{organization_id}/members/{membership_id}/role", response_model=dict)
async def update_member_role(
    organization_id: str,
    membership_id: str,
    new_role: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Update member role."""
    # Verify organization ownership
    if not check_organization_ownership(current_user_id, organization_id, db):
        raise ValidationError(
            code="ORGANIZATION_OWNER_REQUIRED",
            message="Only the organization owner can change member roles",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Verify the membership exists
    membership = db.query(OrganizationMembership).filter(
        OrganizationMembership.id == uuid.UUID(membership_id),
        OrganizationMembership.organization_id == uuid.UUID(organization_id),
        OrganizationMembership.is_active == True
    ).first()
    
    if not membership:
        raise NotFoundError(code="MEMBER_NOT_FOUND", message="Member not found")
    
    # Prevent owner self-assignment
    if membership.user_id == uuid.UUID(current_user_id) and new_role == OrganizationRole.OWNER:
        raise ValidationError(
            code="CANNOT_SELF_ASSIGN_OWNER",
            message="Cannot assign yourself as owner",
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    # Prevent granting PLATFORM_ADMIN
    if new_role == "platform_admin":
        raise ValidationError(
            code="CANNOT_GRANT_PLATFORM_ADMIN",
            message="Cannot grant platform administrator privileges through this endpoint",
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    # Update the role
    membership.role = new_role
    db.commit()
    
    user = db.query(User).filter(User.id == membership.user_id).first()
    return {
        "id": str(mem.id),
        "user_id": str(mem.user_id),
        "email": user.email if user else "",
        "full_name": user.full_name if user else "",
        "role": membership.role,
        "is_active": membership.is_active,
    }


@router.delete("/{organization_id}/members/{membership_id}", response_model=dict)
async def remove_member(
    organization_id: str,
    membership_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Remove a member."""
    # Verify organization ownership
    if not check_organization_ownership(current_user_id, organization_id, db):
        raise ValidationError(
            code="ORGANIZATION_OWNER_REQUIRED",
            message="Only the organization owner can remove members",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Verify the membership exists
    membership = db.query(OrganizationMembership).filter(
        OrganizationMembership.id == uuid.UUID(membership_id),
        OrganizationMembership.organization_id == uuid.UUID(organization_id),
        OrganizationMembership.is_active == True
    ).first()
    
    if not membership:
        raise NotFoundError(code="MEMBER_NOT_FOUND", message="Member not found")
    
    # Prevent removing the last owner
    if membership.role == OrganizationRole.OWNER:
        # Count owners
        owner_count = db.query(OrganizationMembership).filter(
            OrganizationMembership.organization_id == uuid.UUID(organization_id),
            OrganizationMembership.role == OrganizationRole.OWNER,
            OrganizationMembership.is_active == True
        ).count()
        
        if owner_count <= 1:
            raise ValidationError(
                code="CANNOT_REMOVE_LAST_OWNER",
                message="Cannot remove the last organization owner",
                status_code=status.HTTP_400_BAD_REQUEST
            )
    
    # Soft delete - mark as inactive
    membership.is_active = False
    db.commit()
    
    return {"detail": "Member removed"}
PYEOF
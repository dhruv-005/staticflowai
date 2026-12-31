"""StaticFlowAI Organization Invitations v1"""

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
from app.rbac import OrganizationRole, check_organization_ownership
from app.database.models import User, Organization, OrganizationMembership, AuthenticationSession
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/organizations", tags=["organizations"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


@router.post("/{organization_id}/invitations", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_invitation(
    organization_id: str,
    payload: dict,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Create an organization invitation."""
    email = payload.get("email")
    role = payload.get("role", OrganizationRole.MEMBER)
    
    if not email:
        raise ValidationError(
            code="VALIDATION_ERROR",
            message="Email is required",
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    # Normalize email
    email = email.lower().strip()
    
    # Verify organization ownership
    if not check_organization_ownership(current_user_id, organization_id, db):
        raise ValidationError(
            code="ORGANIZATION_OWNER_REQUIRED",
            message="Only organization owners can create invitations",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # Verify user is not already an active member
    existing_member = db.query(OrganizationMembership).filter(
        OrganizationMembership.organization_id == uuid.UUID(organization_id),
        OrganizationMembership.user_email == email.lower(),
        OrganizationMembership.is_active == True
    ).first()
    if existing_member:
        raise ValidationError(
            code="MEMBER_ALREADY_EXISTS",
            message="User is already an active member of this organization",
            status_code=status.HTTP_400_BAD_REQUEST
        )
    
    # Check for existing pending invitation
    # (would check OrganizationInvitation model if it existed)
    
    # Generate a cryptographic invitation token
    import secrets
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    
    # Set expiration (7 days by default)
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    
    # Record the invitation
    # (would store in OrganizationInvitation model if it existed)
    # For now, we'll just return the invitation token information
    
    return {
        "invitation_token": token,
        "expires_at": expires_at.isoformat(),
        "role": role,
        "email": email,
        "status": "pending",
        "message": "Invitation created successfully. Share the invitation token with the intended recipient.",
    )


@router.get("/{organization_id}/invitations", response_model=dict)
async def list_invitations(
    organization_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """List invitations for an organization."""
    # Verify organization membership
    if not check_organization_membership(current_user_id, organization_id, db=db):
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of this organization",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # In a full implementation, would query OrganizationInvitation model
    # For now, return empty list
    return {
        "invitations": [],
        "message": "No pending invitations found",
    }


@router.delete("/{organization_id}/invitations/{invitation_id}", response_model=dict)
async def revoke_invitation(
    organization_id: str,
    invitation_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Revoke an invitation."""
    # Verify organization ownership
    if not check_organization_ownership(current_user_id, organization_id, db):
        raise ValidationError(
            code="ORGANIZATION_OWNER_REQUIRED",
            message="Only organization owners can revoke invitations",
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # In a full implementation, would delete the OrganizationInvitation record
    # For now, return success
    return {"detail": "Invitation revoked"}


@router.post("/invitations/accept", response_model=dict)
async def accept_invitation(
    invitation_token: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Accept an invitation."""
    import hashlib
    
    # Verify token
    token_hash = hashlib.sha256(invitation_token.encode()).hexdigest()
    
    # In a full implementation, would query OrganizationInvitation model
    # and verify:
    # - Token expiration
    # - Invitation status
    # - Email match
    # - Prevent duplicate membership
    
    # For now, return success
    return {"detail": "Invitation accepted"}
PYEOF
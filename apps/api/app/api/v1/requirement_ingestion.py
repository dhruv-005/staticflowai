"""StaticFlowAI Requirement Ingestion v1 Routes"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.core.logging import get_logger
from app.core.exceptions import ValidationError
from app.auth.service import AuthenticationService, get_auth_service

from apps.api.app.models import GenerationRequest, Organization, Project, User
from app.services.requirement_ingestion import (
    create_generation_request,
    get_generation_request,
    list_generation_requests,
    update_generation_request_status,
    validate_prompt,
    normalize_prompt,
)
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/generation", tags=["generation"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


@router.post(
    "/request",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
)
async def create_generation_request(
    request: Request,
    payload: dict,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Create a new API generation request."""
    organization_id = payload.get("organization_id")
    prompt = payload.get("prompt", "")
    
    if not organization_id:
        raise ValidationError(
            code="VALIDATION_ERROR",
            message="Organization ID is required",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    
    # Validate prompt
    valid, error_msg = validate_prompt(prompt)
    if not valid:
        raise ValidationError(
            code="VALIDATION_ERROR",
            message=error_msg,
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    
    # Normalize prompt
    original, normalized = normalize_prompt(prompt)
    
    # Extract optional fields
    backend_framework = payload.get("backend_framework", "fastapi")
    database_type = payload.get("database_type", "postgresql")
    api_version = payload.get("api_version", "v1")
    authentication_requirements = payload.get(
        "authentication_requirements", "[]"
    )
    authorization_requirements = payload.get(
        "authorization_requirements", "[]"
    )
    additional_constraints = payload.get("additional_constraints")
    generation_settings = payload.get("generation_settings", "{}")
    
    # Create generation request
    gen_request = create_generation_request(
        db=db,
        organization_id=organization_id,
        user_id=current_user_id,
        prompt=prompt,
        backend_framework=backend_framework,
        database_type=database_type,
        api_version=api_version,
        authentication_requirements=authentication_requirements,
        authorization_requirements=authorization_requirements,
        additional_constraints=additional_constraints,
        generation_settings=generation_settings,
    )
    
    return {
        "id": str(gen_request.id),
        "status": gen_request.status,
        "prompt": original,
        "normalized_prompt": normalized,
        "backend_framework": gen_request.backend_framework,
        "database_type": gen_request.database_type,
        "api_version": gen_request.api_version,
        "created_at": gen_request.created_at.isoformat() if gen_request.created_at else None,
        "updated_at": gen_request.updated_at.isoformat() if gen_request.updated_at else None,
    }


@router.get("/request/{request_id}", response_model=dict)
async def retrieve_generation_request(
    request_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Retrieve a generation request by ID."""
    gen_request = get_generation_request(db, request_id)
    if not gen_request:
        raise ValidationError(
            code="VALIDATION_ERROR",
            message="Generation request not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    
    # Check tenant isolation - user must be member of organization
    from apps.api.app.models import OrganizationMembership
    membership = db.query(OrganizationMembership).filter(
        OrganizationMembership.user_id == current_user_id,
        OrganizationMembership.organization_id == gen_request.organization_id,
        OrganizationMembership.is_active == True,
    ).first()
    if not membership:
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of this organization",
            status_code=status.HTTP_403_FORBIDDEN,
        )
    
    return {
        "id": str(gen_request.id),
        "organization_id": str(gen_request.organization_id),
        "project_id": str(gen_request.project_id) if gen_request.project_id else None,
        "user_id": str(gen_request.user_id),
        "status": gen_request.status,
        "prompt": gen_request.prompt,
        "normalized_prompt": gen_request.normalized_prompt,
        "backend_framework": gen_request.backend_framework,
        "database_type": gen_request.database_type,
        "api_version": gen_request.api_version,
        "authentication_requirements": gen_request.authentication_requirements,
        "authorization_requirements": gen_request.authorization_requirements,
        "additional_constraints": gen_request.additional_constraints,
        "generation_settings": gen_request.generation_settings,
        "architecture_plan": gen_request.architecture_plan,
        "resource_definitions": gen_request.resource_definitions,
        "endpoint_definitions": gen_request.endpoint_definitions,
        "openapi_specification": gen_request.openapi_specification,
        "generated_artifacts": gen_request.generated_artifacts,
        "validation_results": gen_request.validation_results,
        "created_at": gen_request.created_at.isoformat() if gen_request.created_at else None,
        "updated_at": gen_request.updated_at.isoformat() if gen_request.updated_at else None,
    }


@router.get("/organization/{organization_id}", response_model=list[dict])
async def list_organization_generation_requests(
    organization_id: str,
    current_user_id: str = Depends(lambda: Request.headers.get("X-User-ID")),
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """List generation requests for an organization."""
    # Verify organization membership
    from apps.api.app.models import OrganizationMembership
    membership = db.query(OrganizationMembership).filter(
        OrganizationMembership.user_id == current_user_id,
        OrganizationMembership.organization_id == organization_id,
        OrganizationMembership.is_active == True,
    ).first()
    if not membership:
        raise ValidationError(
            code="ORGANIZATION_MEMBERSHIP_REQUIRED",
            message="You must be a member of this organization",
            status_code=status.HTTP_403_FORBIDDEN,
        )
    
    requests = list_generation_requests(db, organization_id=organization_id)
    
    result = []
    for req in requests:
        result.append({
            "id": str(req.id),
            "status": req.status,
            "prompt": req.prompt[:50] + "..." if len(req.prompt) > 50 else req.prompt,
            "normalized_prompt": req.normalized_prompt[:50] + "..." if len(req.normalized_prompt) > 50 else req.normalized_prompt,
            "backend_framework": req.backend_framework,
            "database_type": req.database_type,
            "api_version": req.api_version,
            "created_at": req.created_at.isoformat() if req.created_at else None,
        })
    
    return result

"""StaticFlowAI Requirement Ingestion Service"""

from sqlalchemy.orm import Session
from apps.api.app.models import GenerationRequest, Organization, Project, User


def create_generation_request(
    db: Session,
    organization_id: str,
    user_id: str,
    prompt: str,
    backend_framework: str = "fastapi",
    database_type: str = "postgresql",
    api_version: str = "v1",
    authentication_requirements: str = "[]",
    authorization_requirements: str = "[]",
    additional_constraints: str | None = None,
    generation_settings: str = "{}",
) -> GenerationRequest:
    """Create a new API generation request."""
    
    # Verify organization exists
    from apps.api.app.models import Organization
    org = db.query(Organization).filter(Organization.id == organization_id).first()
    if not org:
        raise ValueError(f"Organization {organization_id} not found")
    
    # Verify user is a member of the organization
    from apps.api.app.models import OrganizationMembership
    membership = db.query(OrganizationMembership).filter(
        OrganizationMembership.user_id == user_id,
        OrganizationMembership.organization_id == organization_id,
        OrganizationMembership.is_active == True,
    ).first()
    if not membership:
        raise ValueError("User is not a member of this organization")
    
    # Optionally verify project if provided
    project_id = additional_constraints  # Could contain project_id if needed
    if project_id:
        from apps.api.app.models import Project
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise ValueError(f"Project {project_id} not found")
    
    # Normalize the prompt
    normalized_prompt = " ".join(prompt.split())
    
    request = GenerationRequest(
        organization_id=organization_id,
        user_id=user_id,
        prompt=prompt,
        normalized_prompt=normalized_prompt,
        backend_framework=backend_framework,
        database_type=database_type,
        api_version=api_version,
        authentication_requirements=authentication_requirements,
        authorization_requirements=authorization_requirements,
        additional_constraints=additional_constraints,
        generation_settings=generation_settings,
        status="DRAFT",
    )
    
    db.add(request)
    db.commit()
    db.refresh(request)
    
    return request


def get_generation_request(db: Session, request_id: str) -> GenerationRequest | None:
    """Retrieve a generation request by ID."""
    return db.query(GenerationRequest).filter(GenerationRequest.id == request_id).first()


def list_generation_requests(
    db: Session,
    organization_id: str,
    user_id: str | None = None,
    status: str | None = None,
) -> list[GenerationRequest]:
    """List generation requests for an organization."""
    query = db.query(GenerationRequest).filter(GenerationRequest.organization_id == organization_id)
    
    if user_id:
        query = query.filter(GenerationRequest.user_id == user_id)
    
    if status:
        query = query.filter(GenerationRequest.status == status)
    
    return query.order_by(GenerationRequest.created_at.desc()).all()


def update_generation_request_status(
    db: Session,
    request_id: str,
    status: str,
) -> GenerationRequest | None:
    """Update a generation request status."""
    request = db.query(GenerationRequest).filter(GenerationRequest.id == request_id).first()
    if not request:
        return None
    
    request.status = status
    db.commit()
    db.refresh(request)
    
    return request


def validate_prompt(prompt: str) -> tuple[bool, str]:
    """Validate the user prompt."""
    if not prompt or not prompt.strip():
        return False, "Prompt cannot be empty"
    
    if len(prompt) > 10000:
        return False, "Prompt exceeds maximum length of 10000 characters"
    
    return True, ""


def normalize_prompt(prompt: str) -> str:
    """Normalize the user prompt by preserving original and normalizing whitespace."""
    # Preserve original
    original = prompt
    # Normalize: strip, collapse whitespace
    normalized = " ".join(prompt.split())
    return original, normalized

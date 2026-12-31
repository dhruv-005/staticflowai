"""StaticFlowAI Role-Based Access Control"""

from typing import Optional, Literal, Set, Dict, Any
from typing import Callable
from fastapi import HTTPException, Request, Path, status
from fastapi.params import Body, Path as PathParam

from apps.api.app.models import User, Organization, OrganizationMembership, Project
from packages.shared_types import OrganizationRole


# Organization role permissions
ORGANIZATION_PERMISSIONS = {
    OrganizationRole.OWNER: {
        "manage_organization": True,
        "manage_members": True,
        "manage_projects": True,
        "access_organization_resources": True,
    },
    OrganizationRole.ADMIN: {
        "manage_members": True,
        "manage_projects": True,
        "access_organization_resources": True,
    },
    OrganizationRole.DEVELOPER: {
        "create_projects": True,
        "access_own_projects": True,
    },
    OrganizationRole.VIEWER: {
        "access_organization_resources": True,
    }
}


# ─── Platform Role ───────────────────────────────────────────────────

# Platform-level role
PlatformRole = Literal["platform_admin"]


# ─── RBAC Exceptions ─────────────────────────────────────────────────

class RBACError(HTTPException):
    """Raised when RBAC check fails."""

    def __init__(self, message: str, missing_permission: str = None):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "forbidden", "message": message, "missing_permission": missing_permission},
        )


# ─── Tenant Isolation Dependencies ───────────────────────────────────

def get_organization_id_from_path(
    organization_id: str,
) -> Optional[str]:
    """Extract organization ID from request path parameters."""
    return organization_id


def check_organization_membership(
    user_id: str,
    organization_id: str,
    required_role: Optional[str] = None,
    db_session=None,
) -> bool:
    """Check if a user is a member of an organization with the required role."""
    from app.database import SessionLocal
    if db_session is None:
        db_session = SessionLocal()

    try:
        membership = (
            db_session.query(OrganizationMembership)
            .filter(
                OrganizationMembership.user_id == uuid.UUID(user_id),
                OrganizationMembership.organization_id == uuid.UUID(organization_id),
                OrganizationMembership.is_active == True,
            )
            .first()
        )

        if not membership:
            return False

        if required_role and membership.role != required_role:
            return False

        return True
    finally:
        db_session.close()


def check_organization_ownership(
    user_id: str, organization_id: str, db_session=None
) -> bool:
    """Check if a user is the owner of an organization."""
    from app.database import SessionLocal
    if db_session is None:
        db_session = SessionLocal()

    try:
        membership = (
            db_session.query(OrganizationMembership)
            .filter(
                OrganizationMembership.user_id == uuid.UUID(user_id),
                OrganizationMembership.organization_id == uuid.UUID(organization_id),
                OrganizationMembership.role == OrganizationRole.OWNER,
                OrganizationMembership.is_active == True,
            )
            .first()
        )

        return membership is not None
    finally:
        db_session.close()


def check_project_ownership(
    user_id: str,
    project_id: str,
    db_session=None,
) -> bool:
    """Check if a user owns a project."""
    from app.database import SessionLocal
    if db_session is None:
        db_session = SessionLocal()

    try:
        project = (
            db_session.query(Project)
            .filter(Project.id == uuid.UUID(project_id))
            .first()
        )

        if not project:
            return False

        return check_organization_ownership(user_id, str(project.organization_id), db_session)
    finally:
        db_session.close()


def check_project_membership(
    user_id: str,
    project_id: str,
    db_session=None,
) -> bool:
    """Check if a user is a member of a project."""
    from app.database import SessionLocal
    if db_session is None:
        db_session = SessionLocal()

    try:
        project = (
            db_session.query(Project)
            .filter(Project.id == uuid.UUID(project_id))
            .first()
        )

        if not project:
            return False

        # User must be a member of the organization that owns the project
        return check_organization_membership(user_id, str(project.organization_id), db_session)
    finally:
        db_session.close()


# ─── FastAPI Dependency Decorators ───────────────────────────────────

def require_organization_role(
    required_role: str,
    organization_id: str = PathParam( ... ),
) -> callable:
    """FastAPI dependency decorator to require a specific organization role."""

    def decorator(func):
        @wraps(func)
        async def wrapper(
            request: Request,
            organization_id: str = PathParam( ... ),
            db: Session = Depends(get_db),
            **kwargs,
        ):
            user_id = request.headers.get("X-User-ID")
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required",
                )

            has_role = check_organization_membership(user_id, organization_id, required_role, db)

            if not has_role:
                raise RBACError(
                    message=f"Organization role '{required_role}' required",
                    missing_permission=required_permission,
                )

            # Add membership info to kwargs
            from app.database.models import OrganizationMembership
            db_session = next(get_db())
            membership = (
                db_session.query(OrganizationMembership)
                .filter(
                    OrganizationMembership.user_id == uuid.UUID(user_id),
                    OrganizationMembership.organization_id == uuid.UUID(organization_id),
                )
                .first()
            )
            kwargs["organization_membership"] = membership

            return await func(request, organization_id=organization_id, **kwargs)

        return wrapper

    return decorator


def require_project_ownership(
) -> callable:
    """FastAPI dependency decorator to require project ownership."""

    def decorator(func):
        @wraps(func)
        async def wrapper(
            request: Request,
            project_id: str = PathParam( ... ),
            db: Session = Depends(get_db),
            **kwargs,
        ):
            user_id = request.headers.get("X-User-ID")
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required",
                )

            has_ownership = check_project_ownership(user_id, project_id, db)

            if not has_ownership:
                raise RBACError(
                    message="Project ownership required",
                    missing_permission="project_ownership",
                )

            return await func(request, project_id=project_id, **kwargs)

        return wrapper

    return decorator


def require_project_membership(
) -> callable:
    """FastAPI dependency decorator to require project membership."""

    def decorator(func):
        @wraps(func)
        async def wrapper(
            request: Request,
            project_id: str = PathParam( ... ),
            db: Session = Depends(get_db),
            **kwargs,
        ):
            user_id = request.headers.get("X-User-ID")
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required",
                )

            has_membership = check_project_membership(user_id, project_id, db)

            if not has_membership:
                raise RBACError(
                    message="Project membership required",
                    missing_permission="project_membership",
                )

            return await func(request, project_id=project_id, **kwargs)

        return wrapper

    return decorator


def require_organization_role_enforce(
    required_role: str,
    organization_id: str = PathParam( ... ),
) -> callable:
    """FastAPI dependency to enforce a specific organization role."""

    def dependency(
        organization_id: str = PathParam( ... ),
        db: Session = Depends(get_db),
        request: Request = ...,
    ):
        user_id = request.headers.get("X-User-ID")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )

        has_role = check_organization_membership(user_id, organization_id, required_role, db)

        if not has_role:
            raise RBACError(
                message=f"Organization role '{required_role}' required",
                missing_permission=required_permission,
            )

        return organization_id

    return dependency

"""StaticFlowAI Shared Type Definitions"""

from typing import Literal, Optional, Dict, Any, List, Union
from uuid import UUID
from pydantic import BaseModel

# ─── Organization Roles ───────────────────────────────────────────────

class OrganizationRole:
    """Organization role constants shared across the monorepo."""
    OWNER = "owner"
    ADMIN = "admin"
    DEVELOPER = "developer"
    VIEWER = "viewer"

# Platform-level role
PlatformRole = Literal["platform_admin"]

# ─── API Key Types ────────────────────────────────────────────────────

class APIKeyPermissions:
    """API key permissions structure."""
    manage_organization: bool = False
    manage_members: bool = False
    manage_projects: bool = False
    access_organization_resources: bool = False
    create_projects: bool = False
    access_own_projects: bool = True

# ─── Common Response Types ────────────────────────────────────────────

class APIResponse(BaseModel):
    """Standard API response type."""
    success: bool
    message: str
    data: Optional[Any] = None
    errors: Optional[List[str]] = None

class PaginationInfo(BaseModel):
    """Pagination information for paginated responses."""
    page: int = 1
    per_page: int = 20
    total: int = 0
    total_pages: int = 0

# ─── UUID Type Alias ──────────────────────────────────────────────────

UUIDStr = str  # Alias for UUID as string, for JSON serialization compatibility

# ─── Version Type ─────────────────────────────────────────────────────

class APIVersion(str):
    """API version type with validation."""
    pass

# ─── Environment Type ─────────────────────────────────────────────────

Environment = Literal["development", "staging", "production"]

# ─── Feature Flag Type ──────────────────────────────────────────────────

FeatureFlag = str

# ─── Export all types ────────────────────────────────────────────────

__all__ = [
    "OrganizationRole",
    "PlatformRole",
    "APIKeyPermissions",
    "APIResponse",
    "PaginationInfo",
    "UUIDStr",
    "APIVersion",
    "Environment",
    "FeatureFlag",
]

"""StaticFlowAI Shared Schema Definitions"""

from typing import Optional, List, Dict, Any, Union, Literal
from pydantic import BaseModel, Field, validator


# ─── API Key Schemas ────────────────────────────────────────────────────

class APIKeyCreate(BaseModel):
    """Schema for creating an API key."""
    name: str = Field(..., description="API key name")
    permissions: Optional[Dict[str, Any]] = Field(
        default=None, description="API key permissions"
    )
    rate_limit: Optional[int] = Field(
        default=None, description="Rate limit per minute"
    )
    expires_at: Optional[str] = Field(
        default=None, description="Expiration date/time ISO 8601"
    )


class APIKeyUpdate(BaseModel):
    """Schema for updating an API key."""
    name: Optional[str] = Field(
        default=None, description="API key name"
    )
    permissions: Optional[Dict[str, Any]] = Field(
        default=None, description="API key permissions"
    )
    rate_limit: Optional[int] = Field(
        default=None, description="Rate limit per minute"
    )
    expires_at: Optional[str] = Field(
        default=None, description="Expiration date/time ISO 8601"
    )
    is_active: Optional[bool] = Field(
        default=True, description="Whether the key is active"
    )


class APIKeyResponse(BaseModel):
    """Schema for API key response."""
    id: str = Field(..., description="API key UUID")
    key_prefix: str = Field(..., description="Prefix for display")
    name: str = Field(..., description="API key name")
    permissions: Dict[str, Any] = Field(
        default_factory=dict, description="API key permissions"
    )
    rate_limit: Optional[int] = Field(
        default=None, description="Rate limit per minute"
    )
    expires_at: Optional[str] = Field(
        default=None, description="Expiration date/time ISO 8601"
    )
    is_active: bool = Field(..., description="Whether the key is active")
    is_revoked: bool = Field(..., description="Whether the key is revoked")
    created_at: str = Field(
        ..., description="Creation timestamp ISO 8601"
    )
    created_by: Optional[str] = Field(
        default=None, description="Creator user UUID"
    )

    @validator("expires_at", pre=True, always=True)
    def set_default_expires_at(cls, v):
        """Set default expiration if not provided."""
        if not v:
            from datetime import datetime, timezone
            v = datetime.now(timezone.utc).isoformat()
        return v


# ─── Organization Schemas ───────────────────────────────────────────────

class OrganizationCreate(BaseModel):
    """Schema for creating an organization."""
    name: str = Field(..., min_length=1, max_length=255, description="Organization name")
    description: Optional[str] = Field(
        default=None, max_length=500, description="Organization description"
    )


class OrganizationUpdate(BaseModel):
    """Schema for updating an organization."""
    name: Optional[str] = Field(
        default=None, min_length=1, max_length=255, description="Organization name"
    )
    description: Optional[str] = Field(
        default=None, max_length=500, description="Organization description"
    )
    plan: Optional[str] = Field(
        default=None, description="Organization plan tier"
    )
    is_active: Optional[bool] = Field(
        default=True, description="Whether organization is active"
    )


class OrganizationResponse(BaseModel):
    """Schema for organization response."""
    id: str = Field(..., description="Organization UUID")
    name: str = Field(..., description="Organization name")
    description: Optional[str] = Field(None, description="Organization description")
    plan: str = Field(default="free", description="Organization plan")
    is_active: bool = Field(..., description="Whether organization is active")
    created_at: str = Field(..., description="Creation timestamp ISO 8601")
    updated_at: str = Field(
        ..., description="Last update timestamp ISO 8601"
    )


# ─── Project Schemas ────────────────────────────────────────────────────

class ProjectCreate(BaseModel):
    """Schema for creating a project."""
    name: str = Field(..., min_length=1, max_length=255, description="Project name")
    description: Optional[str] = Field(
        default=None, max_length=500, description="Project description"
    )
    organization_id: str = Field(
        ..., description="Organization UUID that owns the project"
    )


class ProjectUpdate(BaseModel):
    """Schema for updating a project."""
    name: Optional[str] = Field(
        default=None, min_length=1, max_length=255, description="Project name"
    )
    description: Optional[str] = Field(
        default=None, max_length=500, description="Project description"
    )


class ProjectResponse(BaseModel):
    """Schema for project response."""
    id: str = Field(..., description="Project UUID")
    name: str = Field(..., description="Project name")
    description: Optional[str] = Field(None, description="Project description")
    organization_id: str = Field(
        ..., description="Organization UUID that owns the project"
    )
    is_active: bool = Field(..., description="Whether project is active")
    created_at: str = Field(..., description="Creation timestamp ISO 8601")
    updated_at: str = Field(
        ..., description="Last update timestamp ISO 8601"
    )


# ─── User Schemas ──────────────────────────────────────────────────────

class UserSummary(BaseModel):
    """Schema for user summary in responses."""
    id: str = Field(..., description="User UUID")
    email: str = Field(..., description="User email")
    full_name: Optional[str] = Field(
        default=None, description="User display name"
    )
    is_active: bool = Field(..., description="Whether user is active")
    is_verified: bool = Field(
        default=False, description="Whether user is verified"
    )


# ─── Common Response Schemas ────────────────────────────────────────────

class SuccessResponse(BaseModel):
    """Standard success response schema."""
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Human-readable message")
    data: Optional[BaseModel] = Field(
        default=None, description="Response data"
    )


class ErrorResponse(BaseModel):
    """Standard error response schema."""
    success: bool = Field(
        False, description="Operation success status"
    )
    error_code: str = Field(
        ..., description="Error code identifier"
    )
    message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional error details"
    )


class PaginatedResponse(BaseModel):
    """Paginated response wrapper."""
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Human-readable message")
    data: List[Any] = Field(
        ..., description="List of items"
    )
    pagination: Dict[str, Any] = Field(
        default_factory=dict, description="Pagination metadata"
    )


# ─── Validation Schemas ────────────────────────────────────────────────

class EmailRequest(BaseModel):
    """Schema for email-based requests."""
    email: str = Field(
        ..., min_length=1, max_length=255,
        description="Email address", pattern=r"^[\w\.\+\-]+\@[a-zA-Z0-9\.\-]+\.[a-zA-Z0-9]+$"
    )


class NameRequest(BaseModel):
    """Schema for name-based requests."""
    name: str = Field(
        ..., min_length=1, max_length=255,
        description="Name value"
    )


# ─── Export all schemas ────────────────────────────────────────────────

__all__ = [
    "APIKeyCreate",
    "APIKeyUpdate",
    "APIKeyResponse",
    "OrganizationCreate",
    "OrganizationUpdate",
    "OrganizationResponse",
    "ProjectCreate",
    "ProjectUpdate",
    "ProjectResponse",
    "UserSummary",
    "SuccessResponse",
    "ErrorResponse",
    "PaginatedResponse",
    "EmailRequest",
    "NameRequest",
]
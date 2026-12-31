"""StaticFlowAI Authentication Schemas"""

from datetime import datetime, timezone
from typing import Optional, Literal
from pydantic import BaseModel, Field, validator


# ─── Registration ──────────────────────────────────────────────────────

class UserRegister(BaseModel):
    """Schema for user registration request."""
    email: str = Field(..., description="User email address")
    full_name: Optional[str] = Field(None, description="User display name")
    password: str = Field(..., min_length=8, description="User password")

    @validator("email")
    def normalize_email(cls, v: str) -> str:
        """Normalize email to lowercase."""
        return v.lower().strip()

    @validator("password")
    def validate_password_strength(cls, v: str) -> str:
        """Validate password meets minimum requirements."""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        return v


class UserRegisterResponse(BaseModel):
    """Schema for registration response."""
    user_id: str
    email: str
    full_name: Optional[str]
    is_active: bool
    iat: datetime  # token issuance time


# ─── Login ─────────────────────────────────────────────────────────────

class UserLogin(BaseModel):
    """Schema for user login request."""
    email: str = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class UserLoginResponse(BaseModel):
    """Schema for login response."""
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"]
    expires_in: int  # seconds
    user: dict  # user profile data


# ─── Refresh Token ────────────────────────────────────────────────────

class TokenRefresh(BaseModel):
    """Schema for token refresh request."""
    refresh_token: str = Field(..., description="Refresh token to rotate")


class TokenRefreshResponse(BaseModel):
    """Schema for token refresh response."""
    access_token: str
    refresh_token: str  # new refresh token
    token_type: Literal["bearer"]
    expires_in: int


# ─── Password Change ─────────────────────────────────────────────────

class PasswordChange(BaseModel):
    """Schema for password change request."""
    old_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, description="New password")

    @validator("new_password")
    def validate_new_password(cls, v: str) -> str:
        """Validate new password strength."""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        return v


class PasswordChangeResponse(BaseModel):
    """Schema for password change response."""
    detail: str


# ─── User Profile ────────────────────────────────────────────────────

class UserProfile(BaseModel):
    """Schema for user profile response."""
    id: str
    email: str
    full_name: Optional[str]
    is_active: bool
    is_verified: bool
    last_login_at: Optional[datetime]
    created_at: datetime


# ─── Session ─────────────────────────────────────────────────────────

class SessionInfo(BaseModel):
    """Schema for session information."""
    session_id: str
    created_at: datetime
    expires_at: datetime
    revoked_at: Optional[datetime]


# ─── Security Event ──────────────────────────────────────────────────

class SecurityEventCreate(BaseModel):
    """Schema for security event creation."""
    event_type: str
    actor_id: Optional[str] = None
    target_id: Optional[str] = None
    details: Optional[dict] = None
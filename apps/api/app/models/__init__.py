import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    UUID,
    Boolean,
    Column,
    DateTime,
    String,
    Text,
    ForeignKey,
    Index,
    UniqueConstraint,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    Relationship,
    backref,
)

from apps.api.app.database import Base  # noqa: F401


# ─── User Model ──────────────────────────────────────────────────────

class User(Base):
    """User model representing a platform user."""

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=False)
    full_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    organizations: Mapped[list["OrganizationMembership"]] = Relationship(
        back_populates="user"
    )
    created_api_keys: Mapped[list["APIKey"]] = Relationship(
        back_populates="created_by_user", passive_deletes=True
    )
    auth_sessions: Mapped[list["AuthenticationSession"]] = Relationship(
        back_populates="user", passive_deletes=True
    )

    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
    )

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "email": self.email,
            "full_name": self.full_name,
            "is_active": self.is_active,
            "is_superuser": self.is_superuser,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


# ─── Organization Model ──────────────────────────────────────────────

class Organization(Base):
    """Organization model representing a user group/organization."""

    __tablename__ = "organizations"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    plan: Mapped[str] = mapped_column(String(50), default="free", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    members: Mapped[list["OrganizationMembership"]] = Relationship(
        back_populates="organization"
    )
    projects: Mapped[list["Project"]] = Relationship(
        back_populates="organization"
    )
    generation_requests: Mapped[list["GenerationRequest"]] = Relationship(

        back_populates="organization"
    )
    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "plan": self.plan,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


# ─── OrganizationMembership Model ────────────────────────────────────

class OrganizationMembership(Base):
    """Organization membership model linking users to organizations."""

    __tablename__ = "organization_memberships"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    organization_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(50), default="member", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Unique constraint: one user-org combination
    __table_args__ = (
        UniqueConstraint("user_id", "organization_id", name="uq_user_org"),
    )

    # Relationships
    user: Mapped["User"] = Relationship(back_populates="organizations")
    organization: Mapped["Organization"] = Relationship(back_populates="members")

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "organization_id": str(self.organization_id),
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# ─── Project Model ───────────────────────────────────────────────────

class Project(Base):
    """Project model representing an API project within an organization."""

    __tablename__ = "projects"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    organization_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    organization: Mapped["Organization"] = Relationship(back_populates="projects")
    api_keys: Mapped[list["APIKey"]] = Relationship(
        back_populates="project", passive_deletes=True
    )

    __table_args__ = (
        Index("ix_projects_organization_id", "organization_id"),
    )

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "organization_id": str(self.organization_id) if self.organization_id else None,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


# ─── APIKey Model ────────────────────────────────────────────────────

class APIKey(Base):
    """API key model for authenticated API access."""

    __tablename__ = "api_keys"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=uuid.uuid4
    )
    key_prefix: Mapped[str] = mapped_column(String(16), nullable=False, index=False)
    key_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    permissions: Mapped[str] = mapped_column(
        String(512), nullable=False, default="[]"
    )
    rate_limit: Mapped[int | None] = mapped_column(nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    is_revoked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    project_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=False), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    created_by: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=False), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    # Relationships
    project: Mapped["Project | None"] = Relationship(
        back_populates="api_keys",  # type: ignore[assignment]
    )
    created_by_user: Mapped["User | None"] = Relationship(
        back_populates="created_api_keys",  # type: ignore[assignment]
    )

    __table_args__ = (
        Index("ix_api_keys_is_active", "is_active"),
        Index("ix_api_keys_expires_at", "expires_at"),
    )

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "key_prefix": self.key_prefix,
            "name": self.name,
            "permissions": self.permissions,
            "rate_limit": self.rate_limit,
            "is_active": self.is_active,
            "is_revoked": self.is_revoked,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# ─── AuditLog Model ──────────────────────────────────────────────────

class AuditLog(Base):
    """Audit log model for immutable event tracking."""

    __tablename__ = "audit_logs"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=uuid.uuid4
    )
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    actor_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=False), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    target_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=False), nullable=True
    )
    target_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    details: Mapped[str] = mapped_column(Text, nullable=True, default="{}")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Indexes
    __table_args__ = (
        Index("ix_audit_logs_event_type", "event_type"),
        Index("ix_audit_logs_created_at", "created_at"),
        Index("ix_audit_logs_actor_id", "actor_id"),
    )

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "event_type": self.event_type,
            "actor_id": str(self.actor_id) if self.actor_id else None,
            "target_id": str(self.target_id) if self.target_id else None,
            "target_type": self.target_type,
            "details": self.details,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# ─── AuthenticationSession Model ──────────────────────────────────────

class AuthenticationSession(Base):
    """AuthenticationSession model for managing refresh tokens and sessions."""

    __tablename__ = "authentication_sessions"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    token_family: Mapped[str] = mapped_column(String(64), nullable=False, index=False)
    refresh_token_hash: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    user: Mapped["User"] = Relationship(back_populates="auth_sessions")

    __table_args__ = (
        Index("ix_auth_sessions_user_id", "user_id"),
        Index("ix_auth_sessions_token_family", "token_family"),
        Index("ix_auth_sessions_expires_at", "expires_at"),
        Index("ix_auth_sessions_revoked_at", "revoked_at"),
    )

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "token_family": self.token_family,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "revoked_at": self.revoked_at.isoformat() if self.revoked_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# ─── GenerationRequest Model ─────────────────────────────────────────────

class GenerationRequest(Base):
    """GenerationRequest model for API generation requests."""

    __tablename__ = "generation_requests"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    project_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=False), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True
    )
    user_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=False), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(50), default="DRAFT", nullable=False)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    backend_framework: Mapped[str] = mapped_column(String(100), default="fastapi", nullable=False)
    database_type: Mapped[str] = mapped_column(String(50), default="postgresql", nullable=False)
    api_version: Mapped[str] = mapped_column(String(20), default="v1", nullable=False)
    authentication_requirements: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )
    authorization_requirements: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )
    additional_constraints: Mapped[str] = mapped_column(
        Text, nullable=True
    )
    generation_settings: Mapped[str] = mapped_column(
        Text, nullable=False, default="{}"
    )
    architecture_plan: Mapped[str] = mapped_column(
        Text, nullable=True
    )
    resource_definitions: Mapped[str] = mapped_column(
        Text, nullable=True
    )
    endpoint_definitions: Mapped[str] = mapped_column(
        Text, nullable=True
    )
    openapi_specification: Mapped[str] = mapped_column(
        Text, nullable=True
    )
    generated_artifacts: Mapped[str] = mapped_column(
        Text, nullable=True, default="{}"
    )
    validation_results: Mapped[str] = mapped_column(
        Text, nullable=True, default="{}"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    organization: Mapped["Organization"] = Relationship(back_populates="projects")
    project: Mapped["Project | None"] = Relationship(
        back_populates="api_keys",  # type: ignore[assignment]
    )
    user: Mapped["User"] = Relationship(back_populates="auth_sessions")

    __table_args__ = (
        Index("ix_generation_requests_organization_id", "organization_id"),
        Index("ix_generation_requests_status", "status"),
        Index("ix_generation_requests_created_at", "created_at"),
    )

    def to_dict(self) -> dict:
        return {
            "id": str(self.id),
            "organization_id": str(self.organization_id),
            "project_id": str(self.project_id) if self.project_id else None,
            "user_id": str(self.user_id),
            "status": self.status,
            "prompt": self.prompt[:100] + "..." if len(self.prompt) > 100 else self.prompt,
            "normalized_prompt": self.normalized_prompt[:100] + "..." if len(self.normalized_prompt) > 100 else self.normalized_prompt,
            "backend_framework": self.backend_framework,
            "database_type": self.database_type,
            "api_version": self.api_version,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

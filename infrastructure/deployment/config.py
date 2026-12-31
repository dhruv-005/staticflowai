"""StaticFlowAI Deployment Configuration"""

import os
from typing import Optional, List, Dict, Any
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DeploymentSettings(BaseSettings):
    """Deployment configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="STATICFLOW_DEP_",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── Environment ──────────────────────────────────────────────────

    environment: str = Field(
        default="development", description="Deployment environment"
    )
    debug: bool = Field(default=True, description="Debug mode flag")

    # ─── API Deployment ───────────────────────────────────────────────

    api_host: str = Field(default="0.0.0.0", description="API bind host")
    api_port: int = Field(default=8000, description="API bind port")
    api_workers: int = Field(default=1, description="Number of API workers")
    api_host_header: str = Field(
        default="localhost", description="API host header for external access"
    )

    # ─── Frontend Deployment ──────────────────────────────────────────

    frontend_host: str = Field(default="localhost", description="Frontend bind host")
    frontend_port: int = Field(default=3000, description="Frontend bind port")
    frontend_build_dir: str = Field(
        default=".next", description="Frontend production build directory"
    )

    # ─── Worker Deployment ───────────────────────────────────────────

    worker_host: str = Field(default="0.0.0.0", description="Worker bind host")
    worker_port: int = Field(default=9000, description="Worker bind port")
    worker_concurrency: int = Field(default=1, description="Worker concurrency level")

    # ─── Database Deployment ─────────────────────────────────────────

    database_url: str = Field(
        default="postgresql://staticflowai:securepassword@localhost:5432/staticflowai",
        description="Production database URL",
    )
    database_pool_size: int = Field(default=5, description="Production pool size")
    database_max_overflow: int = Field(default=10, description="Max overflow connections")
    database_timeout: int = Field(default=30, description="Connection timeout in seconds")

    # ─── Security ────────────────────────────────────────────────────

    secret_key: str = Field(
        default="change-this-to-a-secure-random-key",
        description="Application secret key",
    )
    cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://127.0.0.1:3000"],
        description="Allowed CORS origins",
    )

    # ─── Monitoring ──────────────────────────────────────────────────

    monitoring_enabled: bool = Field(default=True, description="Enable monitoring")
    health_check_interval: int = Field(default=30, description="Health check interval")

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """Validate environment value."""
        if v not in ("development", "staging", "production"):
            raise ValueError("Environment must be development, staging, or production")
        return v

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == "production"

    @property
    def is_staging(self) -> bool:
        """Check if running in staging mode."""
        return self.environment == "staging"


# Default settings instance
deployment_settings = DeploymentSettings()


def get_deployment_settings() -> DeploymentSettings:
    """Get the deployment settings instance."""
    return deployment_settings
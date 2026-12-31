"""StaticFlowAI Database Configuration"""

import os
from typing import Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """Database configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="STATICFLOW_DB_",
        case_sensitive=False,
        extra="ignore",
    )

    # Connection
    url: str = Field(
        default="postgresql://staticflowai:securepassword@localhost:5432/staticflowai",
        description="Database connection URL",
    )

    # Connection pool
    pool_size: int = Field(default=5, description="Connection pool size")
    max_overflow: int = Field(default=10, description="Maximum overflow connections")
    pool_timeout: int = Field(default=30, description="Connection pool timeout in seconds")
    pool_recycle: int = Field(
        default=3600, description="Connection pool recycle time in seconds"
    )
    pool_pre_ping: bool = Field(
        default=True, description="Enable connection pre-ping health check"
    )

    # Timeouts
    connect_timeout: int = Field(default=10, description="Connection timeout in seconds")
    command_timeout: int = Field(default=30, description="Command timeout in seconds")

    # Echo
    echo: bool = Field(default=False, description="Enable SQL statement logging")
    echo_pool: bool = Field(default=False, description="Enable pool logging")

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        """Validate database URL scheme."""
        if not v:
            raise ValueError("Database URL cannot be empty")
        if not (
            v.startswith("postgresql://")
            or v.startswith("postgresql+psycopg://")
            or v.startswith("sqlite:///")
            or v.startswith("sqlite+aiosqlite:///")
        ):
            raise ValueError(
                "Database URL must use postgresql or sqlite scheme"
            )
        return v

    @field_validator("pool_size")
    @classmethod
    def validate_pool_size(cls, v: int) -> int:
        """Validate pool size is positive."""
        if v < 1:
            raise ValueError("Pool size must be at least 1")
        return v

    @property
    def is_sqlite(self) -> bool:
        """Check if using SQLite."""
        return self.url.startswith("sqlite")

    @property
    def is_postgresql(self) -> bool:
        """Check if using PostgreSQL."""
        return self.url.startswith("postgresql")


# Default settings instance
database_settings = DatabaseSettings()


def get_database_url() -> str:
    """Get the database URL from environment or settings."""
    return os.environ.get(
        "STATICFLOW_DB_URL", database_settings.url
    )


def get_database_settings() -> DatabaseSettings:
    """Get the database settings instance."""
    return database_settings
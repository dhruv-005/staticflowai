"""StaticFlowAI Centralized Configuration"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="STATICFLOW_",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "StaticFlowAI API"
    environment: str = "development"
    debug: bool = True
    api_version: str = "v1"

    # Database
    database_url: str = "postgresql://staticflowai:securepassword@localhost:5432/staticflowai"
    database_pool_size: int = 5
    database_max_overflow: int = 10
    database_timeout: int = 30

    # API
    api_v1_str: str = "/api/v1"
    secret_key: str = "change-this-to-a-secure-random-key"
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # JWT
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30
    secret_key_length: int = 32


settings = Settings()

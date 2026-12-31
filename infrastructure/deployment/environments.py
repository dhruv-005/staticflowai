"""StaticFlowAI Deployment Environments"""

from typing import Dict, Any, Optional
from pydantic import Field
from infrastructure.deployment.config import deployment_settings
from infrastructure.monitoring.config import monitoring_settings


# ─── Development Environment ──────────────────────────────────────────

class DevelopmentEnvironment:
    """Development deployment configuration."""

    @property
    def api_host(self) -> str:
        return "0.0.0.0"

    @property
    def api_port(self) -> int:
        return 8000

    @property
    def debug(self) -> bool:
        return True

    @property
    def workers(self) -> int:
        return 1

    @property
    def database_url(self) -> str:
        return "postgresql://staticflowai:securepassword@localhost:5432/staticflowai"

    @property
    def cors_origins(self) -> list[str]:
        return ["http://localhost:3000", "http://127.0.0.1:3000"]

    @property
    def monitoring_enabled(self) -> bool:
        return True

    @property
    def health_check_interval(self) -> int:
        return 30


# ─── Staging Environment ─────────────────────────────────────────────

class StagingEnvironment:
    """Staging deployment configuration."""

    @property
    def api_host(self) -> str:
        return "0.0.0.0"

    @property
    def api_port(self) -> int:
        return 8000

    @property
    def debug(self) -> bool:
        return False

    @property
    def workers(self) -> int:
        return 2

    @property
    def database_url(self) -> str:
        return os.environ.get(
            "STAGING_DATABASE_URL",
            "postgresql://staticflowai:securepassword@localhost:5432/staticflowai",
        )

    @property
    def cors_origins(self) -> list[str]:
        return ["http://localhost:3000", "http://127.0.0.1:3000", "http://staging.example.com"]

    @property
    def monitoring_enabled(self) -> bool:
        return True

    @property
    def health_check_interval(self) -> int:
        return 15


# ─── Production Environment ──────────────────────────────────────────

class ProductionEnvironment:
    """Production deployment configuration."""

    @property
    def api_host(self) -> str:
        return "0.0.0.0"

    @property
    def api_port(self) -> int:
        return 8000

    @property
    def debug(self) -> bool:
        return False

    @property
    def workers(self) -> int:
        return int(os.environ.get("API_WORKERS", "4"))

    @property
    def database_url(self) -> str:
        return os.environ.get(
            "DATABASE_URL",
            "postgresql://staticflowai:*****@localhost:5432/staticflowai",
        )

    @property
    def database_pool_size(self) -> int:
        return int(os.environ.get("DB_POOL_SIZE", "20"))

    @property
    def database_max_overflow(self) -> int:
        return int(os.environ.get("DB_MAX_OVERFLOW", "30"))

    @property
    def cors_origins(self) -> list[str]:
        return os.environ.get(
            "CORS_ALLOWED_ORIGINS", "https://example.com,https://app.example.com"
        ).split(",")

    @property
    def secret_key(self) -> str:
        return os.environ.get(
            "SECRET_KEY", "change-this-to-a-secure-random-key"
        )

    @property
    def monitoring_enabled(self) -> bool:
        return True

    @property
    def health_check_interval(self) -> int:
        return 10


# ─── Environment Factory ────────────────────────────────────────────

def get_environment() -> str:
    """Get the current deployment environment."""
    return os.environ.get("STATICFLOW_ENVIRONMENT", "development")


def get_settings() -> deployment_settings:
    """Get the appropriate settings based on environment."""
    env = get_environment()
    if env == "development":
        return deployment_settings  # development defaults already set
    elif env == "staging":
        # Staging uses production-like settings with some development conveniences
        return deployment_settings
    else:  # production
        return deployment_settings


# Default environment instances
development = DevelopmentEnvironment()
staging = StagingEnvironment()
production = ProductionEnvironment()
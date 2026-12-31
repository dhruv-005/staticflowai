"""StaticFlowAI Deployment Environment Validation"""

from typing import Dict, Any, List, Optional
from infrastructure.deployment.config import deployment_settings
from infrastructure.deployment.environments import (
    DevelopmentEnvironment,
    StagingEnvironment,
    ProductionEnvironment,
    get_environment,
)
from infrastructure.monitoring.config import monitoring_settings


# ─── Validation Results ──────────────────────────────────────────────

class ValidationError:
    """Represents a validation error."""

    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message

    def __str__(self) -> str:
        return f"{self.field}: {self.message}"


class ValidationResult:
    """Result of environment validation."""

    def __init__(self, valid: bool, errors: List[ValidationError] = None,
                 warnings: List[str] = None):
        self.valid = valid
        self.errors = errors or []
        self.warnings = warnings or []

    def add_error(self, field: str, message: str) -> None:
        """Add a validation error."""
        self.errors.append(ValidationError(field, message))
        self.valid = False

    def add_warning(self, message: str) -> None:
        """Add a warning."""
        self.warnings.append(message)


# ─── Environment Validation ──────────────────────────────────────────

def validate_environment() -> ValidationResult:
    """Validate the deployment environment configuration.

    Checks that required configuration is present for the current environment
    and that development/production settings are appropriate.
    """
    result = ValidationResult(valid=True)
    env = get_environment()

    # Development environment checks
    if env == "development":
        # Development should have reasonable defaults
        if deployment_settings.debug is True:
            result.add_warning(
                "Debug mode is enabled in development - not recommended for CI/CD"
            )

        # Check database URL
        if deployment_settings.database_url.startswith("postgresql://"):
            result.add_warning(
                "Using default development database URL - override with DATABASE_URL"
            )

    # Production environment checks
    elif env == "production":
        # Production must not have debug mode
        if deployment_settings.debug:
            result.add_error("debug", "Debug mode must be False in production")

        # Check secret key
        if deployment_settings.secret_key == "change-this-to-a-secure-random-key":
            result.add_error(
                "secret_key",
                "Production secret key must be changed from the default value",
            )

        # Check CORS origins
        if not deployment_settings.cors_origins or len(deployment_settings.cors_origins) == 0:
            result.add_error("cors_origins", "Production must have CORS origins configured")

        # Check database URL is not the default
        if deployment_settings.database_url.startswith(
            "postgresql://staticflowai:securepassword@"
        ):
            result.add_error(
                "database_url",
                "Production must have a custom database URL, not the default",
            )

        # Check workers
        if deployment_settings.workers < 1:
            result.add_error("workers", "Production must have at least 1 worker")

    # Staging environment checks
    elif env == "staging":
        result.add_warning(
            "Staging environment uses production-like validation"
        )

    # General checks across all environments
    # Check monitoring configuration
    if not monitoring_settings.monitoring_enabled:
        result.add_warning("Monitoring is disabled")

    # Check health check interval
    if monitoring_settings.health_check_interval < 5:
        result.add_warning(
            "Health check interval is very low - may impact performance"
        )

    return result


# ─── Configuration Consistency ───────────────────────────────────────

def validate_configuration_consistency() -> ValidationResult:
    """Validate that deployment configuration is internally consistent.

    Checks for consistency between different setting groups.
    """
    result = ValidationResult(valid=True)

    # API port should be reasonable
    if deployment_settings.api_port < 1 or deployment_settings.api_port > 65535:
        result.add_error("api_port", "API port must be between 1 and 65535")

    # Frontend port should be reasonable
    if deployment_settings.frontend_port < 1 or deployment_settings.frontend_port > 65535:
        result.add_error("frontend_port", "Frontend port must be between 1 and 65535")

    # Worker concurrency should be positive
    if deployment_settings.workers < 1:
        result.add_error("workers", "Worker count must be at least 1")

    # Database pool size should be positive
    if deployment_settings.database_pool_size < 1:
        result.add_error("database_pool_size", "Database pool size must be at least 1")

    # Database max overflow should be >= pool size
    if (
        deployment_settings.database_max_overflow
        < deployment_settings.database_pool_size
    ):
        result.add_error(
            "database_max_overflow",
            "Max overflow must be >= pool size",
        )

    return result


# ─── Convenience Functions ───────────────────────────────────────────

def is_production() -> bool:
    """Check if current environment is production."""
    return get_environment() == "production"

def is_development() -> bool:
    """Check if current environment is development."""
    return get_environment() == "development"

def is_staging() -> bool:
    """Check if current environment is staging."""
    return get_environment() == "staging"


# ─── Environment-Specific Validation ────────────────────────────────

def validate_development() -> ValidationResult:
    """Validate development-specific configuration."""
    return validate_environment()

def validate_production() -> ValidationResult:
    """Validate production-specific configuration."""
    result = validate_configuration_consistency()
    # Add production-specific checks
    env = get_environment()
    if env != "production":
        result.add_error(
            "environment",
            f"Expected production environment, got {env}",
        )
    return result

def validate_staging() -> ValidationResult:
    """Validate staging-specific configuration."""
    result = validate_configuration_consistency()
    env = get_environment()
    if env != "staging":
        result.add_error(
            "environment",
            f"Expected staging environment, got {env}",
        )
    return result


# ─── Export ─────────────────────────────────────────────────────────

__all__ = [
    "ValidationError",
    "ValidationResult",
    "validate_environment",
    "validate_configuration_consistency",
    "is_production",
    "is_development",
    "is_staging",
    "validate_development",
    "validate_production",
    "validate_staging",
]
"""StaticFlowAI Deployment Infrastructure"""

from infrastructure.deployment.config import (
    DeploymentSettings,
    deployment_settings,
    get_deployment_settings,
)
from infrastructure.deployment.environments import (
    DevelopmentEnvironment,
    StagingEnvironment,
    ProductionEnvironment,
    get_environment,
    get_settings,
)
from infrastructure.deployment.validation import (
    ValidationError,
    ValidationResult,
    validate_environment,
    validate_configuration_consistency,
    is_production,
    is_development,
    is_staging,
    validate_development,
    validate_production,
    validate_staging,
)
from infrastructure.deployment.deployment_manager import (
    DeploymentStatus,
    DeploymentManager,
    deploy,
    validate,
    get_deployment_status,
)
from infrastructure.deployment.database_migrations import (
    MigrationDeployer,
    MigrationResult,
    migration_status,
    migrate_environment,
    produce_migrate,
    develop_migrate,
    migration_status,
    migration_count,
    pending_migrations_count,
)
from infrastructure.deployment.deployment_scripts import (
    setup_development,
    setup_production,
    generate_docker_compose,
    write_docker_compose,
    deploy_development,
    deploy_production,
)
from infrastructure.deployment.exceptions import (
    DeploymentError,
    DeploymentConfigurationError,
    DeploymentValidationError,
    DeploymentPrerequisiteError,
    DeploymentMigrationError,
    DeploymentHealthError,
    DockerBuildError,
    DockerComposeError,
    InvalidEnvironmentError,
)
from infrastructure.deployment.middleware import MonitoringMiddleware, add_middleware

__all__ = [
    # Config
    "DeploymentSettings",
    "deployment_settings",
    "get_deployment_settings",
    # Environments
    "DevelopmentEnvironment",
    "StagingEnvironment",
    "ProductionEnvironment",
    "get_environment",
    "get_settings",
    # Validation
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
    # Deployment Manager
    "DeploymentStatus",
    "DeploymentManager",
    "deploy",
    "validate",
    "get_deployment_status",
    # Database Migrations
    "MigrationDeployer",
    "MigrationResult",
    "migrate_environment",
    "produce_migrate",
    "develop_migrate",
    "migration_status",
    "migration_count",
    "pending_migrations_count",
    # Deployment Scripts
    "setup_development",
    "setup_production",
    "generate_docker_compose",
    "write_docker_compose",
    "deploy_development",
    "deploy_production",
    # Exceptions
    "DeploymentError",
    "DeploymentConfigurationError",
    "DeploymentValidationError",
    "DeploymentPrerequisiteError",
    "DeploymentMigrationError",
    "DeploymentHealthError",
    "DockerBuildError",
    "DockerComposeError",
    "InvalidEnvironmentError",
    # Middleware
    "MonitoringMiddleware",
    "add_middleware",
]
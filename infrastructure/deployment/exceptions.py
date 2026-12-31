"""StaticFlowAI Deployment Exceptions"""

from typing import Optional, Dict, Any


class DeploymentError(Exception):
    """Base exception for deployment-related errors."""

    def __init__(
        self,
        message: str,
        code: str = "DEPLOYMENT_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)


class DeploymentConfigurationError(DeploymentError):
    """Raised when deployment configuration is invalid."""

    def __init__(
        self,
        message: str = "Deployment configuration error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DEPLOYMENT_CONFIGURATION_ERROR",
            details=details,
        )


class DeploymentValidationError(DeploymentError):
    """Raised when deployment validation fails."""

    def __init__(
        self,
        message: str = "Deployment validation failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DEPLOYMENT_VALIDATION_ERROR",
            details=details,
        )


class DeploymentPrerequisiteError(DeploymentError):
    """Raised when deployment prerequisites are not met."""

    def __init__(
        self,
        message: str = "Deployment prerequisites not met",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DEPLOYMENT_PREREQUISITE_ERROR",
            details=details,
        )


class DeploymentMigrationError(DeploymentError):
    """Raised when database migration fails."""

    def __init__(
        self,
        message: str = "Database migration failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DEPLOYMENT_MIGRATION_ERROR",
            details=details,
        )


class DeploymentHealthError(DeploymentError):
    """Raised when deployment health checks fail."""

    def __init__(
        self,
        message: str = "Deployment health check failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DEPLOYMENT_HEALTH_ERROR",
            details=details,
        )


class DockerBuildError(DeploymentError):
    """Raised when Docker build fails."""

    def __init__(
        self,
        message: str = "Docker build failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DOCKER_BUILD_ERROR",
            details=details,
        )


class DockerComposeError(DeploymentError):
    """Raised when Docker Compose generation or execution fails."""

    def __init__(
        self,
        message: str = "Docker Compose error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DOCKER_COMPOSE_ERROR",
            details=details,
        )


class InvalidEnvironmentError(DeploymentError):
    """Raised when the deployment environment is invalid."""

    def __init__(
        self,
        message: str = "Invalid deployment environment",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DEPLOYMENT_INVALID_ENVIRONMENT",
            details=details,
        )
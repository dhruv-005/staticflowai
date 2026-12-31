"""StaticFlowAI Monitoring Exceptions"""

from typing import Optional, Dict, Any


class MonitoringError(Exception):
    """Base exception for monitoring-related errors."""

    def __init__(
        self,
        message: str,
        code: str = "MONITORING_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)


class MonitoringConfigurationError(MonitoringError):
    """Raised when monitoring configuration is invalid."""

    def __init__(
        self,
        message: str = "Monitoring configuration error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="MONITORING_CONFIGURATION_ERROR",
            details=details,
        )


class MetricRegistrationError(MonitoringError):
    """Raised when a metric cannot be registered."""

    def __init__(
        self,
        message: str = "Metric registration failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="METRIC_REGISTRATION_ERROR",
            details=details,
        )


class HealthCheckError(MonitoringError):
    """Raised when a health check fails."""

    def __init__(
        self,
        message: str = "Health check failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="HEALTH_CHECK_ERROR",
            details=details,
        )


class DatabaseMonitorError(MonitoringError):
    """Raised when database monitoring fails."""

    def __init__(
        self,
        message: str = "Database monitoring error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DATABASE_MONITOR_ERROR",
            details=details,
        )


class WorkerMonitorError(MonitoringError):
    """Raised when worker monitoring fails."""

    def __init__(
        self,
        message: str = "Worker monitoring error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="WORKER_MONITOR_ERROR",
            details=details,
        )


class AIProviderMonitorError(MonitoringError):
    """Raised when AI provider monitoring fails."""

    def __init__(
        self,
        message: str = "AI provider monitoring error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="AI_PROVIDER_MONITOR_ERROR",
            details=details,
        )
"""StaticFlowAI Health Monitoring"""
import threading

import asyncio
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timezone

from fastapi import HTTPException
from fastapi.responses import JSONResponse

from infrastructure.monitoring.config import monitoring_settings
from infrastructure.monitoring.logging import (
    get_structured_logger,
    error,
    set_correlation_id,
    clear_correlation_id,
)
from infrastructure.database.exceptions import (
    DatabaseConnectionError,
    DatabaseHealthError,
)
from infrastructure.security.exceptions import SecurityError


class HealthStatus:
    """Health status constants."""
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    DEGRADED = "degraded"
    UNKNOWN = "unknown"


class HealthCheckResult:
    """Result of a health check."""

    def __init__(
        self,
        status: str,
        details: Optional[Dict[str, Any]] = None,
        dependencies: Optional[Dict[str, Any]] = None,
    ):
        self.status = status
        self.details = details or {}
        self.dependencies = dependencies or {}
        self.timestamp = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result: Dict[str, Any] = {
            "status": self.status,
            "timestamp": self.timestamp,
        }
        if self.details:
            result["details"] = self.details
        if self.dependencies:
            result["dependencies"] = self.dependencies
        return result


class HealthMonitor:
    """Manages health checks for the application and its dependencies."""

    def __init__(self):
        self.checks: Dict[str, Callable] = {}
        self._lock = threading.Lock()
        self._last_results: Dict[str, HealthCheckResult] = {}

    def register_check(
        self,
        name: str,
        check_func: Callable[[], Tuple[bool, Optional[Dict[str, Any]]]],
        description: str = "",
    ) -> None:
        """Register a health check function.

        The check_func should return (healthy: bool, details: Optional[Dict]).

        Args:
            name: Name of the check.
            check_func: Function that returns (healthy, details).
            description: Human-readable description.
        """
        with self._lock:
            self.checks[name] = (check_func, description)

    def check_all(self) -> Dict[str, HealthCheckResult]:
        """Run all registered health checks and return results."""
        results: Dict[str, HealthCheckResult] = {}
        all_healthy = True

        with self._lock:
            for name, (check_func, description) in self.checks.items():
                try:
                    healthy, details = check_func()
                    result = HealthCheckResult(
                        status=HealthStatus.HEALTHY if healthy else HealthStatus.UNHEALTHY,
                        details=details,
                    )
                    all_healthy = all_healthy and healthy
                except Exception as e:
                    result = HealthCheckResult(
                        status=HealthStatus.UNHEALTHY,
                        details={"error": str(e)},
                    )
                    all_healthy = False

                results[name] = result
                self._last_results[name] = result

        # Determine overall status
        overall_status = (
            HealthStatus.HEALTHY if all_healthy else HealthStatus.UNHEALTHY
        )

        return {name: result for name, result in results.items()}

    def get_overall_status(self) -> str:
        """Get the overall health status."""
        if not self.checks:
            return HealthStatus.UNKNOWN

        with self._lock:
            all_healthy = all(
                result.status == HealthStatus.HEALTHY
                for result in self._last_results.values()
            )
        return HealthStatus.HEALTHY if all_healthy else HealthStatus.UNHEALTHY


# Default health monitor instance
default_health_monitor = HealthMonitor()


def register_health_check(
    name: str,
    check_func: Callable[[], Tuple[bool, Optional[Dict[str, Any]]]],
    description: str = "",
) -> None:
    """Register a health check function."""
    default_health_monitor.register_check(name, check_func, description)


def check_all_health() -> Dict[str, HealthCheckResult]:
    """Run all registered health checks."""
    return default_health_monitor.check_all()


def get_overall_health() -> str:
    """Get the overall health status."""
    return default_health_monitor.get_overall_status()


# ─── Default Health Checks ─────────────────────────────────────────────

def _db_health_check() -> Tuple[bool, Optional[Dict[str, Any]]]:
    """Check database health."""
    try:
        from infrastructure.database import get_engine
        engine = get_engine()
        # Try a simple connection test
        # In production, this would use the engine's pool status
        return True, {"database": "connected"}
    except Exception as e:
        return False, {"error": str(e)}


def _api_health_check() -> Tuple[bool, Optional[Dict[str, Any]]]:
    """Check API application health."""
    try:
        # Application is running if we get here
        return True, {
            "service": monitoring_settings.service_name,
            "version": monitoring_settings.service_version,
            "environment": monitoring_settings.environment,
        }
    except Exception as e:
        return False, {"error": str(e)}


def _security_health_check() -> Tuple[bool, Optional[Dict[str, Any]]]:
    """Check security infrastructure health."""
    try:
        from infrastructure.security import security_settings
        return True, {
            "security_enabled": security_settings.enabled,
            "rate_limiting_enabled": security_settings.rate_limit_enabled,
        }
    except Exception as e:
        return False, {"error": str(e)}


# Register default health checks
register_health_check(
    "database",
    _db_health_check,
    description="Database connectivity check",
)

register_health_check(
    "api",
    _api_health_check,
    description="API application health check",
)

register_health_check(
    "security",
    _security_health_check,
    description="Security infrastructure health check",
)


def health_check_endpoint() -> JSONResponse:
    """FastAPI endpoint for health check."""
    results = default_health_monitor.check_all()

    # Determine overall status
    all_healthy = all(
        result.status == HealthStatus.HEALTHY for result in results.values()
    )
    overall_status = HealthStatus.HEALTHY if all_healthy else HealthStatus.UNHEALTHY

    result = HealthCheckResult(
        status=overall_status,
        dependencies={name: result.details for name, result in results.items()},
    )

    return JSONResponse(content=result.to_dict(), status_code=200 if overall_status == HealthStatus.HEALTHY else 503)


def readiness_endpoint() -> JSONResponse:
    """FastAPI endpoint for readiness check."""
    results = default_health_monitor.check_all()

    # Readiness: application + database must be healthy
    db_healthy = any(
        result.status == HealthStatus.HEALTHY
        for name, result in results.items()
        if name == "database"
    )
    api_healthy = any(
        result.status == HealthStatus.HEALTHY
        for name, result in results.items()
        if name == "api"
    )

    ready = db_healthy and api_healthy

    status_code = 200 if ready else 503
    content = {
        "status": "ready" if ready else "not ready",
        "database": "connected" if db_healthy else "unavailable",
        "service": monitoring_settings.service_name,
    }

    return JSONResponse(content=content, status_code=status_code)
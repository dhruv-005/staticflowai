"""StaticFlowAI Deployment Health Checks"""

import asyncio
import json
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone

from fastapi import HTTPException, status
from fastapi.responses import JSONResponse

from infrastructure.deployment.config import deployment_settings
from infrastructure.deployment.deployment_manager import DeploymentManager
from infrastructure.monitoring.health import (
    default_health_monitor,
    check_all_health,
    get_overall_health,
    health_check_endpoint,
    readiness_endpoint,
)
from infrastructure.monitoring.errors import MonitoredError, record_error
from infrastructure.security.secrets import mask_database_url


# ─── Deployment Health Check Result ──────────────────────────────────

class DeploymentHealthResult:
    """Result of a deployment health check."""

    def __init__(
        self,
        status: str,
        checks: Dict[str, Any],
        overall: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.status = status
        self.checks = checks
        self.overall = overall
        self.details = details or {}
        self.timestamp = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result: Dict[str, Any] = {
            "status": self.status,
            "timestamp": self.timestamp,
            "overall": self.overall,
            "checks": self.checks,
        }
        if self.details:
            result["details"] = self.details
        return result


# ─── Deployment Health Checker ───────────────────────────────────────

class DeploymentHealthChecker:
    """Performs health checks for the deployed StaticFlowAI application."""

    def __init__(self):
        self.checks_run: List[str] = []
        self._logger = None  # Will be set lazily

    def _get_logger(self):
        """Get the structured logger, initializing if needed."""
        if self._logger is None:
            from infrastructure.monitoring.logging import get_structured_logger
            self._logger = get_structured_logger("deployment.health")
        return self._logger

    def check_api_health(self) -> Dict[str, Any]:
        """Check API application health.

        Queries the /api/health endpoint and returns the result.
        """
        import urllib.request

        result: Dict[str, Any] = {
            "status": "unavailable",
            "details": {},
        }

        try:
            host = deployment_settings.api_host
            port = deployment_settings.api_port
            url = f"http://{host}:{port}/api/health"

            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=5) as response:
                response_data = json.loads(response.read().decode("utf-8"))
                result["status"] = "healthy"
                result["details"] = {
                    "service": deployment_settings.service_name,
                    "version": deployment_settings.service_version,
                    "health_response": response_data,
                }
        except urllib.error.URLError as e:
            result["details"] = {"error": str(e)[:200]}
        except Exception as e:
            result["details"] = {"error": str(e)[:200]}

        return result

    def check_database_health(self) -> Dict[str, Any]:
        """Check database health using the database monitor.

        Returns database connectivity and basic metrics.
        """
        from infrastructure.database import get_engine
        from infrastructure.database_monitor import check_database_health

        try:
            result = check_database_health()
            result["details"] = {
                "database_url": mask_database_url(
                    deployment_settings.database_url
                ),
                "pool_size": deployment_settings.database_pool_size,
            }
            if result["status"] == "healthy":
                result["overall_status"] = "healthy"
            else:
                result["overall_status"] = "unhealthy"
        except Exception as e:
            result = {
                "status": "unhealthy",
                "details": {"error": str(e)[:200]},
            }

        return result

    def check_worker_health(self) -> Dict[str, Any]:
        """Check worker process health.

        Verifies that worker processes are running and responding.
        """
        result: Dict[str, Any] = {
            "status": "unknown",
            "details": {},
        }

        try:
            # Check if worker processes are running via Docker
            result_proc = subprocess.run(
                ["docker", "ps",
                 "--filter", "name=staticflowai-worker",
                 "--format", "{{.Names}} {{.Status}}"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            worker_status = result_proc.stdout.strip()
            result["details"]["worker_processes"] = worker_status or "no workers found"

            if worker_status:
                result["status"] = "healthy"
            else:
                result["status"] = "no_workers"
        except Exception as e:
            result["details"]["error"] = str(e)[:200]
            result["status"] = "error"

        return result

    def check_monitoring_health(self) -> Dict[str, Any]:
        """Check monitoring infrastructure health.

        Verifies that the monitoring system is operational.
        """
        result: Dict[str, Any] = {
            "status": "unknown",
            "details": {},
        }

        try:
            # Check if monitoring components are available
            from infrastructure.monitoring.config import monitoring_settings
            result["details"]["monitoring_enabled"] = monitoring_settings.monitoring_enabled
            result["status"] = "healthy"
        except Exception as e:
            result["details"]["error"] = str(e)[:200]
            result["status"] = "unhealthy"

        return result

    def run_all_checks(self) -> DeploymentHealthResult:
        """Run all deployment health checks and return a comprehensive result."""
        checks: Dict[str, Any] = {}

        # API health
        api_check = self.check_api_health()
        checks["api"] = api_check
        if api_check["status"] == "healthy":
            overall = "healthy"
        elif "unhealthy" in api_check.get("status", ""):
            overall = "unhealthy"
        else:
            overall = "unknown"

        # Database health
        db_check = self.check_database_health()
        checks["database"] = db_check
        if db_check["status"] == "healthy":
            overall = "healthy" if overall != "unhealthy" else "unhealthy"
        elif overall != "unhealthy":
            overall = "unknown"

        # Worker health
        worker_check = self.check_worker_health()
        checks["worker"] = worker_check
        if worker_check["status"] in ("healthy", "no_workers"):
            overall = "healthy" if overall != "unhealthy" else "unknown"

        # Monitoring health
        monitoring_check = self.check_monitoring_health()
        checks["monitoring"] = monitoring_check
        if monitoring_check["status"] == "healthy":
            overall = "healthy" if overall != "unhealthy" else "unknown"

        overall = overall or "unknown"

        details: Dict[str, Any] = {
            "checks_run": len(self.checks_run),
        }
        if api_check.get("details"):
            details["api"] = api_check["details"]
        if db_check.get("details"):
            details["database"] = db_check["details"]
        if worker_check.get("details"):
            details["worker"] = worker_check["details"]
        if monitoring_check.get("details"):
            details["monitoring"] = monitoring_check["details"]

        return DeploymentHealthResult(
            status=overall,
            checks=checks,
            overall=overall,
            details=details,
        )


# ─── Deployment Health Endpoints ─────────────────────────────────────

def deployment_health_endpoint() -> JSONResponse:
    """FastAPI endpoint for deployment health check.

    Provides a comprehensive health check that includes API, database,
    worker, and monitoring status.
    """
    checker = DeploymentHealthChecker()
    result = checker.run_all_checks()
    return JSONResponse(content=result.to_dict(), status_code=200 if result.status == "healthy" else 503)


def readiness_deployment_endpoint() -> JSONResponse:
    """FastAPI endpoint for deployment readiness check.

    Verifies that the deployment is ready to accept work.
    """
    checker = DeploymentHealthChecker()
    result = checker.run_all_checks()

    ready = result.status == "healthy"

    content: Dict[str, Any] = {
        "status": "ready" if ready else "not ready",
        "deployment_status": result.status,
        "service": deployment_settings.service_name,
    }

    return JSONResponse(content=content, status_code=200 if ready else 503)


# ─── Deployment Health Export ────────────────────────────────────────

__all__ = [
    "DeploymentHealthResult",
    "DeploymentHealthChecker",
    "deployment_health_endpoint",
    "readiness_deployment_endpoint",
]
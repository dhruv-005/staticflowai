"""StaticFlowAI Deployment Manager"""

import subprocess
import sys
import os
from typing import Dict, Any, List, Optional, Tuple
from infrastructure.deployment.config import deployment_settings
from infrastructure.deployment.environments import (
    DevelopmentEnvironment,
    StagingEnvironment,
    ProductionEnvironment,
    get_environment,
)
from infrastructure.deployment.validation import (
    validate_environment,
    validate_configuration_consistency,
    is_production,
    is_development,
    validate_production,
    validate_staging,
)
from infrastructure.monitoring.config import monitoring_settings


# ─── Deployment Status ───────────────────────────────────────────────

class DeploymentStatus:
    """Deployment status constants."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# ─── Deployment Manager ──────────────────────────────────────────────

class DeploymentManager:
    """Orchestrates the deployment process for StaticFlowAI."""

    def __init__(self, environment: Optional[str] = None):
        self.environment = environment or get_environment()
        self.settings = deployment_settings
        self.env = self._get_environment_class()
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def _get_environment_class(self):
        """Get the appropriate environment class."""
        env = self.environment
        if env == "development":
            return DevelopmentEnvironment()
        elif env == "staging":
            return StagingEnvironment()
        else:  # production
            return ProductionEnvironment()

    def validate(self) -> bool:
        """Validate the deployment configuration.

        Runs both environment-specific and configuration consistency checks.
        """
        self.errors = []
        self.warnings = []

        # Run environment validation
        env_result = validate_environment()
        if not env_result.valid:
            for error in env_result.errors:
                self.errors.append(f"Environment: {error.message}")

        # Run configuration consistency checks
        config_result = validate_configuration_consistency()
        if not config_result.valid:
            for error in config_result.errors:
                self.errors.append(f"Configuration: {error.message}")

        # Add any warnings
        for warning in env_result.warnings:
            self.warnings.append(f"Environment: {warning}")
        for warning in config_result.warnings:
            self.warnings.append(f"Configuration: {warning}")

        return len(self.errors) == 0

    def check_prerequisites(self) -> bool:
        """Check that required prerequisites are available.

        Verifies that essential tools and configurations exist
        before deployment proceeds.
        """
        self.errors = []

        # Check Docker availability
        try:
            result = subprocess.run(
                ["docker", "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode != 0:
                self.errors.append("Docker not available")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self.errors.append("Docker not available")

        # Check Docker Compose availability
        try:
            result = subprocess.run(
                ["docker-compose", "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode != 0:
                self.errors.append("Docker Compose not available")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self.errors.append("Docker Compose not available")

        # Check Python availability
        try:
            result = subprocess.run(
                [sys.executable, "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
        except Exception:
            self.errors.append("Python not available")

        return len(self.errors) == 0

    def run_migrations(self) -> bool:
        """Run database migrations using Alembic.

        Executes 'alembic upgrade head' to apply all pending migrations.
        Returns True if migrations succeeded or were already up to date.
        """
        errors = []

        try:
            result = subprocess.run(
                [sys.executable, "-m", "alembic", "upgrade", "head"],
                cwd="/workspaces/staticflowai/apps/api",
                capture_output=True,
                text=True,
                timeout=120,
            )

            if result.returncode != 0:
                errors.append(
                    f"Migrations failed: {result.stderr[:500]}"
                )
            else:
                # Also check if there are pending migrations
                pending_result = subprocess.run(
                    [sys.executable, "-m", "alembic", "current"],
                    cwd="/workspaces/staticflowai/apps/api",
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if pending_result.returncode == 0:
                    # Check if there's a head revision
                    head_result = subprocess.run(
                        [sys.executable, "-m", "alembic", "show_head"],
                        cwd="/workspaces/staticflowai/apps/api",
                        capture_output=True,
                        text=True,
                        timeout=30,
                    )
        except Exception as e:
            errors.append(f"Migration error: {str(e)[:500]}")

        if errors:
            for error in errors:
                self.errors.append(error)
            return False

        return True

    def health_check(self) -> Dict[str, Any]:
        """Run deployment health checks.

        Verifies that the deployed application is responding correctly.
        """
        results: Dict[str, Any] = {
            "status": "unknown",
            "checks": {},
        }

        # Check if Docker is running services
        try:
            result = subprocess.run(
                ["docker", "ps", "--filter", "name=staticflowai-",
                 "--format", "{{.Names}} {{.Status}}"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            services = result.stdout.strip().split("\n") if result.stdout else []
            results["checks"]["docker_services"] = len(services)
            results["checks"]["docker_services_list"] = services
        except Exception as e:
            results["checks"]["docker_services"] = f"error: {str(e)[:100]}"

        # Check if API is responding
        try:
            import urllib.request
            url = f"http://{deployment_settings.api_host}:{deployment_settings.api_port}/api/health"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=5) as response:
                results["checks"]["api_health"] = response.read().decode(
                    "utf-8", errors="replace"
                )
                results["status"] = "healthy"
        except Exception as e:
            results["checks"]["api_health"] = f"unreachable: {str(e)[:100]}"
            results["status"] = "unhealthy"

        # Determine overall status
        if results["status"] == "healthy" and not self.errors:
            results["status"] = "healthy"
        elif self.errors:
            results["status"] = "failed"
        else:
            results["status"] = "unhealthy"

        return results

    def deploy(self) -> Dict[str, Any]:
        """Execute the full deployment pipeline.

        Runs validation, prerequisites checks, migrations, and health checks
        in sequence. Returns a comprehensive status report.
        """
        results: Dict[str, Any] = {
            "status": DeploymentStatus.PENDING,
            "errors": [],
            "warnings": [],
            "steps": [],
        }

        # Step 1: Validation
        results["steps"].append("validating")
        if not self.validate():
            results["status"] = DeploymentStatus.FAILED
            results["errors"].extend(self.errors)
            results["warnings"].extend(self.warnings)
            return results

        # Step 2: Prerequisites
        results["steps"].append("checking-prerequisites")
        if not self.check_prerequisites():
            results["status"] = DeploymentStatus.FAILED
            results["errors"].append("Prerequisites check failed")
            return results

        # Step 3: Migrations
        results["steps"].append("running-migrations")
        if not self.run_migrations():
            results["status"] = DeploymentStatus.FAILED
            results["errors"].append("Database migrations failed")
            return results

        # Step 4: Health check
        results["steps"].append("health-check")
        health = self.health_check()
        results["checks"] = health.get("checks", {})
        if health["status"] == "healthy":
            results["warnings"].append("Health check passed")
        else:
            results["errors"].append("Health check failed")

        # Final status
        if not self.errors and not any(
            e in results["errors"] for e in self.errors
        ):
            results["status"] = DeploymentStatus.COMPLETED
        elif self.errors:
            results["status"] = DeploymentStatus.FAILED
        else:
            results["status"] = DeploymentStatus.FAILED

        results["warnings"].extend(self.warnings)
        return results

    def get_status(self) -> Dict[str, Any]:
        """Get current deployment status."""
        return {
            "environment": self.environment,
            "status": self.status if hasattr(self, "status") else "unknown",
            "errors": self.errors,
            "warnings": self.warnings,
        }


# ─── Convenience Functions ───────────────────────────────────────────

def deploy(environment: Optional[str] = None) -> Dict[str, Any]:
    """Run deployment for the specified environment."""
    manager = DeploymentManager(environment)
    return manager.deploy()


def validate(environment: Optional[str] = None) -> Dict[str, Any]:
    """Validate deployment configuration for the specified environment."""
    manager = DeploymentManager(environment)
    manager.validate()
    return {
        "status": "valid" if len(manager.errors) == 0 else "invalid",
        "errors": manager.errors,
        "warnings": manager.warnings,
    }


def get_deployment_status() -> Dict[str, Any]:
    """Get current deployment status."""
    manager = DeploymentManager()
    return manager.get_status()


# ─── Export ──────────────────────────────────────────────────────────

__all__ = [
    "DeploymentStatus",
    "DeploymentManager",
    "deploy",
    "validate",
    "get_deployment_status",
]
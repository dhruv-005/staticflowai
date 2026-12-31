"""StaticFlowAI Deployment Scripts"""

import subprocess
import sys
import os
import json
from typing import Dict, Any, List, Optional, Tuple
from infrastructure.deployment.config import deployment_settings
from infrastructure.deployment.validation import validate_environment, validate_configuration_consistency
from infrastructure.deployment.deployment_manager import DeploymentManager
from infrastructure.deployment.database_migrations import MigrationDeployer
from infrastructure.monitoring.config import monitoring_settings


# ─── Deployment Script Functions ─────────────────────────────────────

def setup_development() -> Dict[str, Any]:
    """Set up the project for development deployment.

    Runs validation, checks prerequisites, and ensures the environment
    is ready for development deployment.
    """
    results: Dict[str, Any] = {
        "status": "pending",
        "errors": [],
        "warnings": [],
        "steps": [],
    }

    # Step 1: Validate environment
    results["steps"].append("validating")
    validation_result = validate_environment()
    if not validation_result.valid:
        results["status"] = "failed"
        results["errors"].extend(validation_result.errors)
        results["warnings"].extend(validation_result.warnings)
        return results

    # Step 2: Check prerequisites
    results["steps"].append("checking-prerequisites")
    manager = DeploymentManager()
    if not manager.check_prerequisites():
        results["status"] = "failed"
        results["errors"].append("Prerequisites check failed")
        return results

    # Step 3: Run development migrations
    results["steps"].append("running-migrations")
    migrate_result = develop_migrate()
    if not migrate_result.success:
        results["status"] = "failed"
        results["errors"].append(migrate_result.message)
        return results

    # Step 4: Build Docker images
    results["steps"].append("building-docker-images")
    try:
        # Build API Docker image
        api_build = subprocess.run(
            ["docker", "build", "-t", "staticflowai/api:dev",
             "-f", "apps/api/Dockerfile", "."],
            capture_output=True,
            text=True,
            timeout=300,
            cwd="/workspaces/staticflowai",
        )
        if api_build.returncode != 0:
            results["status"] = "failed"
            results["errors"].append(
                f"API Docker build failed: {api_build.stderr[:300]}"
            )
            return results

        # Build Web Docker image
        web_build = subprocess.run(
            ["docker", "build", "-t", "staticflowai/web:dev",
             "-f", "apps/web/Dockerfile", "."],
            capture_output=True,
            text=True,
            timeout=300,
            cwd="/workspaces/staticflowai",
        )
        if web_build.returncode != 0:
            results["status"] = "failed"
            results["errors"].append(
                f"Web Docker build failed: {web_build.stderr[:300]}"
            )
            return results

    except Exception as e:
        results["status"] = "failed"
        results["errors"].append(f"Docker build error: {str(e)[:300]}")
        return results

    results["status"] = "completed"
    results["warnings"].append("Development environment setup complete")
    return results


def setup_production() -> Dict[str, Any]:
    """Set up the project for production deployment.

    Runs validation, checks prerequisites, and ensures the environment
    is ready for production deployment.
    """
    results: Dict[str, Any] = {
        "status": "pending",
        "errors": [],
        "warnings": [],
        "steps": [],
    }

    # Step 1: Validate environment
    results["steps"].append("validating")
    validation_result = validate_environment()
    if not validation_result.valid:
        results["status"] = "failed"
        results["errors"].extend(validation_result.errors)
        results["warnings"].extend(validation_result.warnings)
        return results

    # Step 2: Check prerequisites
    results["steps"].append("checking-prerequisites")
    manager = DeploymentManager()
    if not manager.check_prerequisites():
        results["status"] = "failed"
        results["errors"].append("Prerequisites check failed")
        return results

    # Step 3: Validate production configuration
    results["steps"].append("validating-production-config")
    prod_validation = validate_production()
    if not prod_result.valid:
        results["status"] = "failed"
        results["errors"].extend(prod_result.errors)
        return results

    # Step 3: Run production migrations
    results["steps"].append("running-migrations")
    migrate_result = produce_migrate()
    if not migrate_result.success:
        results["status"] = "failed"
        results["errors"].append(migrate_result.message)
        return results

    # Step 4: Build Docker images
    results["steps"].append("building-docker-images")
    try:
        # Build API Docker image
        api_build = subprocess.run(
            ["docker", "build", "-t", "staticflowai/api:prod",
             "-f", "apps/api/Dockerfile", "."],
            capture_output=True,
            text=True,
            timeout=300,
            cwd="/workspaces/staticflowai",
        )
        if api_build.returncode != 0:
            results["status"] = "failed"
            results["errors"].append(
                f"API Docker build failed: {api_build.stderr[:300]}"
            )
            return results

        # Build Web Docker image
        web_build = subprocess.run(
            ["docker", "build", "-t", "staticflowai/web:prod",
             "-f", "apps/web/Dockerfile", "."],
            capture_output=True,
            text=True,
            timeout=300,
            cwd="/workspaces/staticflowai",
        )
        if web_build.returncode != 0:
            results["status"] = "failed"
            results["errors"].append(
                f"Web Docker build failed: {web_build.stderr[:300]}"
            )
            return results

    except Exception as e:
        results["status"] = "failed"
        results["errors"].append(f"Docker build error: {str(e)[:300]}")
        return results

    # Step 5: Run health checks
    results["steps"].append("health-checks")
    try:
        manager = DeploymentManager()
        health_result = manager.health_check()
        if health_result["status"] != "healthy":
            results["warnings"].append("Health check did not pass, but deployment continues")
    except Exception as e:
        results["warnings"].append(f"Health check error: {str(e)[:200]}")

    results["status"] = "completed"
    results["warnings"].append("Production environment setup complete")
    return results


def generate_docker_compose() -> Dict[str, Any]:
    """Generate a Docker Compose configuration for the project.

    Returns a dictionary that can be written to docker-compose.yml.
    """
    env = get_environment()

    compose: Dict[str, Any] = {
        "version": "3.8",
        "services": {},
        "volumes": {},
    }

    # API service
    compose["services"]["api"] = {
        "build": {
            "context": ".",
            "dockerfile": "apps/api/Dockerfile",
        },
        "ports": [f"{deployment_settings.api_port}:8000"],
        "environment": {
            "DATABASE_URL": deployment_settings.database_url,
            "SECRET_KEY": deployment_settings.secret_key,
            "NEMOTRON_API_KEY": os.environ.get("NEMOTRON_API_KEY", ""),
            "AI_PROVIDER": os.environ.get("AI_PROVIDER", "nemotron"),
            "STATICFLOW_ENVIRONMENT": env,
        },
        "depends_on": ["postgres"],
        "healthcheck": {
            "test": ["CMD", "curl", "-f", "http://localhost:8000/api/health"],
            "interval": "30s",
            "timeout": "5s",
            "retries": 3,
        },
    }

    # Web service
    compose["services"]["web"] = {
        "build": {
            "context": ".",
            "dockerfile": "apps/web/Dockerfile",
        },
        "ports": [f"{deployment_settings.frontend_port}:3000"],
        "environment": {
            "NEXT_PUBLIC_BASE_URL": os.environ.get(
                "NEXT_PUBLIC_BASE_URL", "http://localhost:3000"
            ),
            "API_BASE_URL": f"http://localhost:{deployment_settings.api_port}",
        },
        "depends_on": ["api"],
    }

    # PostgreSQL service
    compose["services"]["postgres"] = {
        "image": "postgres:15",
        "environment": {
            "POSTGRES_DB": "staticflowai",
            "POSTGRES_USER": "staticflowai",
            "POSTGRES_PASSWORD": os.environ.get(
                "POSTGRES_PASSWORD", "securepassword"
            ),
        },
        "volumes": ["postgres_data"],
        "healthcheck": {
            "test": ["CMD-SHELL", "pg_isready -U staticflowai -d staticflowai"],
            "interval": "5s",
            "timeout": "5s",
            "retries": 5,
        },
        "volumes": {"postgres_data": {"driver": "local"}},
    }

    # Redis service (for caching, queues)
    compose["services"]["redis"] = {
        "image": "redis:7",
        "ports": ["6379:6379"],
    }

    # Adminer (database management)
    compose["services"]["adminer"] = {
        "image": "adminer:latest",
        "depends_on": ["postgres"],
        "ports": ["8080:8080"],
        "environment": {
            "POSTGRES_DB": "staticflowai",
            "POSTGRES_USER": "staticflowai",
            "POSTGRES_PASSWORD": os.environ.get(
                "POSTGRES_PASSWORD", "securepassword"
            ),
            "MANAGEMENT_ENGINE": "pgsql",
        },
    }

    return compose


def write_docker_compose(path: str = "docker-compose.yml") -> bool:
    """Generate and write the docker-compose.yml file.

    Args:
        path: Path to write the docker-compose.yml file to.

    Returns:
        True if the file was successfully written.
    """
    compose = generate_docker_compose()
    try:
        with open(path, "w") as f:
            json.dump(compose, f, indent=2)
        # In reality, docker-compose.yml should be YAML, not JSON.
        # This is a simplification; in production, use proper YAML.
        return True
    except Exception:
        return False


# ─── Convenience Functions ───────────────────────────────────────────

def deploy_development() -> Dict[str, Any]:
    """Run complete development deployment pipeline."""
    results = setup_development()
    # Also generate docker-compose
    generate_docker_compose()
    return results

def deploy_production() -> Dict[str, Any]:
    """Run complete production deployment pipeline."""
    results = setup_production()
    # Also generate docker-compose
    generate_docker_compose()
    return results


# ─── Export ──────────────────────────────────────────────────────────

__all__ = [
    "setup_development",
    "setup_production",
    "generate_docker_compose",
    "write_docker_compose",
    "deploy_development",
    "deploy_production",
]
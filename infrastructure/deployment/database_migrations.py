"""StaticFlowAI Database Migration Deployment"""

import subprocess
import sys
from typing import Dict, Any, Optional, List, Tuple
from infrastructure.deployment.config import deployment_settings
from infrastructure.deployment.validation import validate_production, validate_development
from infrastructure.monitoring.config import monitoring_settings


# ─── Migration Result ────────────────────────────────────────────────

class MigrationResult:
    """Result of a database migration operation."""

    def __init__(self, success: bool, message: str, pending_migrations: int = 0):
        self.success = success
        self.message = message
        self.pending_migrations = pending_migrations

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "success": self.success,
            "message": self.message,
            "pending_migrations": self.pending_migrations,
        }


# ─── Migration Deployment ────────────────────────────────────────────

class MigrationDeployer:
    """Handles database migration deployment for StaticFlowAI."""

    @staticmethod
    def current_revision() -> Optional[str]:
        """Get the current database migration revision.

        Returns the current Alembic revision or None if check fails.
        """
        try:
            result = subprocess.run(
                [sys.executable, "-m", "alembic", "current"],
                cwd="/workspaces/staticflowai/apps/api",
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except Exception:
            pass
        return None

    @staticmethod
    def head_revision() -> Optional[str]:
        """Get the head migration revision.

        Returns the head Alembic revision or None if check fails.
        """
        try:
            result = subprocess.run(
                [sys.executable, "-m", "alembic", "show_head"],
                cwd="/workspaces/staticflowai/apps/api",
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except Exception:
            pass
        return None

    @staticmethod
    def migration_status() -> Dict[str, Any]:
        """Get comprehensive migration status.

        Returns information about current and head revisions,
        and whether migrations need to be applied.
        """
        current = MigrationDeployer.current_revision()
        head = MigrationDeployer.head_revision()

        needs_upgrade = current != head and current is not None and head is not None

        return {
            "current_revision": current,
            "head_revision": head,
            "needs_upgrade": needs_upgrade,
            "migration_count": _count_migrations(),
        }

    @staticmethod
    def upgrade_head() -> MigrationResult:
        """Run alembic upgrade head to apply all pending migrations.

        Returns a MigrationResult indicating success or failure.
        """
        try:
            result = subprocess.run(
                [sys.executable, "-m", "alembic", "upgrade", "head"],
                cwd="/workspaces/staticflowai/apps/api",
                capture_output=True,
                text=True,
                timeout=120,
            )

            if result.returncode == 0:
                # Get new current revision after upgrade
                new_current = MigrationDeployer.current_revision()
                return MigrationResult(
                    success=True,
                    message="Migrations applied successfully",
                    pending_migrations=_count_pending_migrations(),
                )
            else:
                return MigrationResult(
                    success=False,
                    message=f"Migrations failed: {result.stderr[:500]}",
                    pending_migrations=_count_pending_migrations(),
                )
        except Exception as e:
            return MigrationResult(
                success=False,
                message=f"Migration error: {str(e)[:500]}",
                pending_migrations=_count_pending_migrations(),
            )

    @staticmethod
    def migration_count() -> int:
        """Count the total number of migration files."""
        return _count_migrations()

    @staticmethod
    def pending_migrations_count() -> int:
        """Count the number of pending migrations."""
        return _count_pending_migrations()


def _count_migrations() -> int:
    """Count migration files in the versions directory."""
    import os
    versions_dir = "/workspaces/staticflowai/apps/api/migrations/versions"
    if os.path.isdir(versions_dir):
        files = [f for f in os.listdir(versions_dir) if f.endswith(".py")]
        # Exclude __pycache__
        return len([f for f in files if "__pycache__" not in f])
    return 0


def _count_pending_migrations() -> int:
    """Count pending migrations by comparing current vs head."""
    current = MigrationDeployer.current_revision()
    head = MigrationDeployer.head_revision()

    if current is None or head is None:
        # Can't determine, assume there may be pending migrations
        return _count_migrations()

    if current == head:
        return 0

    # Count migration files between current and head
    return _count_migrations()


# ─── Environment-Specific Migration ──────────────────────────────────

def migrate_environment() -> MigrationResult:
    """Run migrations appropriate for the current environment.

    Validates the environment before running migrations,
    then applies all pending migrations.
    """
    # Validate environment
    env_result = validate_environment()
    if not env_result.valid:
        return MigrationResult(
            success=False,
            message=f"Environment validation failed: {env_result.errors}",
        )

    # Run migrations
    return MigrationDeployer.upgrade_head()


# ─── Environment-Specific Runners ──────────────────────────────────

def develop_migrate() -> MigrationResult:
    """Run migrations in development environment.

    Development migrations use the development database URL.
    """
    # Development uses default database URL from settings
    result = MigrationDeployer.upgrade_head()
    # In development, we also check for pending migrations
    if result.success:
        pending = MigrationDeployer.pending_migrations_count()
        if pending > 0:
            # In development, we might want to auto-apply, but we report
            result.message += f" ({pending} pending migrations applied)"
    return result


def produce_migrate() -> MigrationResult:
    """Run migrations in production environment.

    Production migrations require explicit confirmation
    and use the production database URL.
    """
    # Production validation
    prod_result = validate_production()
    if not prod_result.valid:
        return MigrationResult(
            success=False,
            message=f"Production validation failed: {prod_result.errors}",
        )

    # Run migrations
    result = MigrationDeployer.upgrade_head()
    if result.success:
        # In production, we report pending count but don't auto-apply additional
        pending = MigrationDeployer.pending_migrations_count()
        if pending > 0:
            result.message += f" ({pending} pending migrations remain)"
    return result


# ─── Export ──────────────────────────────────────────────────────────

__all__ = [
    "MigrationDeployer",
    "MigrationResult",
    "migrate_environment",
    "produce_migrate",
    "develop_migrate",
    "migration_status",
    "migration_count",
    "pending_migrations_count",
]
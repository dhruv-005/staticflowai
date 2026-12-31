"""StaticFlowAI Database Health Management"""

from typing import Optional, Dict, Any
from sqlalchemy import text
from sqlalchemy.orm import Session

from infrastructure.database.engine import database_engine
from infrastructure.database.session import database_session_manager
from infrastructure.database.exceptions import DatabaseHealthError


class DatabaseHealthChecker:
    """Performs database health checks and connectivity verification."""

    def __init__(self, session_manager=None):
        self.session_manager = session_manager or database_session_manager

    def check_connection(self) -> Dict[str, Any]:
        """Check if database connection is available.

        Returns a dict with health status and diagnostic information
        without leaking credentials.
        """
        result: Dict[str, Any] = {
            "status": "unknown",
            "checks": {},
        }

        try:
            engine = database_engine.get_engine()
            result["checks"]["engine_created"] = True
            result["checks"]["pool_size"] = engine.pool.size()
            result["checks"]["pool_checked_out"] = engine.pool.checkedout()

            # Try a simple query
            with self.session_manager.session_no_commit() as session:
                session.execute(text("SELECT 1"))
                result["checks"]["query_executed"] = True

            result["status"] = "healthy"
        except Exception as exc:
            result["status"] = "unhealthy"
            result["checks"]["error"] = str(exc)
            result["checks"]["error_type"] = type(exc).__name__

        return result

    def check_readiness(self) -> Dict[str, Any]:
        """Check if database is ready to serve requests.

        Returns a dict with readiness status. Distinguishes
        application health from database availability.
        """
        health = self.check_connection()

        ready = health["status"] == "healthy"

        return {
            "ready": ready,
            "database": health["status"],
            "checks": health.get("checks", {}),
        }

    def is_healthy(self) -> bool:
        """Return True if database is healthy."""
        return self.check_connection()["status"] == "healthy"

    def is_ready(self) -> bool:
        """Return True if database is ready."""
        return self.check_readiness()["ready"]

    def get_diagnostics(self) -> Dict[str, Any]:
        """Get detailed diagnostic information about database state."""
        engine = database_engine.get_engine()
        pool = engine.pool

        return {
            "engine_created": True,
            "engine_disposed": database_engine.is_disposed,
            "pool_size": pool.size(),
            "pool_checked_out": pool.checkedout(),
            "pool_overflow": getattr(pool, "overflow", lambda: 0)(),
            "url_scheme": database_engine.settings.url.split("://")[0]
            if hasattr(database_engine, "settings") and database_engine.settings
            else "unknown",
        }


# Default health checker instance
database_health = DatabaseHealthChecker()


def check_database_health() -> Dict[str, Any]:
    """Check database health and return diagnostic information."""
    return database_health.check_connection()


def check_database_readiness() -> Dict[str, Any]:
    """Check database readiness for serving requests."""
    return database_health.check_readiness()


def is_database_healthy() -> bool:
    """Return True if database is healthy."""
    return database_health.is_healthy()


def is_database_ready() -> bool:
    """Return True if database is ready."""
    return database_health.is_ready()
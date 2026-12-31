"""StaticFlowAI Database Monitoring"""
import threading

import time
from typing import Dict, Any, Optional, List
from infrastructure.monitoring.config import monitoring_settings
from infrastructure.monitoring.logging import get_structured_logger, info
from infrastructure.database.engine import database_engine
from infrastructure.database.exceptions import DatabaseConnectionError


class DatabaseMonitor:
    """Monitors database health and performance metrics."""

    def __init__(self):
        self._pool_stats: Dict[str, Any] = {}
        self._slow_query_count: int = 0
        self._connection_error_count: int = 0
        self._last_check: Optional[float] = None
        self._logger = get_structured_logger()
        self._lock = threading.Lock()

    def check_health(self) -> Dict[str, Any]:
        """Check database health and return metrics."""
        with self._lock:
            self._last_check = time.time()

            engine = database_engine.get_engine()
            result: Dict[str, Any] = {
                "status": "unknown",
                "engine": database_engine.settings.url.split("://")[0]
                if hasattr(database_engine, "settings")
                else "unknown",
                "checked_at": self._last_check,
            }

            try:
                # Check pool statistics
                pool = engine.pool
                result["pool_size"] = pool.size()
                result["pool_checked_out"] = pool.checkedout()

                # Determine status
                if result["pool_size"] > 0 and result["pool_checked_out"] >= 0:
                    result["status"] = "healthy"
                else:
                    result["status"] = "unhealthy"

            except Exception as e:
                result["status"] = "unhealthy"
                result["error"] = str(e)
                self._error_count_increment()

            return result

    def record_slow_query(self, duration: float, query: str = "") -> None:
        """Record a slow query execution."""
        with self._lock:
            self._slow_query_count += 1
            info(
                "Slow query detected",
                component="monitoring.database",
                duration_seconds=round(duration, 4),
                query=query[:100] if query else "",
            )

    def record_connection_error(self) -> None:
        """Record a database connection error."""
        with self._lock:
            self._connection_error_count += 1
            info(
                "Database connection error",
                component="monitoring.database",
            )

    def get_metrics(self) -> Dict[str, Any]:
        """Get comprehensive database monitoring metrics."""
        with self._lock:
            return {
                "status": "unknown",  # Will be set by check_health
                "pool_size": self._pool_stats.get("size", 0),
                "pool_checked_out": self._pool_stats.get("checked_out", 0),
                "slow_query_count": self._slow_query_count,
                "connection_error_count": self._connection_error_count,
                "last_check": self._last_check,
            }

    def _error_count_increment(self) -> None:
        """Increment the connection error counter."""
        self._connection_error_count += 1


# Default database monitor instance
default_db_monitor = DatabaseMonitor()


def get_database_monitor() -> DatabaseMonitor:
    """Get the default database monitor instance."""
    return default_db_monitor


def check_database_health() -> Dict[str, Any]:
    """Check database health."""
    return default_db_monitor.check_health()


def record_slow_query(duration: float, query: str = "") -> None:
    """Record a slow query execution."""
    default_db_monitor.record_slow_query(duration, query)


def record_connection_error() -> None:
    """Record a database connection error."""
    default_db_monitor.record_connection_error()


def get_database_metrics() -> Dict[str, Any]:
    """Get database monitoring metrics."""
    return default_db_monitor.get_metrics()
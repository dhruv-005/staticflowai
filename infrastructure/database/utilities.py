"""StaticFlowAI Database Utilities"""

from typing import Any, Dict, List, Optional
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.engine import Engine

from infrastructure.database.engine import database_engine
from infrastructure.database.exceptions import DatabaseError


def mask_database_url(url: str) -> str:
    """Mask credentials in a database URL for safe logging.

    Replaces username/password with *** while preserving
    the scheme, host, port, and database name.
    """
    if not url or "://" not in url:
        return "***"

    # Split scheme from rest
    scheme, rest = url.split("://", 1)

    # Split userinfo from host
    if "@" in rest:
        userinfo, hostpart = rest.split("@", 1)
    else:
        userinfo = None
        hostpart = rest

    # Mask userinfo if present
    if userinfo:
        masked_userinfo = "***:***"
    else:
        masked_userinfo = None

    # Reconstruct
    if masked_userinfo:
        return f"{scheme}://{masked_userinfo}@{hostpart}"
    return f"{scheme}://{hostpart}"


def get_table_names(engine: Optional[Engine] = None) -> List[str]:
    """Get all table names from the database."""
    eng = engine or database_engine.get_engine()
    inspector = sa_inspect(eng)
    return inspector.get_table_names()


def get_table_columns(
    table_name: str, engine: Optional[Engine] = None
) -> List[Dict[str, Any]]:
    """Get column information for a table."""
    eng = engine or database_engine.get_engine()
    inspector = sa_inspect(eng)
    return inspector.get_columns(table_name)


def get_database_info(engine: Optional[Engine] = None) -> Dict[str, Any]:
    """Get database metadata information."""
    eng = engine or database_engine.get_engine()
    inspector = sa_inspect(eng)

    return {
        "dialect": eng.dialect.name,
        "driver": eng.dialect.driver,
        "table_names": inspector.get_table_names(),
        "schema_names": inspector.get_schema_names(),
        "pool_size": eng.pool.size(),
        "pool_checked_out": eng.pool.checkedout(),
    }


def safe_error_message(exc: Exception) -> str:
    """Create a safe error message that doesn't leak credentials."""
    msg = str(exc)
    # Mask any database URLs in the error message
    import re

    # Mask postgresql URLs
    msg = re.sub(
        r"postgresql://[^:/\s]+:[^@/\s]+@",
        "postgresql://***:***@",
        msg,
    )
    # Mask sqlite paths (just show filename)
    msg = re.sub(
        r"sqlite:///[^\s?]+",
        "sqlite:///***/",
        msg,
    )
    return msg


class DatabaseConnectionTester:
    """Utility for testing database connections safely."""

    def __init__(self, engine: Optional[Engine] = None):
        self.engine = engine or database_engine.get_engine()

    def test_connection(self) -> Dict[str, Any]:
        """Test database connection and return safe diagnostic info."""
        from sqlalchemy import text

        result: Dict[str, Any] = {
            "connected": False,
            "dialect": self.engine.dialect.name,
            "error": None,
        }

        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            result["connected"] = True
        except Exception as exc:
            result["error"] = safe_error_message(exc)

        return result
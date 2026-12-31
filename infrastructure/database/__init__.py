"""StaticFlowAI Database Infrastructure"""

from infrastructure.database.config import (
    DatabaseSettings,
    database_settings,
    get_database_url,
    get_database_settings,
)
from infrastructure.database.engine import (
    DatabaseEngine,
    database_engine,
    get_engine,
)
from infrastructure.database.session import (
    DatabaseSessionManager,
    database_session_manager,
    get_session,
    get_db_session,
    get_db,
)
from infrastructure.database.lifecycle import (
    DatabaseLifecycle,
    database_lifecycle,
    startup_database,
    shutdown_database,
)
from infrastructure.database.health import (
    DatabaseHealthChecker,
    database_health,
    check_database_health,
    check_database_readiness,
    is_database_healthy,
    is_database_ready,
)
from infrastructure.database.transactions import (
    DatabaseTransaction,
    database_transaction,
    transaction,
    atomic,
    execute_in_transaction,
)
from infrastructure.database.utilities import (
    mask_database_url,
    get_table_names,
    get_table_columns,
    get_database_info,
    safe_error_message,
    DatabaseConnectionTester,
)
from infrastructure.database.exceptions import (
    DatabaseError,
    DatabaseConnectionError,
    DatabaseTransactionError,
    DatabaseSessionError,
    DatabaseHealthError,
    DatabaseMigrationError,
    DatabaseConfigurationError,
)

__all__ = [
    # Config
    "DatabaseSettings",
    "database_settings",
    "get_database_url",
    "get_database_settings",
    # Engine
    "DatabaseEngine",
    "database_engine",
    "get_engine",
    # Session
    "DatabaseSessionManager",
    "database_session_manager",
    "get_session",
    "get_db_session",
    "get_db",
    # Lifecycle
    "DatabaseLifecycle",
    "database_lifecycle",
    "startup_database",
    "shutdown_database",
    # Health
    "DatabaseHealthChecker",
    "database_health",
    "check_database_health",
    "check_database_readiness",
    "is_database_healthy",
    "is_database_ready",
    # Transactions
    "DatabaseTransaction",
    "database_transaction",
    "transaction",
    "atomic",
    "execute_in_transaction",
    # Utilities
    "mask_database_url",
    "get_table_names",
    "get_table_columns",
    "get_database_info",
    "safe_error_message",
    "DatabaseConnectionTester",
    # Exceptions
    "DatabaseError",
    "DatabaseConnectionError",
    "DatabaseTransactionError",
    "DatabaseSessionError",
    "DatabaseHealthError",
    "DatabaseMigrationError",
    "DatabaseConfigurationError",
]
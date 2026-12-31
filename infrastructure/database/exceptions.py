"""StaticFlowAI Database Exceptions"""

from typing import Optional, Dict, Any


class DatabaseError(Exception):
    """Base exception for database errors."""

    def __init__(
        self,
        message: str,
        code: str = "DATABASE_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)


class DatabaseConnectionError(DatabaseError):
    """Raised when database connection fails."""

    def __init__(
        self,
        message: str = "Failed to connect to database",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DATABASE_CONNECTION_ERROR",
            details=details,
        )


class DatabaseTransactionError(DatabaseError):
    """Raised when a database transaction fails."""

    def __init__(
        self,
        message: str = "Database transaction failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DATABASE_TRANSACTION_ERROR",
            details=details,
        )


class DatabaseSessionError(DatabaseError):
    """Raised when database session management fails."""

    def __init__(
        self,
        message: str = "Database session error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DATABASE_SESSION_ERROR",
            details=details,
        )


class DatabaseHealthError(DatabaseError):
    """Raised when database health check fails."""

    def __init__(
        self,
        message: str = "Database health check failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DATABASE_HEALTH_ERROR",
            details=details,
        )


class DatabaseMigrationError(DatabaseError):
    """Raised when database migration fails."""

    def __init__(
        self,
        message: str = "Database migration failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DATABASE_MIGRATION_ERROR",
            details=details,
        )


class DatabaseConfigurationError(DatabaseError):
    """Raised when database configuration is invalid."""

    def __init__(
        self,
        message: str = "Database configuration error",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="DATABASE_CONFIGURATION_ERROR",
            details=details,
        )
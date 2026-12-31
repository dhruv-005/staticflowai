"""StaticFlowAI Database Engine Management"""

from typing import Optional
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.pool import QueuePool, StaticPool

from infrastructure.database.config import DatabaseSettings, database_settings
from infrastructure.database.exceptions import (
    DatabaseConnectionError,
    DatabaseConfigurationError,
)


class DatabaseEngine:
    """Manages SQLAlchemy engine creation and lifecycle."""

    def __init__(self, settings: Optional[DatabaseSettings] = None):
        self.settings = settings or database_settings
        self._engine: Optional[Engine] = None
        self._disposed = False

    def create_engine(self) -> Engine:
        """Create and configure a SQLAlchemy engine."""
        if self._engine is not None and not self._disposed:
            return self._engine

        # Build connection arguments based on database type
        connect_args: dict = {}
        pool_class = QueuePool

        if self.settings.is_sqlite:
            # SQLite uses StaticPool and has different connection args
            connect_args = {"check_same_thread": False}
            pool_class = StaticPool
        else:
            # PostgreSQL connection args
            connect_args = {
                "connect_timeout": self.settings.connect_timeout,
            }

        # Build engine kwargs
        engine_kwargs: dict = {
            "poolclass": pool_class,
            "pool_size": self.settings.pool_size,
            "max_overflow": self.settings.max_overflow,
            "pool_timeout": self.settings.pool_timeout,
            "pool_recycle": self.settings.pool_recycle,
            "pool_pre_ping": self.settings.pool_pre_ping,
            "echo": self.settings.echo,
            "echo_pool": self.settings.echo_pool,
            "future": True,
            "connect_args": connect_args,
        }

        # StaticPool doesn't support pool_size/max_overflow
        if self.settings.is_sqlite:
            engine_kwargs.pop("pool_size", None)
            engine_kwargs.pop("max_overflow", None)
            engine_kwargs.pop("pool_timeout", None)
            engine_kwargs.pop("pool_recycle", None)

        try:
            self._engine = create_engine(
                self.settings.url,
                **engine_kwargs,
            )
        except Exception as exc:
            raise DatabaseConnectionError(
                message=f"Failed to create database engine: {str(exc)}",
                details={"url": self.settings._mask_url() if hasattr(self.settings, '_mask_url') else "***REDACTED***"},
            ) from exc

        self._disposed = False
        self._register_event_listeners()

        return self._engine

    def get_engine(self) -> Engine:
        """Get the engine, creating it if necessary."""
        if self._engine is None or self._disposed:
            return self.create_engine()
        return self._engine

    def dispose(self) -> None:
        """Dispose of the engine and all connections."""
        if self._engine is not None and not self._disposed:
            try:
                self._engine.dispose()
            except Exception:
                pass
            self._disposed = True

    def _register_event_listeners(self) -> None:
        """Register SQLAlchemy event listeners for lifecycle management."""
        engine = self.get_engine()

        @event.listens_for(engine, "connect")
        def _on_connect(dbapi_connection, connection_record):
            """Set connection-level configurations on connect."""
            if self.settings.is_sqlite:
                try:
                    dbapi_connection.execute("PRAGMA journal_mode=WAL")
                except Exception:
                    pass

        @event.listens_for(engine, "checkout")
        def _on_checkout(dbapi_connection, connection_record, connection_proxy):
            """Called when a connection is checked out from the pool."""
            pass

        @event.listens_for(engine, "checkin")
        def _on_checkin(dbapi_connection, connection_record):
            """Called when a connection is returned to the pool."""
            pass

    @property
    def engine(self) -> Engine:
        """Get the current engine instance."""
        return self.get_engine()

    @property
    def is_disposed(self) -> bool:
        """Check if the engine has been disposed."""
        return self._disposed


# Default engine instance
database_engine = DatabaseEngine()


def get_engine() -> Engine:
    """Get the default database engine."""
    return database_engine.get_engine()
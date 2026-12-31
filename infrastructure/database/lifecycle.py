"""StaticFlowAI Database Lifecycle Management"""

from typing import Optional, Callable, List
from sqlalchemy import Engine

from infrastructure.database.engine import DatabaseEngine, database_engine
from infrastructure.database.session import DatabaseSessionManager, database_session_manager
from infrastructure.database.exceptions import DatabaseError


class DatabaseLifecycle:
    """Manages database engine and session lifecycle for application startup/shutdown."""

    def __init__(
        self,
        engine: Optional[DatabaseEngine] = None,
        session_manager: Optional[DatabaseSessionManager] = None,
    ):
        self.engine = engine or database_engine
        self.session_manager = session_manager or database_session_manager
        self._started = False
        self._startup_hooks: List[Callable] = []
        self._shutdown_hooks: List[Callable] = []

    def register_startup_hook(self, hook: Callable) -> None:
        """Register a hook to run on database startup."""
        self._startup_hooks.append(hook)

    def register_shutdown_hook(self, hook: Callable) -> None:
        """Register a hook to run on database shutdown."""
        self._shutdown_hooks.append(hook)

    def startup(self) -> None:
        """Initialize database engine and session factory."""
        if self._started:
            return

        # Initialize engine
        self.engine.get_engine()

        # Initialize session factory
        self.session_manager._get_session_factory()

        # Run startup hooks
        for hook in self._startup_hooks:
            try:
                hook()
            except Exception:
                # Hook failures should not prevent startup
                pass

        self._started = True

    def shutdown(self) -> None:
        """Dispose of database engine and close all connections."""
        # Run shutdown hooks
        for hook in self._shutdown_hooks:
            try:
                hook()
            except Exception:
                pass

        # Dispose engine
        self.engine.dispose()

        self._started = False

    @property
    def is_started(self) -> bool:
        """Check if the database lifecycle has been started."""
        return self._started


# Default lifecycle instance
database_lifecycle = DatabaseLifecycle()


def startup_database() -> None:
    """Initialize database infrastructure on application startup."""
    database_lifecycle.startup()


def shutdown_database() -> None:
    """Clean up database infrastructure on application shutdown."""
    database_lifecycle.shutdown()
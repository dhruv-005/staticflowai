"""StaticFlowAI Database Session Management"""

from typing import Optional, Generator, Callable
from contextlib import contextmanager
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy import Engine

from infrastructure.database.engine import DatabaseEngine, database_engine
from infrastructure.database.exceptions import DatabaseSessionError


class DatabaseSessionManager:
    """Manages database session creation and lifecycle."""

    def __init__(self, engine: Optional[DatabaseEngine] = None):
        self.engine = engine or database_engine
        self._session_factory: Optional[sessionmaker] = None

    def _get_session_factory(self) -> sessionmaker:
        """Get or create the session factory."""
        if self._session_factory is None:
            self._session_factory = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine.get_engine(),
                future=True,
            )
        return self._session_factory

    def create_session(self) -> Session:
        """Create a new database session."""
        try:
            return self._get_session_factory()()
        except Exception as exc:
            raise DatabaseSessionError(
                message=f"Failed to create database session: {str(exc)}",
            ) from exc

    @contextmanager
    def session(self) -> Generator[Session, None, None]:
        """Context manager for database sessions with automatic rollback on error."""
        session = self.create_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @contextmanager
    def session_no_commit(self) -> Generator[Session, None, None]:
        """Context manager for database sessions without automatic commit."""
        session = self.create_session()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def get_session(self) -> Session:
        """Get a new database session (manual lifecycle management)."""
        return self.create_session()


# Default session manager instance
database_session_manager = DatabaseSessionManager()


def get_session() -> Session:
    """Get a new database session."""
    return database_session_manager.create_session()


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """Context manager for database sessions (FastAPI dependency compatible)."""
    with database_session_manager.session() as session:
        yield session


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency for database session."""
    session = database_session_manager.create_session()
    try:
        yield session
    finally:
        session.close()
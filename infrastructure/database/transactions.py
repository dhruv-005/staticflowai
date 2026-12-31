"""StaticFlowAI Database Transaction Management"""

from typing import Callable, TypeVar, Optional, Any
from contextlib import contextmanager
from sqlalchemy.orm import Session

from infrastructure.database.session import (
    database_session_manager,
    DatabaseSessionManager,
)
from infrastructure.database.exceptions import DatabaseTransactionError

T = TypeVar("T")


class DatabaseTransaction:
    """Manages database transactions with proper rollback on failure."""

    def __init__(self, session_manager: Optional[DatabaseSessionManager] = None):
        self.session_manager = session_manager or database_session_manager

    @contextmanager
    def transaction(self, session: Session):
        """Context manager for transaction boundaries on an existing session.

        Commits on success, rolls back on exception.
        """
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise

    @contextmanager
    def atomic(self) -> Any:
        """Context manager for an atomic database transaction.

        Creates a new session, commits on success, rolls back on failure.
        """
        session = self.session_manager.create_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def execute_in_transaction(
        self,
        func: Callable[[Session], T],
        session: Optional[Session] = None,
    ) -> T:
        """Execute a function within a database transaction.

        Args:
            func: Function that takes a Session and returns a value.
            session: Optional existing session to use.

        Returns:
            The return value of func.

        Raises:
            DatabaseTransactionError: If the transaction fails.
        """
        if session is not None:
            # Use existing session
            try:
                result = func(session)
                session.commit()
                return result
            except Exception:
                session.rollback()
                raise DatabaseTransactionError(
                    message=f"Transaction failed: {func.__name__}",
                )
        else:
            # Create new session
            with self.atomic() as sess:
                return func(sess)


# Default transaction instance
database_transaction = DatabaseTransaction()


def transaction(session: Session):
    """Context manager for transaction boundaries on an existing session."""
    return database_transaction.transaction(session)


def atomic():
    """Context manager for an atomic database transaction."""
    return database_transaction.atomic()


def execute_in_transaction(
    func: Callable[[Session], T],
    session: Optional[Session] = None,
) -> T:
    """Execute a function within a database transaction."""
    return database_transaction.execute_in_transaction(func, session)
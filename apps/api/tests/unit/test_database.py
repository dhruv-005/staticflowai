"""StaticFlowAI Backend Tests - Database Session"""

import pytest
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

sys.path.insert(0, '/workspaces/staticflowai/apps/api')


def test_sqlalchemy_engine_creation():
    """Test that SQLAlchemy engine can be created from configuration."""
    from apps.api.app.core.configuration import settings
    from apps.api.app.database import engine, SessionLocal, get_db

    assert engine is not None
    assert engine.url is not None
    assert engine.pool.size() > 0


def test_db_session_creation():
    """Test that database sessions can be created and closed."""
    from apps.api.app.database import SessionLocal, get_db

    db = SessionLocal()
    try:
        assert db is not None
        # Test that we can execute a simple query
        from sqlalchemy import text as sa_text
        result = db.execute(sa_text("SELECT 1"))
        assert result.scalar() == 1
    finally:
        db.close()


def test_db_session_yield_dependency():
    """Test the get_db dependency yields valid sessions."""
    from apps.api.app.database import get_db

    db_generator = get_db()
    db = next(db_generator)
    assert db is not None
    try:
        # Verify we can use the session
        from sqlalchemy import text as sa_text
        result = db.execute(sa_text("SELECT 1"))
        assert result.scalar() == 1
    finally:
        # The generator should have been closed
        pass
"""StaticFlowAI Data Repository Layer"""

from typing import Optional, List, TypeVar, Generic, Type, Any
from sqlalchemy.orm import Session
from sqlalchemy import func

T = TypeVar("T")

# ─── Base Repository ─────────────────────────────────────────────────────

class BaseRepository(Generic[T]):
    """Base repository for database operations."""

    def __init__(self, model: Type[T], db_session: Session):
        self.model = model
        self.db = db_session

    def get_by_id(self, id: Any) -> Optional[T]:
        """Get a record by ID."""
        return self.db.query(self.model).filter(self.model.id == id).first()

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[dict] = None,
    ) -> List[T]:
        """Get all records with optional filters."""
        query = self.db.query(self.model)
        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.filter(getattr(self.model, key) == value)
        return query.offset(skip).limit(limit).all()

    def create(self, **kwargs) -> T:
        """Create a new record."""
        instance = self.model(**kwargs)
        self.db.add(instance)
        self.db.commit()
        self.db.refresh(instance)
        return instance

    def update(self, id: Any, **kwargs) -> Optional[T]:
        """Update a record by ID."""
        instance = self.get_by_id(id)
        if not instance:
            return None
        for key, value in kwargs.items():
            if hasattr(instance, key):
                setattr(instance, key, value)
        self.db.commit()
        self.db.refresh(instance)
        return instance

    def delete(self, id: Any) -> bool:
        """Delete a record by ID."""
        instance = self.get_by_id(id)
        if not instance:
            return False
        self.db.delete(instance)
        self.db.commit()
        return True

    def count(self, filters: Optional[dict] = None) -> int:
        """Count records with optional filters."""
        query = self.db.query(self.model)
        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.filter(getattr(self.model, key) == value)
        return query.count()


# ─── Export ──────────────────────────────────────────────────────────────

__all__ = [
    "BaseRepository",
]
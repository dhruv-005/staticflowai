"""StaticFlowAI API Key Repository"""

from typing import Optional
from sqlalchemy.orm import Session

from apps.api.app.repositories import BaseRepository
from apps.api.app.models import APIKey


class APIKeyRepository(BaseRepository[APIKey]):
    """Repository for APIKey model operations."""

    def __init__(self, db_session: Session):
        super().__init__(APIKey, db_session)

    def get_by_prefix(self, key_prefix: str) -> Optional[APIKey]:
        """Get an API key by prefix."""
        return (
            self.db.query(APIKey)
            .filter(APIKey.key_prefix == key_prefix)
            .first()
        )

    def get_active_keys(
        self, skip: int = 0, limit: int = 100
    ) -> list:
        """Get active API keys."""
        return (
            self.db.query(APIKey)
            .filter(APIKey.is_active == True)
            .filter(APIKey.is_revoked == False)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def revoke(self, key_id: str) -> bool:
        """Revoke an API key."""
        key = self.get_by_id(key_id)
        if not key:
            return False
        key.is_revoked = True
        key.is_active = False
        self.db.commit()
        return True
"""StaticFlowAI User Repository"""

from typing import Optional
from sqlalchemy.orm import Session

from apps.api.app.repositories import BaseRepository
from apps.api.app.models import User


class UserRepository(BaseRepository[User]):
    """Repository for User model operations."""

    def __init__(self, db_session: Session):
        super().__init__(User, db_session)

    def get_by_email(self, email: str) -> Optional[User]:
        """Get a user by email address."""
        return self.db.query(User).filter(User.email == email).first()

    def get_by_id(self, id: str) -> Optional[User]:
        """Get a user by UUID."""
        return super().get_by_id(id)

    def get_active_users(self, skip: int = 0, limit: int = 100) -> list:
        """Get active users."""
        return (
            self.db.query(User)
            .filter(User.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def deactivate(self, user_id: str) -> bool:
        """Deactivate a user account."""
        user = self.get_by_id(user_id)
        if not user:
            return False
        user.is_active = False
        self.db.commit()
        return True
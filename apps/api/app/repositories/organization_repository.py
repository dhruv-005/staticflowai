"""StaticFlowAI Organization Repository"""

from typing import Optional
from sqlalchemy.orm import Session

from apps.api.app.repositories import BaseRepository
from apps.api.app.models import Organization


class OrganizationRepository(BaseRepository[Organization]):
    """Repository for Organization model operations."""

    def __init__(self, db_session: Session):
        super().__init__(Organization, db_session)

    def get_by_name(self, name: str) -> Optional[Organization]:
        """Get an organization by name."""
        return (
            self.db.query(Organization)
            .filter(Organization.name == name)
            .first()
        )

    def get_active_organizations(
        self, skip: int = 0, limit: int = 100
    ) -> list:
        """Get active organizations."""
        return (
            self.db.query(Organization)
            .filter(Organization.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )
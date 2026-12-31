"""StaticFlowAI Project Repository"""

from typing import Optional
from sqlalchemy.orm import Session

from apps.api.app.repositories import BaseRepository
from apps.api.app.models import Project


class ProjectRepository(BaseRepository[Project]):
    """Repository for Project model operations."""

    def __init__(self, db_session: Session):
        super().__init__(Project, db_session)

    def get_by_organization(
        self, organization_id: str, skip: int = 0, limit: int = 100
    ) -> list:
        """Get projects by organization."""
        return (
            self.db.query(Project)
            .filter(Project.organization_id == organization_id)
            .filter(Project.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_active_projects(
        self, skip: int = 0, limit: int = 100
    ) -> list:
        """Get active projects."""
        return (
            self.db.query(Project)
            .filter(Project.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )
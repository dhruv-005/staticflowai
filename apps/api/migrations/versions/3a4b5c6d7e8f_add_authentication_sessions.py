"""add authentication sessions table

Revision ID: 3a4b5c6d7e8f
Revises: 2b335370ea0e
Create Date: 2026-12-30T13:00:00Z

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3a4b5c6d7e8f'
down_revision: Union[str, Sequence[str], None] = '2b335370ea0e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "authentication_sessions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("token_family", sa.String(length=64), nullable=False),
        sa.Column("refresh_token_hash", sa.String(length=128), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_auth_sessions_user_id", "authentication_sessions", ["user_id"]
    )
    op.create_index("ix_auth_sessions_token_family", "authentication_sessions", ["token_family"])
    op.create_index("ix_auth_sessions_expires_at", "authentication_sessions", ["expires_at"])
    op.create_index("ix_auth_sessions_revoked_at", "authentication_sessions", ["revoked_at"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_auth_sessions_revoked_at", table_name="authentication_sessions")
    op.drop_index("ix_auth_sessions_expires_at", table_name="authentication_sessions")
    op.drop_index("ix_auth_sessions_token_family", table_name="authentication_sessions")
    op.drop_index("ix_auth_sessions_user_id", table_name="authentication_sessions")
    op.drop_table("authentication_sessions")
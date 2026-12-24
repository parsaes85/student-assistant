"""create groups and note memberships

Revision ID: 7d2b4c8a1e90
Revises: 5c0c646cfb90
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "7d2b4c8a1e90"
down_revision: Union[str, Sequence[str], None] = "5c0c646cfb90"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create group storage and group-to-note memberships."""
    op.create_table(
        "groups",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("name_key", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name_key", name="uq_groups_name_key"),
    )
    op.create_table(
        "group_notes",
        sa.Column("group_id", sa.String(length=36), nullable=False),
        sa.Column("note_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["group_id"], ["groups.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["note_id"], ["notes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("group_id", "note_id"),
    )


def downgrade() -> None:
    """Drop group storage and memberships."""
    op.drop_table("group_notes")
    op.drop_table("groups")

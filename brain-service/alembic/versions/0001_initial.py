"""initial brain

Revision ID: 0001_initial
Revises:
Create Date: 2026-06-19
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

kind = sa.Enum("event", "lesson", "goal", "behavior", name="memory_kind")
_ts = dict(server_default=sa.func.now())


def upgrade() -> None:
    op.create_table(
        "brain_memories",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("kind", kind, nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("tag", sa.String(60), nullable=True),
        sa.Column("user_visible", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), **_ts),
        sa.Column("updated_at", sa.DateTime(timezone=True), **_ts),
    )
    op.create_index("ix_brain_memories_user_id", "brain_memories", ["user_id"])


def downgrade() -> None:
    op.drop_table("brain_memories")
    kind.drop(op.get_bind(), checkfirst=True)

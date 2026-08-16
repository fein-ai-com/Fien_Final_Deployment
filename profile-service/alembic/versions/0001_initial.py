"""initial profile

Revision ID: 0001_initial
Revises:
Create Date: 2026-06-23
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

risk = sa.Enum("conservative", "moderate", "aggressive", name="risk_profile")
_ts = dict(server_default=sa.func.now())


def upgrade() -> None:
    op.create_table(
        "profiles",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("display_name", sa.String(120), nullable=True),
        sa.Column("risk_profile", risk, nullable=False, server_default="moderate"),
        sa.Column("base_currency", sa.String(3), nullable=False, server_default="INR"),
        sa.Column("goals", sa.JSON(), nullable=False),
        sa.Column("communication_prefs", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), **_ts),
        sa.Column("updated_at", sa.DateTime(timezone=True), **_ts),
        sa.UniqueConstraint("user_id", name="uq_profile_user"),
    )
    op.create_index("ix_profiles_user_id", "profiles", ["user_id"])


def downgrade() -> None:
    op.drop_table("profiles")
    risk.drop(op.get_bind(), checkfirst=True)

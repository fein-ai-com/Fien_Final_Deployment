"""initial onboarding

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

step = sa.Enum("profile", "consent_check", "kyc", "broker_link", "funds", "completed",
               name="onboarding_step")
kyc = sa.Enum("not_started", "pending", "verified", "rejected", "needs_support", name="kyc_status")


def upgrade() -> None:
    op.create_table(
        "onboarding",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("current_step", step, nullable=False, server_default="profile"),
        sa.Column("kyc_status", kyc, nullable=False, server_default="not_started"),
        sa.Column("kyc_reference", sa.String(100), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", name="uq_onboarding_user"),
    )
    op.create_index("ix_onboarding_user_id", "onboarding", ["user_id"])


def downgrade() -> None:
    op.drop_table("onboarding")
    kyc.drop(op.get_bind(), checkfirst=True)
    step.drop(op.get_bind(), checkfirst=True)

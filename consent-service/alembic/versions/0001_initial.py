"""initial consent policies and records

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

purpose = sa.Enum(
    "terms_of_service", "privacy_policy", "marketing", "ai_processing", "data_sharing",
    name="consent_purpose",
)
action = sa.Enum("granted", "withdrawn", name="consent_action")


def upgrade() -> None:
    op.create_table(
        "consent_policies",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("purpose", purpose, nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("required", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("purpose", "version", name="uq_policy_purpose_version"),
    )
    op.create_index("ix_consent_policies_purpose", "consent_policies", ["purpose"])

    op.create_table(
        "consent_records",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("purpose", purpose, nullable=False),
        sa.Column("policy_version", sa.Integer(), nullable=False),
        sa.Column("action", action, nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source", sa.String(100), nullable=True),
        sa.Column("ip_address", sa.String(45), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_consent_records_user_id", "consent_records", ["user_id"])
    op.create_index("ix_consent_records_purpose", "consent_records", ["purpose"])
    op.create_index("ix_consent_records_occurred_at", "consent_records", ["occurred_at"])


def downgrade() -> None:
    op.drop_table("consent_records")
    op.drop_table("consent_policies")
    action.drop(op.get_bind(), checkfirst=True)
    purpose.drop(op.get_bind(), checkfirst=True)

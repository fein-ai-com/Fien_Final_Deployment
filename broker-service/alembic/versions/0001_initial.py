"""initial broker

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

status_enum = sa.Enum(
    "not_linked", "linking", "active", "expired", "revoked", "error",
    name="broker_connection_status",
)
_ts = dict(server_default=sa.func.now())


def upgrade() -> None:
    op.create_table(
        "broker_connections",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("broker", sa.String(40), nullable=False, server_default="angelone"),
        sa.Column("status", status_enum, nullable=False, server_default="not_linked"),
        sa.Column("external_account_id", sa.String(120), nullable=True),
        sa.Column("token_reference", sa.String(160), nullable=True),
        sa.Column("token_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.String(200), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), **_ts),
        sa.Column("updated_at", sa.DateTime(timezone=True), **_ts),
        sa.UniqueConstraint("user_id", name="uq_broker_connection_user"),
    )
    op.create_index("ix_broker_connections_user_id", "broker_connections", ["user_id"])


def downgrade() -> None:
    op.drop_table("broker_connections")
    status_enum.drop(op.get_bind(), checkfirst=True)

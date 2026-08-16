"""initial trading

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

side = sa.Enum("buy", "sell", name="order_side")
status_enum = sa.Enum(
    "draft", "validated", "submitted", "open", "partially_filled", "filled",
    "cancelled", "rejected", "failed", name="order_status",
)
_ts = dict(server_default=sa.func.now())


def upgrade() -> None:
    op.create_table(
        "orders",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("idempotency_key", sa.String(80), nullable=False),
        sa.Column("symbol", sa.String(32), nullable=False),
        sa.Column("side", side, nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("limit_price", sa.Numeric(18, 4), nullable=False),
        sa.Column("status", status_enum, nullable=False, server_default="submitted"),
        sa.Column("broker_reference", sa.String(120), nullable=True),
        sa.Column("reject_reason", sa.String(200), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), **_ts),
        sa.Column("updated_at", sa.DateTime(timezone=True), **_ts),
        sa.UniqueConstraint("user_id", "idempotency_key", name="uq_order_idempotency"),
    )
    op.create_index("ix_orders_user_id", "orders", ["user_id"])


def downgrade() -> None:
    op.drop_table("orders")
    status_enum.drop(op.get_bind(), checkfirst=True)
    side.drop(op.get_bind(), checkfirst=True)

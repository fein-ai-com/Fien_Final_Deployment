"""live orders: record of each order request sent to the broker

Revision ID: 0003_live_orders
Revises: 0002_zerodha
Create Date: 2026-12-25
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003_live_orders"
down_revision: str | None = "0002_zerodha"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

STATUSES = ("pending", "placed", "rejected", "unknown")


def upgrade() -> None:
    op.create_table(
        "broker_order_requests",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("idempotency_key", sa.String(80), nullable=False),
        sa.Column("broker", sa.String(40), nullable=False, server_default="zerodha"),
        sa.Column("account_id", sa.String(120), nullable=True),
        sa.Column("exchange", sa.String(10), nullable=False),
        sa.Column("symbol", sa.String(40), nullable=False),
        sa.Column("side", sa.String(4), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("order_type", sa.String(10), nullable=False),
        sa.Column("price", sa.Float(), nullable=True),
        sa.Column("product", sa.String(10), nullable=False, server_default="CNC"),
        sa.Column("status", sa.Enum(*STATUSES, name="broker_order_request_status"), nullable=False),
        sa.Column("broker_order_id", sa.String(40), nullable=True),
        sa.Column("message", sa.String(300), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("user_id", "idempotency_key", name="uq_broker_order_idem"),
    )
    op.create_index("ix_broker_order_requests_user_id", "broker_order_requests", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_broker_order_requests_user_id", table_name="broker_order_requests")
    op.drop_table("broker_order_requests")
    sa.Enum(name="broker_order_request_status").drop(op.get_bind(), checkfirst=True)

"""initial demo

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

side = sa.Enum("buy", "sell", name="demo_side")
_ts = dict(server_default=sa.func.now())


def upgrade() -> None:
    op.create_table(
        "demo_accounts",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("cash_balance", sa.Numeric(18, 2), nullable=False, server_default="100000"),
        sa.Column("starting_cash", sa.Numeric(18, 2), nullable=False, server_default="100000"),
        sa.Column("created_at", sa.DateTime(timezone=True), **_ts),
        sa.Column("updated_at", sa.DateTime(timezone=True), **_ts),
        sa.UniqueConstraint("user_id", name="uq_demo_account_user"),
    )
    op.create_index("ix_demo_accounts_user_id", "demo_accounts", ["user_id"])

    op.create_table(
        "demo_holdings",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("symbol", sa.String(32), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("avg_price", sa.Numeric(18, 4), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), **_ts),
        sa.Column("updated_at", sa.DateTime(timezone=True), **_ts),
        sa.UniqueConstraint("user_id", "symbol", name="uq_demo_holding"),
    )
    op.create_index("ix_demo_holdings_user_id", "demo_holdings", ["user_id"])

    op.create_table(
        "demo_orders",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("symbol", sa.String(32), nullable=False),
        sa.Column("side", side, nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("price", sa.Numeric(18, 4), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="filled"),
        sa.Column("created_at", sa.DateTime(timezone=True), **_ts),
        sa.Column("updated_at", sa.DateTime(timezone=True), **_ts),
    )
    op.create_index("ix_demo_orders_user_id", "demo_orders", ["user_id"])


def downgrade() -> None:
    op.drop_table("demo_orders")
    op.drop_table("demo_holdings")
    op.drop_table("demo_accounts")
    side.drop(op.get_bind(), checkfirst=True)

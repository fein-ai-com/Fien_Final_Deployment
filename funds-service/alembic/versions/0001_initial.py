"""initial funds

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

pay_status = sa.Enum(
    "created", "pending", "verified", "failed", "ledger_posted", "reconciled",
    name="payment_status",
)
entry_type = sa.Enum(
    "cash_deposit_pending", "cash_deposit_confirmed", "cash_withdrawal_pending",
    "cash_withdrawal_completed", "trade_debit", "trade_credit", "fee_tax",
    "adjustment", "refund", name="ledger_entry_type",
)
_ts = dict(server_default=sa.func.now())


def upgrade() -> None:
    op.create_table(
        "payments",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("status", pay_status, nullable=False, server_default="created"),
        sa.Column("provider_reference", sa.String(120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), **_ts),
        sa.Column("updated_at", sa.DateTime(timezone=True), **_ts),
        sa.UniqueConstraint("provider_reference", name="uq_payment_provider_ref"),
    )
    op.create_index("ix_payments_user_id", "payments", ["user_id"])

    op.create_table(
        "ledger_entries",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("entry_type", entry_type, nullable=False),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("event_key", sa.String(140), nullable=False),
        sa.Column("reference", sa.String(120), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), **_ts),
        sa.Column("updated_at", sa.DateTime(timezone=True), **_ts),
        sa.UniqueConstraint("event_key", name="uq_ledger_event_key"),
    )
    op.create_index("ix_ledger_entries_user_id", "ledger_entries", ["user_id"])


def downgrade() -> None:
    op.drop_table("ledger_entries")
    op.drop_table("payments")
    entry_type.drop(op.get_bind(), checkfirst=True)
    pay_status.drop(op.get_bind(), checkfirst=True)

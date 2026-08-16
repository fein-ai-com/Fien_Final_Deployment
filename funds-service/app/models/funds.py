"""Funds & ledger models. The ledger is the source of truth (funds_payments_spec).
Append-only entries; balance is derived. Payment status never mutates balance
without a verified webhook path, and duplicate webhooks must not double-credit."""
from __future__ import annotations

import enum
import uuid

from sqlalchemy import Enum, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class EntryType(enum.StrEnum):
    cash_deposit_pending = "cash_deposit_pending"
    cash_deposit_confirmed = "cash_deposit_confirmed"
    cash_withdrawal_pending = "cash_withdrawal_pending"
    cash_withdrawal_completed = "cash_withdrawal_completed"
    trade_debit = "trade_debit"
    trade_credit = "trade_credit"
    fee_tax = "fee_tax"
    adjustment = "adjustment"
    refund = "refund"


# Sign applied to each confirmed entry type when deriving balance.
# Pending entries do not affect available balance.
BALANCE_SIGN: dict[EntryType, int] = {
    EntryType.cash_deposit_confirmed: +1,
    EntryType.cash_withdrawal_completed: -1,
    EntryType.trade_debit: -1,
    EntryType.trade_credit: +1,
    EntryType.fee_tax: -1,
    EntryType.adjustment: +1,
    EntryType.refund: +1,
}


class PaymentStatus(enum.StrEnum):
    created = "created"
    pending = "pending"
    verified = "verified"
    failed = "failed"
    ledger_posted = "ledger_posted"
    reconciled = "reconciled"


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (UniqueConstraint("provider_reference", name="uq_payment_provider_ref"),)

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    amount: Mapped[float] = mapped_column(Numeric(18, 2))
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus, name="payment_status"), default=PaymentStatus.created
    )
    provider_reference: Mapped[str] = mapped_column(String(120))


class LedgerEntry(Base):
    """Append-only. Never updated or deleted."""

    __tablename__ = "ledger_entries"
    # event_key dedups webhook-driven postings → no double-credit.
    __table_args__ = (UniqueConstraint("event_key", name="uq_ledger_event_key"),)

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    entry_type: Mapped[EntryType] = mapped_column(Enum(EntryType, name="ledger_entry_type"))
    amount: Mapped[float] = mapped_column(Numeric(18, 2))
    event_key: Mapped[str] = mapped_column(String(140))
    reference: Mapped[str | None] = mapped_column(String(120), nullable=True)

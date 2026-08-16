"""Funds logic: deposit init, signature-verified webhook posting, derived balance."""
from __future__ import annotations

import hashlib
import hmac
import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import BadRequest, NotFound
from app.models.funds import (
    BALANCE_SIGN,
    EntryType,
    LedgerEntry,
    Payment,
    PaymentStatus,
)

# Prototype webhook secret; real impl reads from secret manager per provider.
_WEBHOOK_SECRET = b"demo-webhook-secret"


def sign_event(provider_reference: str, event_id: str) -> str:
    msg = f"{provider_reference}:{event_id}".encode()
    return hmac.new(_WEBHOOK_SECRET, msg, hashlib.sha256).hexdigest()


class FundsService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def init_deposit(self, user_id: uuid.UUID, amount: float) -> Payment:
        ref = f"pay_{uuid.uuid4().hex[:18]}"
        payment = Payment(
            user_id=user_id, amount=amount, status=PaymentStatus.pending, provider_reference=ref
        )
        self._db.add(payment)
        # Pending ledger marker (does not affect available balance).
        self._db.add(
            LedgerEntry(
                user_id=user_id, entry_type=EntryType.cash_deposit_pending, amount=amount,
                event_key=f"pending:{ref}", reference=ref,
            )
        )
        await self._db.flush()
        return payment

    async def handle_webhook(
        self, *, provider_reference: str, event_id: str, signature: str, succeeded: bool
    ) -> Payment:
        if not hmac.compare_digest(signature, sign_event(provider_reference, event_id)):
            raise BadRequest(
                "PAYMENT_WEBHOOK_SIGNATURE_INVALID", "Payment verification failed."
            )
        payment = (
            await self._db.execute(
                select(Payment).where(Payment.provider_reference == provider_reference)
            )
        ).scalar_one_or_none()
        if payment is None:
            raise NotFound("PAYMENT_NOT_FOUND", "Unknown payment reference.")

        if not succeeded:
            payment.status = PaymentStatus.failed
            await self._db.flush()
            return payment

        # Idempotent credit: event_key unique → duplicate webhook is a no-op.
        event_key = f"confirm:{provider_reference}:{event_id}"
        already = (
            await self._db.execute(
                select(LedgerEntry).where(LedgerEntry.event_key == event_key)
            )
        ).scalar_one_or_none()
        if already is None:
            self._db.add(
                LedgerEntry(
                    user_id=payment.user_id, entry_type=EntryType.cash_deposit_confirmed,
                    amount=payment.amount, event_key=event_key, reference=provider_reference,
                )
            )
            payment.status = PaymentStatus.ledger_posted
        await self._db.flush()
        return payment

    async def balance(self, user_id: uuid.UUID) -> dict:
        rows = list(
            (
                await self._db.execute(
                    select(LedgerEntry).where(LedgerEntry.user_id == user_id)
                )
            ).scalars()
        )
        available = Decimal("0")
        pending = Decimal("0")
        for e in rows:
            sign = BALANCE_SIGN.get(e.entry_type)
            if sign is not None:
                available += Decimal(str(e.amount)) * sign
            elif e.entry_type == EntryType.cash_deposit_pending:
                pending += Decimal(str(e.amount))
        return {"available_balance": float(available), "pending_deposits": float(pending)}

    async def ledger(self, user_id: uuid.UUID) -> list[LedgerEntry]:
        rows = await self._db.execute(
            select(LedgerEntry)
            .where(LedgerEntry.user_id == user_id)
            .order_by(LedgerEntry.created_at.desc())
        )
        return list(rows.scalars().all())

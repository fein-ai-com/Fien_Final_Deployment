"""Funds routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.api.deps import CurrentUserDep, DbSession, require_roles
from app.schemas.funds import (
    BalanceOut,
    DepositInit,
    LedgerEntryOut,
    PaymentOut,
    WebhookIn,
)
from app.services.funds_service import FundsService

router = APIRouter(prefix="/funds", tags=["funds"])


def _svc(db: DbSession) -> FundsService:
    return FundsService(db)


@router.get("/balance", response_model=BalanceOut)
async def balance(current: CurrentUserDep, db: DbSession) -> BalanceOut:
    return BalanceOut.model_validate(await _svc(db).balance(current.id))


@router.post("/deposits", response_model=PaymentOut, status_code=status.HTTP_201_CREATED)
async def init_deposit(body: DepositInit, current: CurrentUserDep, db: DbSession) -> PaymentOut:
    return PaymentOut.model_validate(await _svc(db).init_deposit(current.id, body.amount))


@router.get("/ledger", response_model=list[LedgerEntryOut])
async def ledger(current: CurrentUserDep, db: DbSession) -> list[LedgerEntryOut]:
    return [LedgerEntryOut.model_validate(e) for e in await _svc(db).ledger(current.id)]


# Provider webhook — authenticated as the service role; payload signature verified.
admin_router = APIRouter(
    prefix="/webhooks/funds",
    tags=["webhooks"],
    dependencies=[Depends(require_roles("service", "admin"))],
)


@admin_router.post("/payment", response_model=PaymentOut)
async def payment_webhook(body: WebhookIn, db: DbSession) -> PaymentOut:
    payment = await _svc(db).handle_webhook(
        provider_reference=body.provider_reference, event_id=body.event_id,
        signature=body.signature, succeeded=body.succeeded,
    )
    return PaymentOut.model_validate(payment)

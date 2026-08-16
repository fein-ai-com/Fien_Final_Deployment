"""Funds contracts."""
from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.models.funds import EntryType, PaymentStatus


class DepositInit(BaseModel):
    amount: float = Field(gt=0)


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    amount: float
    status: PaymentStatus
    provider_reference: str


class WebhookIn(BaseModel):
    provider_reference: str
    event_id: str
    signature: str
    succeeded: bool = True


class LedgerEntryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    entry_type: EntryType
    amount: float
    reference: str | None


class BalanceOut(BaseModel):
    available_balance: float
    pending_deposits: float

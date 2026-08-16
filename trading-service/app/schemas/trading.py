"""Trading contracts."""
from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.models.trading import OrderStatus, Side


class OrderTicket(BaseModel):
    symbol: str
    side: Side
    quantity: int = Field(gt=0)
    limit_price: float = Field(gt=0)


class PreviewOut(BaseModel):
    symbol: str
    side: Side
    quantity: int
    limit_price: float
    estimated_value: float
    estimated_charges: float
    warnings: list[str]
    passed: bool


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    symbol: str
    side: Side
    quantity: int
    limit_price: float
    status: OrderStatus
    broker_reference: str | None
    reject_reason: str | None

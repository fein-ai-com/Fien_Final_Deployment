"""Demo contracts."""
from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.models.demo import Side


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: uuid.UUID
    cash_balance: float
    starting_cash: float


class HoldingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    symbol: str
    quantity: int
    avg_price: float


class OrderIn(BaseModel):
    symbol: str
    side: Side
    quantity: int = Field(gt=0)
    price: float = Field(gt=0)


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    symbol: str
    side: Side
    quantity: int
    price: float
    status: str


class TopUp(BaseModel):
    amount: float = Field(gt=0)

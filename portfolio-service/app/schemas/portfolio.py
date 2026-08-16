"""Portfolio contracts."""
from __future__ import annotations

import datetime as dt
import uuid

from pydantic import BaseModel, ConfigDict, Field


class HoldingSync(BaseModel):
    user_id: uuid.UUID
    symbol: str
    quantity: int = Field(ge=0)
    avg_cost: float = Field(ge=0)
    sector: str = "uncategorized"
    last_price: float = Field(ge=0, default=0)
    price_source: str | None = None
    price_as_of: dt.datetime | None = None


class PositionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    symbol: str
    sector: str
    quantity: int
    avg_cost: float
    last_price: float
    price_source: str | None
    price_as_of: dt.datetime | None
    current_value: float
    cost_basis: float
    unrealized_pl: float


class AllocationSlice(BaseModel):
    sector: str
    value: float
    weight: float


class SummaryOut(BaseModel):
    total_value: float
    total_cost: float
    total_unrealized_pl: float
    allocation: list[AllocationSlice]

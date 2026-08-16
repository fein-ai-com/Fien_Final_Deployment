"""Market contracts."""
from __future__ import annotations

import datetime as dt
import uuid

from pydantic import BaseModel, ConfigDict

from app.models.market import NewsScope


class InstrumentIn(BaseModel):
    symbol: str
    name: str
    exchange: str
    sector: str | None = None


class InstrumentOut(InstrumentIn):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    is_active: bool


class QuoteIn(BaseModel):
    symbol: str
    price: float
    source: str
    as_of: dt.datetime
    currency: str = "INR"
    delayed: bool = True


class QuoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    symbol: str
    price: float
    currency: str
    source: str
    as_of: dt.datetime
    delayed: bool


class NewsIn(BaseModel):
    external_id: str
    title: str
    url: str
    source: str
    published_at: dt.datetime
    scope: NewsScope = NewsScope.market_wide
    symbol: str | None = None


class NewsOut(NewsIn):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID

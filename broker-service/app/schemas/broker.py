"""Broker contracts."""
from __future__ import annotations

import datetime as dt
import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic_core import PydanticCustomError

from app.models.broker import ConnectionStatus


class ConnectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: uuid.UUID
    broker: str
    status: ConnectionStatus
    external_account_id: str | None
    token_expires_at: dt.datetime | None
    last_error: str | None
    account_name: str | None = None


class LinkInitiateIn(BaseModel):
    broker: str = "zerodha"


class LinkInitiateOut(BaseModel):
    login_url: str
    state: str
    status: ConnectionStatus


class LinkCallbackIn(BaseModel):
    state: str
    auth_code: str


class HealthOut(BaseModel):
    status: ConnectionStatus
    healthy: bool
    detail: str


class BrokerHoldingOut(BaseModel):
    symbol: str
    exchange: str | None
    quantity: int
    average_price: float
    last_price: float
    pnl: float
    day_change_percentage: float


class BrokerFundsOut(BaseModel):
    available_cash: float
    net: float
    used_margin: float


# ---- Live orders (delivery equity only) ------------------------------------


class BrokerOrderIn(BaseModel):
    exchange: Literal["NSE", "BSE"] = "NSE"
    # Kite trading symbols: capitals, digits and a few marks (e.g. M&M, BAJAJ-AUTO).
    symbol: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z0-9&\-]+$")
    side: Literal["BUY", "SELL"]
    quantity: int = Field(ge=1, le=100_000)
    order_type: Literal["MARKET", "LIMIT"] = "MARKET"
    price: float | None = Field(default=None, gt=0, le=10_000_000)

    @model_validator(mode="after")
    def _price_matches_type(self) -> "BrokerOrderIn":
        self.symbol = self.symbol.upper()
        if self.order_type == "LIMIT" and self.price is None:
            raise PydanticCustomError("limit_price_required", "A limit order needs a price.")
        if self.order_type == "MARKET":
            self.price = None
        return self


class BrokerOrderRequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    status: str
    broker_order_id: str | None
    message: str | None
    exchange: str
    symbol: str
    side: str
    quantity: int
    order_type: str
    price: float | None
    product: str


class BrokerOrderOut(BaseModel):
    """One order from the broker's order book (today)."""
    order_id: str
    exchange: str | None
    symbol: str | None
    side: str | None
    quantity: int
    filled_quantity: int
    order_type: str | None
    product: str | None
    price: float
    average_price: float
    status: str | None
    status_message: str | None
    placed_at: str | None
    cancellable: bool

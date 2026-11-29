"""Broker contracts."""
from __future__ import annotations

import datetime as dt
import uuid

from pydantic import BaseModel, ConfigDict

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

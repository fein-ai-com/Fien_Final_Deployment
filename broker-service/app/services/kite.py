"""Minimal Zerodha Kite Connect (v3) client.

Docs: https://kite.trade/docs/connect/v3/
Flow: the user logs in on kite.zerodha.com, Kite redirects to the app's
registered redirect URL with a one-time `request_token`, and we exchange it
(signed with the API secret) for an `access_token` that is valid until ~6 AM
IST the next day.
"""
from __future__ import annotations

import datetime as dt
import hashlib
from typing import Any
from urllib.parse import urlencode

import httpx

from app.core.config import get_settings

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

# Tests swap this for an httpx.MockTransport so no real network calls are made.
transport: httpx.AsyncBaseTransport | None = None


class KiteError(Exception):
    """Kite returned an error (or could not be reached)."""

    def __init__(self, message: str, error_type: str | None = None, status: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.error_type = error_type  # e.g. TokenException, InputException, NetworkError
        self.status = status

    @property
    def session_expired(self) -> bool:
        return self.error_type == "TokenException"


def is_configured() -> bool:
    s = get_settings()
    return bool(s.kite_api_key and s.kite_api_secret)


def login_url(state: str) -> str:
    """Kite login page; `state` comes back to our redirect URL via redirect_params."""
    s = get_settings()
    query = urlencode({"v": "3", "api_key": s.kite_api_key, "redirect_params": urlencode({"state": state})})
    return f"{s.kite_login_url}?{query}"


def session_expiry(now: dt.datetime | None = None) -> dt.datetime:
    """Kite access tokens expire at 6:00 AM IST the following morning."""
    now = (now or dt.datetime.now(tz=dt.UTC)).astimezone(IST)
    six = now.replace(hour=6, minute=0, second=0, microsecond=0)
    if now >= six:
        six += dt.timedelta(days=1)
    return six.astimezone(dt.UTC)


async def _request(
    method: str,
    path: str,
    *,
    access_token: str | None = None,
    data: dict[str, str] | None = None,
    params: dict[str, str] | None = None,
) -> Any:
    s = get_settings()
    headers = {"X-Kite-Version": "3"}
    if access_token:
        headers["Authorization"] = f"token {s.kite_api_key}:{access_token}"
    try:
        async with httpx.AsyncClient(
            base_url=s.kite_base_url, timeout=s.kite_timeout_seconds, transport=transport
        ) as client:
            r = await client.request(method, path, headers=headers, data=data, params=params)
    except httpx.HTTPError as exc:
        raise KiteError("Couldn't reach Zerodha. Please try again.", "NetworkError") from exc
    try:
        body = r.json()
    except ValueError:
        raise KiteError(f"Unexpected response from Zerodha (HTTP {r.status_code}).", status=r.status_code) from None
    if r.status_code >= 400 or body.get("status") == "error":
        raise KiteError(body.get("message") or f"Zerodha error (HTTP {r.status_code}).",
                        body.get("error_type"), r.status_code)
    return body.get("data")


async def create_session(request_token: str) -> dict[str, Any]:
    """Exchange a request_token for a session (access_token, user_id, user_name, ...)."""
    s = get_settings()
    secret = s.kite_api_secret.get_secret_value() if s.kite_api_secret else ""
    checksum = hashlib.sha256(f"{s.kite_api_key}{request_token}{secret}".encode()).hexdigest()
    return await _request(
        "POST", "/session/token",
        data={"api_key": s.kite_api_key or "", "request_token": request_token, "checksum": checksum},
    )


async def profile(access_token: str) -> dict[str, Any]:
    return await _request("GET", "/user/profile", access_token=access_token)


async def holdings(access_token: str) -> list[dict[str, Any]]:
    return await _request("GET", "/portfolio/holdings", access_token=access_token) or []


async def margins(access_token: str) -> dict[str, Any]:
    return await _request("GET", "/user/margins", access_token=access_token) or {}


async def invalidate(access_token: str) -> None:
    s = get_settings()
    await _request("DELETE", "/session/token", access_token=access_token,
                   params={"api_key": s.kite_api_key or "", "access_token": access_token})


# ---- Orders ---------------------------------------------------------------
# https://kite.trade/docs/connect/v3/orders/
# Order placement is accepted only from the static IPs registered on the Kite
# developer account (SEBI retail algo rules, in force since 1 April 2026).

ORDER_TAG = "fiensi"  # shows in the Kite order book; max 20 alphanumeric chars


async def place_order(
    access_token: str,
    *,
    exchange: str,
    tradingsymbol: str,
    transaction_type: str,
    quantity: int,
    order_type: str,
    price: float | None = None,
    product: str = "CNC",
) -> str:
    """Place a regular day order; returns Kite's order_id."""
    data = {
        "exchange": exchange,
        "tradingsymbol": tradingsymbol,
        "transaction_type": transaction_type,
        "quantity": str(quantity),
        "order_type": order_type,
        "product": product,
        "validity": "DAY",
        "tag": ORDER_TAG,
    }
    if order_type == "LIMIT":
        data["price"] = f"{price:.2f}"
    else:
        # Kite rejects API market orders without market protection; -1 = Kite's default.
        data["market_protection"] = "-1"
    result = await _request("POST", "/orders/regular", access_token=access_token, data=data)
    return str((result or {}).get("order_id", ""))


async def orders(access_token: str) -> list[dict[str, Any]]:
    """Today's orders for the account (Kite clears the order book daily)."""
    return await _request("GET", "/orders", access_token=access_token) or []


async def cancel_order(access_token: str, order_id: str) -> str:
    result = await _request("DELETE", f"/orders/regular/{order_id}", access_token=access_token)
    return str((result or {}).get("order_id", order_id))

"""Broker connection lifecycle with Zerodha Kite Connect.

initiate -> (user logs in on kite.zerodha.com) -> callback with request_token
-> active. The access token is exchanged server-side, stored encrypted, and
never returned to the client. Holdings and funds are read live from Kite.
"""
from __future__ import annotations

import datetime as dt
import logging
import secrets
import uuid

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import crypto
from app.core.errors import AppError, BadRequest
from app.models.broker import BrokerConnection, ConnectionStatus
from app.services import kite

logger = logging.getLogger("broker.audit")

SUPPORTED_BROKERS = {"zerodha"}


def _not_configured() -> AppError:
    return AppError(
        code="BROKER_NOT_CONFIGURED",
        message="Zerodha isn't configured on this server (set KITE_API_KEY and KITE_API_SECRET).",
        http_status=status.HTTP_503_SERVICE_UNAVAILABLE,
    )


def _session_expired() -> AppError:
    return AppError(
        code="BROKER_SESSION_EXPIRED",
        message="Your Zerodha session has expired. Please reconnect.",
        http_status=status.HTTP_409_CONFLICT,
    )


def _upstream(exc: kite.KiteError) -> AppError:
    return AppError(code="BROKER_UPSTREAM_ERROR", message=exc.message, http_status=status.HTTP_502_BAD_GATEWAY)


def _aware(ts: dt.datetime | None) -> dt.datetime | None:
    # SQLite returns naive timestamps; treat them as UTC.
    return ts.replace(tzinfo=dt.UTC) if ts is not None and ts.tzinfo is None else ts


class BrokerService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_or_create(self, user_id: uuid.UUID) -> BrokerConnection:
        row = (
            await self._db.execute(
                select(BrokerConnection).where(BrokerConnection.user_id == user_id)
            )
        ).scalar_one_or_none()
        if row is None:
            row = BrokerConnection(user_id=user_id)
            self._db.add(row)
            await self._db.flush()
        return row

    # ---- linking -------------------------------------------------------------

    async def initiate(self, user_id: uuid.UUID, broker: str) -> tuple[BrokerConnection, str, str]:
        if broker not in SUPPORTED_BROKERS:
            raise BadRequest("BROKER_UNSUPPORTED", f"Broker '{broker}' is not supported. Use 'zerodha'.")
        if not kite.is_configured():
            raise _not_configured()
        conn = await self.get_or_create(user_id)
        conn.broker = broker
        conn.status = ConnectionStatus.linking
        state = secrets.token_urlsafe(24)
        # CSRF state is held in token_reference until the callback consumes it.
        conn.token_reference = f"state:{state}"
        conn.last_error = None
        logger.info("audit.broker_link_initiated", extra={"user_id": str(user_id)})
        return conn, state, kite.login_url(state)

    async def callback(self, user_id: uuid.UUID, *, state: str, auth_code: str) -> BrokerConnection:
        conn = await self.get_or_create(user_id)
        if conn.status != ConnectionStatus.linking or conn.token_reference != f"state:{state}":
            raise BadRequest("BROKER_LINK_STATE_INVALID", "Link state is invalid or expired. Please try again.")
        if not auth_code:
            await self._fail(conn, "Zerodha didn't return a request token.")
            raise BadRequest("BROKER_LINK_FAILED", "Authorization failed.")
        try:
            session = await kite.create_session(auth_code)
        except kite.KiteError as exc:
            await self._fail(conn, exc.message)
            raise BadRequest("BROKER_LINK_FAILED", f"Zerodha rejected the login: {exc.message}") from None

        conn.status = ConnectionStatus.active
        conn.external_account_id = session.get("user_id")
        conn.account_name = session.get("user_name") or session.get("user_shortname")
        conn.access_token_enc = crypto.encrypt(session["access_token"])
        conn.token_reference = "db:encrypted"
        conn.token_expires_at = kite.session_expiry()
        conn.last_error = None
        logger.info("audit.broker_linked", extra={"user_id": str(user_id), "broker": conn.broker})
        return conn

    async def _fail(self, conn: BrokerConnection, message: str) -> None:
        conn.status = ConnectionStatus.error
        conn.token_reference = None
        conn.last_error = message[:200]
        # Persist the error state even though the request will return an error.
        await self._db.commit()

    async def unlink(self, user_id: uuid.UUID) -> BrokerConnection:
        conn = await self.get_or_create(user_id)
        token = crypto.decrypt(conn.access_token_enc) if conn.access_token_enc else None
        if token:
            try:
                await kite.invalidate(token)  # end the session at Zerodha too
            except kite.KiteError:
                pass  # already expired or unreachable: still forget it locally
        conn.status = ConnectionStatus.revoked
        conn.token_reference = None
        conn.access_token_enc = None
        conn.token_expires_at = None
        logger.info("audit.broker_revoked", extra={"user_id": str(user_id)})
        return conn

    # ---- session + live data -------------------------------------------------

    def _expire(self, conn: BrokerConnection) -> None:
        conn.status = ConnectionStatus.expired
        conn.access_token_enc = None
        conn.token_reference = None

    async def _active_token(self, conn: BrokerConnection) -> str:
        expires = _aware(conn.token_expires_at)
        if conn.status == ConnectionStatus.active and expires is not None and expires <= dt.datetime.now(tz=dt.UTC):
            self._expire(conn)
            await self._db.commit()
        if conn.status != ConnectionStatus.active:
            raise AppError(code="BROKER_NOT_LINKED", message="Connect your Zerodha account first.",
                           http_status=status.HTTP_409_CONFLICT)
        token = crypto.decrypt(conn.access_token_enc) if conn.access_token_enc else None
        if not token:
            self._expire(conn)
            await self._db.commit()
            raise _session_expired()
        return token

    async def _call(self, conn: BrokerConnection, fn, token: str):
        try:
            return await fn(token)
        except kite.KiteError as exc:
            if exc.session_expired:
                self._expire(conn)
                await self._db.commit()
                raise _session_expired() from None
            raise _upstream(exc) from None

    async def health(self, user_id: uuid.UUID) -> dict:
        conn = await self.get_or_create(user_id)
        if conn.status == ConnectionStatus.active:
            try:
                token = await self._active_token(conn)
                await self._call(conn, kite.profile, token)
            except AppError as err:
                if err.code == "BROKER_UPSTREAM_ERROR":
                    return {"status": conn.status, "healthy": False, "detail": err.message}
        healthy = conn.status == ConnectionStatus.active
        detail = {
            ConnectionStatus.active: f"Connected to Zerodha as {conn.external_account_id}.",
            ConnectionStatus.expired: "Zerodha session expired (they end daily around 6 AM). Please reconnect.",
            ConnectionStatus.revoked: "Disconnected.",
            ConnectionStatus.linking: "Waiting for Zerodha login.",
            ConnectionStatus.error: conn.last_error or "Connection error.",
            ConnectionStatus.not_linked: "No broker connected yet.",
        }[conn.status]
        return {"status": conn.status, "healthy": healthy, "detail": detail}

    async def holdings(self, user_id: uuid.UUID) -> list[dict]:
        conn = await self.get_or_create(user_id)
        token = await self._active_token(conn)
        rows = await self._call(conn, kite.holdings, token)
        return [
            {
                "symbol": h.get("tradingsymbol"),
                "exchange": h.get("exchange"),
                "quantity": (h.get("quantity") or 0) + (h.get("t1_quantity") or 0),
                "average_price": h.get("average_price") or 0,
                "last_price": h.get("last_price") or 0,
                "pnl": h.get("pnl") or 0,
                "day_change_percentage": h.get("day_change_percentage") or 0,
            }
            for h in rows
        ]

    async def funds(self, user_id: uuid.UUID) -> dict:
        conn = await self.get_or_create(user_id)
        token = await self._active_token(conn)
        m = await self._call(conn, kite.margins, token)
        eq = m.get("equity") or {}
        return {
            "available_cash": (eq.get("available") or {}).get("cash", 0),
            "net": eq.get("net", 0),
            "used_margin": (eq.get("utilised") or {}).get("debits", 0),
        }

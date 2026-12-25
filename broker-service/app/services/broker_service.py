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
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import crypto
from app.core.errors import AppError, BadRequest
from app.schemas.broker import BrokerOrderIn
from app.models.broker import BrokerConnection, BrokerOrderRequest, ConnectionStatus, OrderRequestStatus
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


# Kite statuses in which an order can still be cancelled.
CANCELLABLE = {"OPEN", "TRIGGER PENDING", "AMO REQ RECEIVED", "OPEN PENDING",
               "VALIDATION PENDING", "PUT ORDER REQ RECEIVED", "MODIFY PENDING"}


def _rejected(message: str) -> AppError:
    return AppError(code="BROKER_ORDER_REJECTED", message=message,
                    http_status=422)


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

    # ---- live orders (delivery equity) ---------------------------------------

    async def _order_request(self, user_id: uuid.UUID, key: str) -> BrokerOrderRequest | None:
        return (
            await self._db.execute(
                select(BrokerOrderRequest).where(
                    BrokerOrderRequest.user_id == user_id, BrokerOrderRequest.idempotency_key == key
                )
            )
        ).scalar_one_or_none()

    async def place_order(self, user_id: uuid.UUID, *, idempotency_key: str, ticket: BrokerOrderIn) -> BrokerOrderRequest:
        """Send one real order to Zerodha, at most once per idempotency key."""
        if not kite.is_configured():
            raise _not_configured()
        existing = await self._order_request(user_id, idempotency_key)
        if existing is not None:
            return existing  # a retry or double click: never send it twice

        conn = await self.get_or_create(user_id)
        token = await self._active_token(conn)

        req = BrokerOrderRequest(
            user_id=user_id, idempotency_key=idempotency_key, broker=conn.broker,
            account_id=conn.external_account_id, exchange=ticket.exchange, symbol=ticket.symbol,
            side=ticket.side, quantity=ticket.quantity, order_type=ticket.order_type,
            price=ticket.price, product="CNC", status=OrderRequestStatus.pending,
        )
        self._db.add(req)
        try:
            await self._db.commit()  # recorded before anything is sent
        except IntegrityError:
            await self._db.rollback()  # the same key raced in from another request
            existing = await self._order_request(user_id, idempotency_key)
            if existing is None:
                raise
            return existing

        try:
            order_id = await kite.place_order(
                token, exchange=ticket.exchange, tradingsymbol=ticket.symbol,
                transaction_type=ticket.side, quantity=ticket.quantity,
                order_type=ticket.order_type, price=ticket.price,
            )
        except kite.KiteError as exc:
            if exc.session_expired:
                req.status, req.message = OrderRequestStatus.rejected, "Zerodha session expired."
                self._expire(conn)
                await self._db.commit()
                raise _session_expired() from None
            if exc.error_type == "NetworkError" or (exc.status or 0) >= 500:
                # Zerodha may or may not have received it; don't guess and never resend.
                req.status = OrderRequestStatus.unknown
                req.message = "We couldn't confirm this order with Zerodha. Check your order book before trying again."
                await self._db.commit()
                logger.warning("broker.order_unconfirmed", extra={"user_id": str(user_id), "request_id": str(req.id)})
                raise AppError(code="BROKER_ORDER_UNCONFIRMED", message=req.message,
                               http_status=status.HTTP_502_BAD_GATEWAY) from None
            req.status, req.message = OrderRequestStatus.rejected, exc.message[:300]
            await self._db.commit()
            logger.info("broker.order_rejected", extra={"user_id": str(user_id), "request_id": str(req.id),
                                                        "reason": exc.message[:200]})
            raise _rejected(exc.message) from None

        req.status, req.broker_order_id = OrderRequestStatus.placed, order_id
        req.message = "Order sent to Zerodha."
        await self._db.commit()
        logger.info("broker.order_placed", extra={
            "user_id": str(user_id), "request_id": str(req.id), "broker_order_id": order_id,
            "symbol": ticket.symbol, "exchange": ticket.exchange, "side": ticket.side,
            "quantity": ticket.quantity, "order_type": ticket.order_type,
        })
        return req

    async def list_orders(self, user_id: uuid.UUID) -> list[dict]:
        conn = await self.get_or_create(user_id)
        token = await self._active_token(conn)
        rows = await self._call(conn, kite.orders, token)
        out = [
            {
                "order_id": str(o.get("order_id")),
                "exchange": o.get("exchange"),
                "symbol": o.get("tradingsymbol"),
                "side": o.get("transaction_type"),
                "quantity": o.get("quantity") or 0,
                "filled_quantity": o.get("filled_quantity") or 0,
                "order_type": o.get("order_type"),
                "product": o.get("product"),
                "price": o.get("price") or 0,
                "average_price": o.get("average_price") or 0,
                "status": o.get("status"),
                "status_message": o.get("status_message"),
                "placed_at": o.get("order_timestamp"),
                "cancellable": (o.get("status") or "") in CANCELLABLE and o.get("variety", "regular") in ("regular", "amo"),
            }
            for o in rows
        ]
        return sorted(out, key=lambda o: o["placed_at"] or "", reverse=True)

    async def cancel_order(self, user_id: uuid.UUID, order_id: str) -> dict:
        if not order_id.isdigit() or len(order_id) > 30:
            raise BadRequest("BROKER_ORDER_ID_INVALID", "That isn't a valid Zerodha order id.")
        conn = await self.get_or_create(user_id)
        token = await self._active_token(conn)
        try:
            await kite.cancel_order(token, order_id)
        except kite.KiteError as exc:
            if exc.session_expired:
                self._expire(conn)
                await self._db.commit()
                raise _session_expired() from None
            if exc.error_type == "NetworkError" or (exc.status or 0) >= 500:
                raise _upstream(exc) from None
            raise _rejected(exc.message) from None
        logger.info("broker.order_cancelled", extra={"user_id": str(user_id), "broker_order_id": order_id})
        return {"order_id": order_id, "status": "cancel_requested"}

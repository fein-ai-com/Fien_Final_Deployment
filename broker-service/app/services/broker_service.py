"""Broker connection lifecycle: initiate -> callback -> active, health, unlink.

Provider OAuth is simulated for the prototype. Real impl exchanges auth_code with
the broker and stores the token in the secret manager, keeping only a reference."""
from __future__ import annotations

import datetime as dt
import logging
import secrets
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import BadRequest
from app.models.broker import BrokerConnection, ConnectionStatus

logger = logging.getLogger("broker.audit")

# Active broker sessions are short-lived (brokers expire intraday).
SESSION_TTL = dt.timedelta(hours=8)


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

    async def initiate(self, user_id: uuid.UUID, broker: str) -> tuple[BrokerConnection, str]:
        conn = await self.get_or_create(user_id)
        conn.broker = broker
        conn.status = ConnectionStatus.linking
        state = secrets.token_urlsafe(24)
        # State is stored as the token_reference slot transiently until callback.
        conn.token_reference = f"state:{state}"
        conn.last_error = None
        logger.info("audit.broker_link_initiated", extra={"user_id": str(user_id)})
        return conn, state

    async def callback(self, user_id: uuid.UUID, *, state: str, auth_code: str) -> BrokerConnection:
        conn = await self.get_or_create(user_id)
        if conn.status != ConnectionStatus.linking or conn.token_reference != f"state:{state}":
            raise BadRequest("BROKER_LINK_STATE_INVALID", "Link state is invalid or expired.")
        if not auth_code:
            conn.status = ConnectionStatus.error
            conn.last_error = "Missing auth code from provider."
            raise BadRequest("BROKER_LINK_FAILED", "Authorization failed.")

        # Simulated token exchange — store a secret-manager reference, not the token.
        conn.status = ConnectionStatus.active
        conn.external_account_id = f"acct_{auth_code[:8]}"
        conn.token_reference = f"secret://broker/{user_id}"
        conn.token_expires_at = dt.datetime.now(tz=dt.UTC) + SESSION_TTL
        conn.last_error = None
        logger.info("audit.broker_linked", extra={"user_id": str(user_id)})
        return conn

    async def unlink(self, user_id: uuid.UUID) -> BrokerConnection:
        conn = await self.get_or_create(user_id)
        conn.status = ConnectionStatus.revoked
        conn.token_reference = None
        conn.token_expires_at = None
        logger.info("audit.broker_revoked", extra={"user_id": str(user_id)})
        return conn

    async def health(self, user_id: uuid.UUID) -> dict:
        conn = await self.get_or_create(user_id)
        # Expire lazily on read. Normalize naive timestamps (SQLite) to UTC.
        expires = conn.token_expires_at
        if expires is not None and expires.tzinfo is None:
            expires = expires.replace(tzinfo=dt.UTC)
        if (
            conn.status == ConnectionStatus.active
            and expires is not None
            and expires <= dt.datetime.now(tz=dt.UTC)
        ):
            conn.status = ConnectionStatus.expired
        healthy = conn.status == ConnectionStatus.active
        detail = {
            ConnectionStatus.active: "Connected and ready for trading.",
            ConnectionStatus.expired: "Session expired — please re-link.",
            ConnectionStatus.revoked: "Connection revoked.",
            ConnectionStatus.linking: "Link in progress.",
            ConnectionStatus.error: conn.last_error or "Connection error.",
            ConnectionStatus.not_linked: "No broker linked yet.",
        }[conn.status]
        return {"status": conn.status, "healthy": healthy, "detail": detail}

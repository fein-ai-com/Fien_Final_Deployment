"""Notification logic: templated send, list, read-state."""
from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import BadRequest, NotFound
from app.models.notifications import Channel, DeliveryStatus, Notification
from app.services.templates import UnknownTemplate, render


class NotificationsService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def send(
        self, *, user_id: uuid.UUID, template: str, context: dict, channel: Channel
    ) -> Notification:
        try:
            category, title, body = render(template, context)
        except UnknownTemplate:
            raise BadRequest(
                "NOTIF_UNKNOWN_TEMPLATE", f"Unknown template '{template}'."
            ) from None
        except KeyError as e:
            raise BadRequest(
                "NOTIF_MISSING_CONTEXT", f"Template missing context: {e}"
            ) from None
        # in_app is delivered immediately; other channels are queued for a dispatcher.
        status = DeliveryStatus.delivered if channel == Channel.in_app else DeliveryStatus.queued
        row = Notification(
            user_id=user_id, channel=channel, category=category,
            title=title, body=body, status=status,
        )
        self._db.add(row)
        await self._db.flush()
        return row

    async def list_for_user(self, user_id: uuid.UUID, unread_only: bool) -> list[Notification]:
        stmt = select(Notification).where(Notification.user_id == user_id)
        if unread_only:
            stmt = stmt.where(Notification.read_at.is_(None))
        stmt = stmt.order_by(Notification.created_at.desc())
        return list((await self._db.execute(stmt)).scalars().all())

    async def unread_count(self, user_id: uuid.UUID) -> int:
        stmt = select(func.count()).select_from(Notification).where(
            Notification.user_id == user_id, Notification.read_at.is_(None)
        )
        return int((await self._db.execute(stmt)).scalar_one())

    async def mark_read(self, user_id: uuid.UUID, notif_id: uuid.UUID) -> Notification:
        row = await self._db.get(Notification, notif_id)
        if row is None or row.user_id != user_id:
            raise NotFound("NOTIF_NOT_FOUND", "Notification not found.")
        if row.read_at is None:
            row.read_at = dt.datetime.now(tz=dt.UTC)
        return row

    async def mark_all_read(self, user_id: uuid.UUID) -> int:
        now = dt.datetime.now(tz=dt.UTC)
        result = await self._db.execute(
            update(Notification)
            .where(Notification.user_id == user_id, Notification.read_at.is_(None))
            .values(read_at=now)
        )
        return result.rowcount or 0

"""Notification routes."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import CurrentUserDep, DbSession, require_roles
from app.schemas.notifications import NotificationOut, SendIn, UnreadCount
from app.services.notifications_service import NotificationsService

router = APIRouter(prefix="/notifications", tags=["notifications"])


def _svc(db: DbSession) -> NotificationsService:
    return NotificationsService(db)


@router.get("/me", response_model=list[NotificationOut])
async def my_notifications(
    current: CurrentUserDep, db: DbSession, unread_only: bool = Query(default=False)
) -> list[NotificationOut]:
    rows = await _svc(db).list_for_user(current.id, unread_only)
    return [NotificationOut.model_validate(r) for r in rows]


@router.get("/me/unread-count", response_model=UnreadCount)
async def unread_count(current: CurrentUserDep, db: DbSession) -> UnreadCount:
    return UnreadCount(unread=await _svc(db).unread_count(current.id))


@router.post("/me/read/{notif_id}", response_model=NotificationOut)
async def mark_read(notif_id: uuid.UUID, current: CurrentUserDep, db: DbSession) -> NotificationOut:
    return NotificationOut.model_validate(await _svc(db).mark_read(current.id, notif_id))


@router.post("/me/read-all", response_model=UnreadCount)
async def mark_all_read(current: CurrentUserDep, db: DbSession) -> UnreadCount:
    await _svc(db).mark_all_read(current.id)
    return UnreadCount(unread=0)


# Other services send notifications via the service role using templates.
admin_router = APIRouter(
    prefix="/notifications/dispatch",
    tags=["dispatch"],
    dependencies=[Depends(require_roles("service", "admin"))],
)


@admin_router.post("", response_model=NotificationOut, status_code=status.HTTP_201_CREATED)
async def dispatch(body: SendIn, db: DbSession) -> NotificationOut:
    notif = await _svc(db).send(
        user_id=body.user_id, template=body.template, context=body.context, channel=body.channel
    )
    return NotificationOut.model_validate(notif)

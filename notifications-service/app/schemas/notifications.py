"""Notification contracts."""
from __future__ import annotations

import datetime as dt
import uuid

from pydantic import BaseModel, ConfigDict

from app.models.notifications import Category, Channel, DeliveryStatus


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    channel: Channel
    category: Category
    title: str
    body: str
    status: DeliveryStatus
    read_at: dt.datetime | None
    created_at: dt.datetime


class SendIn(BaseModel):
    user_id: uuid.UUID
    template: str
    context: dict = {}
    channel: Channel = Channel.in_app


class UnreadCount(BaseModel):
    unread: int

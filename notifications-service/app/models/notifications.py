"""Notification models. Compliance-safe templated messages across channels
(notifications_spec). In-app delivery is implemented; email/push are recorded as
queued for a real dispatcher to pick up."""
from __future__ import annotations

import datetime as dt
import enum
import uuid

from sqlalchemy import DateTime, Enum, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Channel(enum.StrEnum):
    in_app = "in_app"
    email = "email"
    push = "push"


class Category(enum.StrEnum):
    account = "account"
    trade = "trade"
    funds = "funds"
    security = "security"
    marketing = "marketing"
    system = "system"


class DeliveryStatus(enum.StrEnum):
    queued = "queued"
    delivered = "delivered"  # in_app is delivered immediately


class Notification(Base):
    __tablename__ = "notifications"

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    channel: Mapped[Channel] = mapped_column(Enum(Channel, name="notif_channel"))
    category: Mapped[Category] = mapped_column(Enum(Category, name="notif_category"))
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    status: Mapped[DeliveryStatus] = mapped_column(
        Enum(DeliveryStatus, name="notif_status"), default=DeliveryStatus.queued
    )
    read_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

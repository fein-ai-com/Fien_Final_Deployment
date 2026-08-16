"""Consent request/response contracts."""
from __future__ import annotations

import datetime as dt
import uuid

from pydantic import BaseModel, ConfigDict

from app.models.consent import ConsentAction, Purpose


class PolicyCreate(BaseModel):
    purpose: Purpose
    text: str
    required: bool = False


class PolicyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    purpose: Purpose
    version: int
    text: str
    required: bool
    is_active: bool


class ConsentDecision(BaseModel):
    purpose: Purpose
    action: ConsentAction
    source: str | None = None


class ConsentStateOut(BaseModel):
    """Current derived consent state for one purpose."""

    purpose: Purpose
    granted: bool
    policy_version: int | None
    latest_available_version: int | None
    up_to_date: bool  # granted against the currently-active policy version
    updated_at: dt.datetime | None


class ConsentRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    purpose: Purpose
    action: ConsentAction
    policy_version: int
    occurred_at: dt.datetime
    source: str | None

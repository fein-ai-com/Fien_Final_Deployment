"""Admin contracts."""
from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict


class AuditIn(BaseModel):
    actor_id: uuid.UUID | None = None
    user_id: uuid.UUID | None = None
    action: str
    resource: str
    source_service: str
    event_metadata: dict = {}


class AuditOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    actor_id: uuid.UUID | None
    user_id: uuid.UUID | None
    action: str
    resource: str
    source_service: str
    event_metadata: dict


class FlagIn(BaseModel):
    enabled: bool
    description: str = ""


class FlagOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    key: str
    enabled: bool
    description: str

"""AI contracts."""
from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.models.ai import ResponseStatus


class KnowledgeIn(BaseModel):
    title: str
    content: str
    source: str
    tags: str = ""


class KnowledgeOut(KnowledgeIn):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class Citation(BaseModel):
    doc_id: uuid.UUID
    title: str
    source: str


class ChatOut(BaseModel):
    response: str
    status: ResponseStatus
    citations: list[Citation]
    disclaimer: str


class TurnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    prompt: str
    response: str
    status: ResponseStatus

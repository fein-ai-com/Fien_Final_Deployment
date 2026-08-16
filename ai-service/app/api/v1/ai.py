"""AI assistant routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.api.deps import CurrentUserDep, DbSession, require_roles
from app.schemas.ai import ChatIn, ChatOut, KnowledgeIn, KnowledgeOut, TurnOut
from app.services.ai_service import AIService

router = APIRouter(prefix="/ai", tags=["ai"])


def _svc(db: DbSession) -> AIService:
    return AIService(db)


@router.post("/chat", response_model=ChatOut)
async def chat(body: ChatIn, current: CurrentUserDep, db: DbSession) -> ChatOut:
    return ChatOut.model_validate(await _svc(db).chat(current.id, body.message))


@router.get("/conversations/me", response_model=list[TurnOut])
async def history(current: CurrentUserDep, db: DbSession) -> list[TurnOut]:
    return [TurnOut.model_validate(t) for t in await _svc(db).history(current.id)]


# Knowledge-base curation (reviewed content only).
admin_router = APIRouter(
    prefix="/admin/ai",
    tags=["admin"],
    dependencies=[Depends(require_roles("admin", "compliance"))],
)


@admin_router.post("/knowledge", response_model=KnowledgeOut, status_code=status.HTTP_201_CREATED)
async def add_knowledge(body: KnowledgeIn, db: DbSession) -> KnowledgeOut:
    return KnowledgeOut.model_validate(await _svc(db).add_doc(body.model_dump()))

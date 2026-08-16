"""Financial brain routes."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Response, status

from app.api.deps import CurrentUserDep, DbSession
from app.schemas.brain import (
    MemoryIn,
    MemoryOut,
    ProfileOut,
    SimulateIn,
    SimulateOut,
    StressIn,
    StressOut,
)
from app.services.brain_service import BrainService

router = APIRouter(prefix="/brain", tags=["brain"])


def _svc(db: DbSession) -> BrainService:
    return BrainService(db)


@router.post("/memories", response_model=MemoryOut, status_code=status.HTTP_201_CREATED)
async def add_memory(body: MemoryIn, current: CurrentUserDep, db: DbSession) -> MemoryOut:
    return MemoryOut.model_validate(await _svc(db).add_memory(current.id, body.model_dump()))


@router.get("/memories", response_model=list[MemoryOut])
async def list_memories(current: CurrentUserDep, db: DbSession) -> list[MemoryOut]:
    return [MemoryOut.model_validate(m) for m in await _svc(db).list_memories(current.id)]


@router.delete("/memories/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_memory(memory_id: uuid.UUID, current: CurrentUserDep, db: DbSession) -> Response:
    await _svc(db).delete_memory(current.id, memory_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/profile", response_model=ProfileOut)
async def profile(current: CurrentUserDep, db: DbSession) -> ProfileOut:
    return ProfileOut.model_validate(await _svc(db).profile(current.id))


@router.post("/simulate", response_model=SimulateOut)
async def simulate(body: SimulateIn, current: CurrentUserDep, db: DbSession) -> SimulateOut:
    return SimulateOut.model_validate(BrainService.simulate(body.model_dump()))


@router.post("/stress-test", response_model=StressOut)
async def stress_test(body: StressIn, current: CurrentUserDep, db: DbSession) -> StressOut:
    return StressOut.model_validate(BrainService.stress_test(body.model_dump()))

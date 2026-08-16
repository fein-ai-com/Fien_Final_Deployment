"""Data access for policies and consent records."""
from __future__ import annotations

import uuid

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.consent import ConsentPolicy, ConsentRecord, Purpose


class PolicyRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._db = session

    async def active_for(self, purpose: Purpose) -> ConsentPolicy | None:
        result = await self._db.execute(
            select(ConsentPolicy).where(
                ConsentPolicy.purpose == purpose, ConsentPolicy.is_active.is_(True)
            )
        )
        return result.scalar_one_or_none()

    async def max_version(self, purpose: Purpose) -> int:
        result = await self._db.execute(
            select(func.coalesce(func.max(ConsentPolicy.version), 0)).where(
                ConsentPolicy.purpose == purpose
            )
        )
        return int(result.scalar_one())

    async def deactivate_all(self, purpose: Purpose) -> None:
        await self._db.execute(
            update(ConsentPolicy)
            .where(ConsentPolicy.purpose == purpose, ConsentPolicy.is_active.is_(True))
            .values(is_active=False)
        )

    async def add(self, policy: ConsentPolicy) -> ConsentPolicy:
        self._db.add(policy)
        await self._db.flush()
        return policy


class RecordRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._db = session

    async def add(self, record: ConsentRecord) -> ConsentRecord:
        self._db.add(record)
        await self._db.flush()
        return record

    async def latest_per_purpose(self, user_id: uuid.UUID) -> dict[Purpose, ConsentRecord]:
        """Most recent event for each purpose — defines current consent state."""
        rows = (
            await self._db.execute(
                select(ConsentRecord)
                .where(ConsentRecord.user_id == user_id)
                .order_by(ConsentRecord.occurred_at.desc())
            )
        ).scalars()
        latest: dict[Purpose, ConsentRecord] = {}
        for rec in rows:
            latest.setdefault(rec.purpose, rec)  # first seen = newest (desc order)
        return latest

    async def history(self, user_id: uuid.UUID) -> list[ConsentRecord]:
        rows = await self._db.execute(
            select(ConsentRecord)
            .where(ConsentRecord.user_id == user_id)
            .order_by(ConsentRecord.occurred_at.desc())
        )
        return list(rows.scalars().all())

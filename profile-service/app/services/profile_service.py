"""Profile logic: get-or-create + partial update."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.profile import Profile


class ProfileService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_or_create(self, user_id: uuid.UUID) -> Profile:
        row = (
            await self._db.execute(select(Profile).where(Profile.user_id == user_id))
        ).scalar_one_or_none()
        if row is None:
            row = Profile(user_id=user_id)
            self._db.add(row)
            await self._db.flush()
        return row

    async def update(self, user_id: uuid.UUID, changes: dict) -> Profile:
        profile = await self.get_or_create(user_id)
        for key, value in changes.items():
            if value is not None:
                setattr(profile, key, value)
        await self._db.flush()
        return profile

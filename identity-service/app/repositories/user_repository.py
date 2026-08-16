"""Data-access layer. Keeps SQL out of the service/domain code so storage can
evolve independently (backend rule: abstract storage behind domain models)."""
from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import Session, User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._db = session

    async def get_by_email(self, email: str) -> User | None:
        result = await self._db.execute(select(User).where(User.email == email.lower()))
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        return await self._db.get(User, user_id)

    async def add(self, user: User) -> User:
        self._db.add(user)
        await self._db.flush()
        return user


class SessionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._db = session

    async def add(self, row: Session) -> Session:
        self._db.add(row)
        await self._db.flush()
        return row

    async def get_active_by_hash(self, token_hash: str) -> Session | None:
        now = dt.datetime.now(tz=dt.UTC)
        result = await self._db.execute(
            select(Session).where(
                Session.refresh_token_hash == token_hash,
                Session.revoked_at.is_(None),
                Session.expires_at > now,
            )
        )
        return result.scalar_one_or_none()

    async def list_for_user(self, user_id: uuid.UUID) -> list[Session]:
        result = await self._db.execute(
            select(Session).where(Session.user_id == user_id).order_by(Session.created_at.desc())
        )
        return list(result.scalars().all())

    async def revoke(self, session_id: uuid.UUID) -> None:
        now = dt.datetime.now(tz=dt.UTC)
        await self._db.execute(
            update(Session)
            .where(Session.id == session_id, Session.revoked_at.is_(None))
            .values(revoked_at=now)
        )

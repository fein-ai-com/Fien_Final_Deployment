"""Fixtures: in-memory SQLite + client with a self-signed access token helper."""
from __future__ import annotations

import datetime as dt
import uuid
from collections.abc import AsyncIterator

import jwt
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.db.base import Base, get_session
from app.main import create_app
from app.models import consent as _consent  # noqa: F401

_settings = get_settings()


def make_token(*, user_id: str | None = None, roles: list[str] | None = None) -> str:
    now = dt.datetime.now(tz=dt.UTC)
    payload = {
        "sub": user_id or str(uuid.uuid4()),
        "roles": roles or ["user"],
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + dt.timedelta(minutes=15)).timestamp()),
    }
    return jwt.encode(payload, _settings.jwt_secret, algorithm=_settings.jwt_algorithm)


@pytest.fixture
def auth_header():
    def _make(roles: list[str] | None = None, user_id: str | None = None) -> dict[str, str]:
        return {"Authorization": f"Bearer {make_token(user_id=user_id, roles=roles)}"}

    return _make


@pytest_asyncio.fixture
async def client() -> AsyncIterator[AsyncClient]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async def _get_session() -> AsyncIterator[AsyncSession]:
        async with factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app = create_app()
    app.dependency_overrides[get_session] = _get_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    await engine.dispose()

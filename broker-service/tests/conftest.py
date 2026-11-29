"""Fixtures: in-memory SQLite + JWT auth header helper."""
from __future__ import annotations

import datetime as dt
import hashlib
import urllib.parse
import uuid
from collections.abc import AsyncIterator

import httpx
import jwt
from pydantic import SecretStr
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.db.base import Base, get_session
from app.main import create_app
from app.models import broker as _m  # noqa: F401
from app.services import kite

_settings = get_settings()


def make_token(*, user_id=None, roles=None) -> str:
    now = dt.datetime.now(tz=dt.UTC)
    payload = {"sub": user_id or str(uuid.uuid4()), "roles": roles or ["user"],
               "type": "access", "iat": int(now.timestamp()),
               "exp": int((now + dt.timedelta(minutes=15)).timestamp())}
    return jwt.encode(payload, _settings.jwt_secret, algorithm=_settings.jwt_algorithm)


TEST_KEY = "testkey123"
TEST_SECRET = "testsecret456"


class FakeKite:
    """In-process stand-in for api.kite.trade. Never touches the network."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []
        self.valid_tokens: set[str] = set()
        self.reject_login: str | None = None

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.calls.append((request.method, request.url.path))
        assert request.headers.get("X-Kite-Version") == "3"
        if request.method == "POST" and request.url.path == "/session/token":
            form = dict(urllib.parse.parse_qsl(request.content.decode()))
            expected = hashlib.sha256(f"{TEST_KEY}{form['request_token']}{TEST_SECRET}".encode()).hexdigest()
            if self.reject_login or form.get("checksum") != expected:
                return httpx.Response(403, json={"status": "error", "error_type": "TokenException",
                                                 "message": self.reject_login or "Invalid checksum"})
            token = f"acc_{form['request_token']}"
            self.valid_tokens.add(token)
            return httpx.Response(200, json={"status": "success", "data": {
                "user_id": "AB1234", "user_name": "Asha Rao", "access_token": token}})

        auth = request.headers.get("Authorization", "")
        token = auth.split(":", 1)[1] if auth.startswith(f"token {TEST_KEY}:") else None
        if token not in self.valid_tokens:
            return httpx.Response(403, json={"status": "error", "error_type": "TokenException",
                                             "message": "Incorrect `api_key` or `access_token`."})
        if request.method == "DELETE" and request.url.path == "/session/token":
            self.valid_tokens.discard(token)
            return httpx.Response(200, json={"status": "success", "data": True})
        data = {
            "/user/profile": {"user_id": "AB1234"},
            "/portfolio/holdings": [
                {"tradingsymbol": "INFY", "exchange": "NSE", "quantity": 5, "t1_quantity": 1,
                 "average_price": 1400.0, "last_price": 1500.0, "pnl": 600.0, "day_change_percentage": 1.2},
            ],
            "/user/margins": {"equity": {"net": 25000.5, "available": {"cash": 30000.0},
                                         "utilised": {"debits": 4999.5}}},
        }[request.url.path]
        return httpx.Response(200, json={"status": "success", "data": data})


@pytest.fixture(autouse=True)
def fake_kite(monkeypatch):
    """Configure test Kite credentials and route all Kite calls to FakeKite."""
    fake = FakeKite()
    monkeypatch.setattr(_settings, "kite_api_key", TEST_KEY)
    monkeypatch.setattr(_settings, "kite_api_secret", SecretStr(TEST_SECRET))
    monkeypatch.setattr(_settings, "token_encryption_key", None)
    monkeypatch.setattr(kite, "transport", httpx.MockTransport(fake.handler))
    return fake


@pytest.fixture
def auth_header():
    def _make(roles=None, user_id=None):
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
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    await engine.dispose()

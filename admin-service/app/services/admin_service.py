"""Admin ops logic: audit ingest/search with field masking, feature flags."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.admin import AuditEvent, FeatureFlag

# Metadata keys masked from non-compliance roles (admin_console_spec: masking).
_SENSITIVE_KEYS = {"pan", "aadhaar", "document", "account_number", "email", "phone"}


def mask_metadata(metadata: dict, *, roles: list[str]) -> dict:
    if "compliance" in roles or "admin" in roles:
        return metadata
    return {
        k: ("***masked***" if k.lower() in _SENSITIVE_KEYS else v)
        for k, v in metadata.items()
    }


class AdminService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def record(self, data: dict) -> AuditEvent:
        row = AuditEvent(**data)
        self._db.add(row)
        await self._db.flush()
        return row

    async def search(
        self, *, user_id: uuid.UUID | None, action: str | None, limit: int
    ) -> list[AuditEvent]:
        stmt = select(AuditEvent).order_by(AuditEvent.created_at.desc())
        if user_id:
            stmt = stmt.where(AuditEvent.user_id == user_id)
        if action:
            stmt = stmt.where(AuditEvent.action == action)
        return list((await self._db.execute(stmt.limit(limit))).scalars().all())

    async def timeline(self, user_id: uuid.UUID) -> list[AuditEvent]:
        return await self.search(user_id=user_id, action=None, limit=200)

    async def set_flag(self, key: str, enabled: bool, description: str) -> FeatureFlag:
        existing = (
            await self._db.execute(select(FeatureFlag).where(FeatureFlag.key == key))
        ).scalar_one_or_none()
        if existing:
            existing.enabled = enabled
            if description:
                existing.description = description
            return existing
        row = FeatureFlag(key=key, enabled=enabled, description=description)
        self._db.add(row)
        await self._db.flush()
        return row

    async def list_flags(self) -> list[FeatureFlag]:
        rows = await self._db.execute(select(FeatureFlag).order_by(FeatureFlag.key))
        return list(rows.scalars().all())

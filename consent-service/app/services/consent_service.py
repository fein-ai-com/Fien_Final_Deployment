"""Consent business logic: versioned policy publishing + grant/withdraw state.

Backend rule: emit audit events for consent. Logged here; wire to audit module.
"""
from __future__ import annotations

import datetime as dt
import logging
import uuid

from app.core.errors import PolicyNotFound
from app.models.consent import (
    ConsentAction,
    ConsentPolicy,
    ConsentRecord,
    Purpose,
)
from app.repositories.consent_repository import PolicyRepository, RecordRepository
from app.schemas.consent import ConsentStateOut

logger = logging.getLogger("consent.audit")


class ConsentService:
    def __init__(self, policies: PolicyRepository, records: RecordRepository) -> None:
        self._policies = policies
        self._records = records

    async def publish_policy(
        self, *, purpose: Purpose, text: str, required: bool
    ) -> ConsentPolicy:
        """Publish a new version and make it the single active one for the purpose."""
        next_version = await self._policies.max_version(purpose) + 1
        await self._policies.deactivate_all(purpose)
        policy = ConsentPolicy(
            purpose=purpose, version=next_version, text=text, required=required, is_active=True
        )
        await self._policies.add(policy)
        logger.info("audit.policy_published", extra={"purpose": purpose, "version": next_version})
        return policy

    async def record_decision(
        self,
        *,
        user_id: uuid.UUID,
        purpose: Purpose,
        action: ConsentAction,
        source: str | None,
        ip: str | None,
    ) -> ConsentRecord:
        active = await self._policies.active_for(purpose)
        if active is None:
            raise PolicyNotFound()
        record = ConsentRecord(
            user_id=user_id,
            purpose=purpose,
            policy_version=active.version,
            action=action,
            occurred_at=dt.datetime.now(tz=dt.UTC),
            source=source,
            ip_address=ip,
        )
        await self._records.add(record)
        logger.info(
            "audit.consent_recorded",
            extra={"user_id": str(user_id), "purpose": purpose, "action": action},
        )
        return record

    async def state_for(self, user_id: uuid.UUID) -> list[ConsentStateOut]:
        latest = await self._records.latest_per_purpose(user_id)
        out: list[ConsentStateOut] = []
        for purpose in Purpose:
            active = await self._policies.active_for(purpose)
            latest_version = active.version if active else None
            rec = latest.get(purpose)
            granted = rec is not None and rec.action == ConsentAction.granted
            out.append(
                ConsentStateOut(
                    purpose=purpose,
                    granted=granted,
                    policy_version=rec.policy_version if rec else None,
                    latest_available_version=latest_version,
                    up_to_date=granted and rec.policy_version == latest_version,
                    updated_at=rec.occurred_at if rec else None,
                )
            )
        return out

    async def has_active_consent(self, *, user_id: uuid.UUID, purpose: Purpose) -> bool:
        latest = await self._records.latest_per_purpose(user_id)
        rec = latest.get(purpose)
        return rec is not None and rec.action == ConsentAction.granted

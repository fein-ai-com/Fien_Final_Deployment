"""Onboarding state-machine logic."""
from __future__ import annotations

import logging
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import BadRequest, Conflict
from app.models.onboarding import STEP_ORDER, KycStatus, Onboarding, Step

logger = logging.getLogger("onboarding.audit")


class OnboardingService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_or_create(self, user_id: uuid.UUID) -> Onboarding:
        row = (
            await self._db.execute(select(Onboarding).where(Onboarding.user_id == user_id))
        ).scalar_one_or_none()
        if row is None:
            row = Onboarding(user_id=user_id)
            self._db.add(row)
            await self._db.flush()
        return row

    async def advance(self, user_id: uuid.UUID) -> Onboarding:
        row = await self.get_or_create(user_id)
        idx = STEP_ORDER.index(row.current_step)
        if row.current_step == Step.completed:
            raise Conflict("ONBOARDING_COMPLETE", "Onboarding is already complete.")
        # Gate: cannot pass the kyc step until KYC is verified.
        if row.current_step == Step.kyc and row.kyc_status != KycStatus.verified:
            raise BadRequest(
                "ONBOARDING_KYC_NOT_VERIFIED",
                "KYC must be verified before advancing past the KYC step.",
                {"kyc_status": row.kyc_status},
            )
        row.current_step = STEP_ORDER[idx + 1]
        logger.info(
            "audit.onboarding_advanced",
            extra={"user_id": str(user_id), "step": row.current_step},
        )
        return row

    async def submit_kyc(self, user_id: uuid.UUID, reference: str) -> Onboarding:
        row = await self.get_or_create(user_id)
        if row.kyc_status == KycStatus.verified:
            raise Conflict("ONBOARDING_KYC_VERIFIED", "KYC is already verified.")
        row.kyc_status = KycStatus.pending
        row.kyc_reference = reference
        logger.info("audit.kyc_submitted", extra={"user_id": str(user_id)})
        return row

    async def set_kyc_status(self, user_id: uuid.UUID, status: KycStatus) -> Onboarding:
        row = await self.get_or_create(user_id)
        row.kyc_status = status
        logger.info(
            "audit.kyc_decision", extra={"user_id": str(user_id), "status": status}
        )
        return row

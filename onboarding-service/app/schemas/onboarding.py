"""Onboarding contracts."""
from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict

from app.models.onboarding import KycStatus, Step


class OnboardingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: uuid.UUID
    current_step: Step
    kyc_status: KycStatus
    kyc_reference: str | None


class KycSubmit(BaseModel):
    reference: str  # opaque provider reference; no raw documents stored


class KycDecision(BaseModel):
    status: KycStatus

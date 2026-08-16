"""Onboarding state machine. Steps and KYC lifecycle per kyc_trading_account_spec."""
from __future__ import annotations

import enum
import uuid

from sqlalchemy import Enum, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Step(enum.StrEnum):
    profile = "profile"
    consent_check = "consent_check"
    kyc = "kyc"
    broker_link = "broker_link"
    funds = "funds"
    completed = "completed"


# Forward order used to validate single-step advancement.
STEP_ORDER = list(Step)


class KycStatus(enum.StrEnum):
    not_started = "not_started"
    pending = "pending"
    verified = "verified"
    rejected = "rejected"
    needs_support = "needs_support"


class Onboarding(Base):
    __tablename__ = "onboarding"
    __table_args__ = (UniqueConstraint("user_id", name="uq_onboarding_user"),)

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    current_step: Mapped[Step] = mapped_column(
        Enum(Step, name="onboarding_step"), default=Step.profile
    )
    kyc_status: Mapped[KycStatus] = mapped_column(
        Enum(KycStatus, name="kyc_status"), default=KycStatus.not_started
    )
    kyc_reference: Mapped[str | None] = mapped_column(String(100), nullable=True)

"""Profile & preferences models (F03). Risk profile, goals, comms preferences."""
from __future__ import annotations

import enum
import uuid

from sqlalchemy import JSON, Enum, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class RiskProfile(enum.StrEnum):
    conservative = "conservative"
    moderate = "moderate"
    aggressive = "aggressive"


DEFAULT_COMMS = {"email": True, "push": True, "marketing": False}


class Profile(Base):
    __tablename__ = "profiles"
    __table_args__ = (UniqueConstraint("user_id", name="uq_profile_user"),)

    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    display_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    risk_profile: Mapped[RiskProfile] = mapped_column(
        Enum(RiskProfile, name="risk_profile"), default=RiskProfile.moderate
    )
    base_currency: Mapped[str] = mapped_column(String(3), default="INR")
    goals: Mapped[list] = mapped_column(JSON, default=list)
    communication_prefs: Mapped[dict] = mapped_column(JSON, default=lambda: dict(DEFAULT_COMMS))

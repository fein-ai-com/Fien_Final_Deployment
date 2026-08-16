"""Profile contracts."""
from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.models.profile import RiskProfile


class Goal(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    target_amount: float = Field(gt=0)
    horizon_months: int = Field(gt=0, le=600)


class CommsPrefs(BaseModel):
    email: bool = True
    push: bool = True
    marketing: bool = False


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, max_length=120)
    risk_profile: RiskProfile | None = None
    base_currency: str | None = Field(default=None, min_length=3, max_length=3)
    goals: list[Goal] | None = None
    communication_prefs: CommsPrefs | None = None


class ProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: uuid.UUID
    display_name: str | None
    risk_profile: RiskProfile
    base_currency: str
    goals: list
    communication_prefs: dict

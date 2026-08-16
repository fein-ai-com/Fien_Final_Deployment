"""Brain contracts."""
from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.models.brain import MemoryKind

DISCLAIMER = "Educational estimate based on your assumptions — not a guarantee."


class MemoryIn(BaseModel):
    kind: MemoryKind
    text: str = Field(min_length=1, max_length=1000)
    tag: str | None = None


class MemoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    kind: MemoryKind
    text: str
    tag: str | None
    user_visible: bool


class ProfileOut(BaseModel):
    patterns: list[str]
    note: str


class SimulateIn(BaseModel):
    amount: float = Field(gt=0)
    annual_return_pct: float = Field(ge=0, le=100, default=10)
    debt_interest_pct: float = Field(ge=0, le=100, default=12)
    horizon_years: int = Field(gt=0, le=50, default=10)


class SimulateOut(BaseModel):
    invest_future_value: float
    repay_interest_saved: float
    recommendation: str
    assumptions: dict
    disclaimer: str = DISCLAIMER


class StressIn(BaseModel):
    monthly_expenses: float = Field(gt=0)
    liquid_savings: float = Field(ge=0)
    scenario: str = Field(default="income_loss")


class StressOut(BaseModel):
    scenario: str
    months_survivable: float
    severity: str
    action_plan: list[str]
    disclaimer: str = DISCLAIMER

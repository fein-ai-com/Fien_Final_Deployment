"""Health contracts."""
from __future__ import annotations

import datetime as dt
import uuid

from pydantic import BaseModel, ConfigDict, Field


class HealthInputs(BaseModel):
    """All values self-reported by the user."""

    monthly_income: float = Field(ge=0)
    monthly_expenses: float = Field(ge=0)
    total_debt: float = Field(ge=0, default=0)
    monthly_debt_payment: float = Field(ge=0, default=0)
    savings: float = Field(ge=0, default=0)
    emergency_fund: float = Field(ge=0, default=0)
    has_insurance: bool = False
    dependents: int = Field(ge=0, default=0)
    goal_amount: float = Field(ge=0, default=0)
    goal_horizon_months: int = Field(ge=0, default=0)


class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    score: int
    band: str
    dimensions: dict
    top_risks: list
    actions: list
    report_version: str
    inputs_self_reported: bool = True
    recalculated_at: dt.datetime = Field(validation_alias="updated_at")

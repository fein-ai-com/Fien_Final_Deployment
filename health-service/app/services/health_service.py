"""Deterministic financial-health scoring across the spec's dimensions."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.health import HealthReport


def _clamp(v: float, lo: float = 0, hi: float = 100) -> float:
    return max(lo, min(hi, v))


def score_inputs(i: dict) -> dict:
    income = max(i["monthly_income"], 1.0)
    expenses = i["monthly_expenses"]

    # Cashflow: savings rate (income - expenses) / income.
    savings_rate = (income - expenses) / income
    cashflow = _clamp(savings_rate * 250)  # 40% rate → 100

    # Emergency readiness: months of expenses covered (target 6).
    months_covered = i["emergency_fund"] / max(expenses, 1.0)
    emergency = _clamp((months_covered / 6) * 100)

    # Debt burden: debt-to-income on monthly payment (target < 0.36).
    dti = i["monthly_debt_payment"] / income
    debt = _clamp(100 - (dti / 0.36) * 100)

    # Protection: insurance presence weighted by dependents.
    if i["has_insurance"]:
        protection = 100.0
    else:
        protection = 40.0 if i["dependents"] == 0 else 10.0

    # Goal readiness: savings vs required monthly contribution.
    if i["goal_amount"] > 0 and i["goal_horizon_months"] > 0:
        required = i["goal_amount"] / i["goal_horizon_months"]
        capacity = income - expenses
        goal = _clamp((capacity / max(required, 1.0)) * 100)
    else:
        goal = 50.0  # neutral when no goal set

    dims = {
        "cashflow": round(cashflow),
        "emergency_readiness": round(emergency),
        "debt_burden": round(debt),
        "protection": round(protection),
        "goal_readiness": round(goal),
    }
    # Weighted overall.
    weights = {"cashflow": 0.25, "emergency_readiness": 0.25, "debt_burden": 0.2,
               "protection": 0.15, "goal_readiness": 0.15}
    score = round(sum(dims[k] * w for k, w in weights.items()))

    band = ("excellent" if score >= 80 else "good" if score >= 60
            else "fair" if score >= 40 else "needs_attention")

    risks, actions = [], []
    if dims["emergency_readiness"] < 50:
        risks.append("Emergency fund below 3 months of expenses.")
        actions.append("Build an emergency fund covering 6 months of expenses.")
    if dims["debt_burden"] < 50:
        risks.append("High debt-to-income ratio.")
        actions.append("Prioritize paying down high-interest debt.")
    if dims["cashflow"] < 50:
        risks.append("Low monthly savings rate.")
        actions.append("Increase savings rate toward 20% of income.")
    if dims["protection"] < 50:
        risks.append("Insufficient insurance protection for dependents.")
        actions.append("Review term and health insurance coverage.")
    return {"dimensions": dims, "score": score, "band": band,
            "top_risks": risks[:3], "actions": actions[:3]}


class HealthService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def assess(self, user_id: uuid.UUID, inputs: dict) -> HealthReport:
        result = score_inputs(inputs)
        report = HealthReport(
            user_id=user_id, inputs=inputs, dimensions=result["dimensions"],
            score=result["score"], band=result["band"],
            top_risks=result["top_risks"], actions=result["actions"],
        )
        self._db.add(report)
        await self._db.flush()
        return report

    async def latest(self, user_id: uuid.UUID) -> HealthReport | None:
        rows = await self._db.execute(
            select(HealthReport).where(HealthReport.user_id == user_id)
            .order_by(HealthReport.created_at.desc()).limit(1)
        )
        return rows.scalar_one_or_none()

    async def history(self, user_id: uuid.UUID) -> list[HealthReport]:
        rows = await self._db.execute(
            select(HealthReport).where(HealthReport.user_id == user_id)
            .order_by(HealthReport.created_at.desc())
        )
        return list(rows.scalars().all())

"""Financial brain logic: memory store, derived behavioral profile, simulations."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFound
from app.models.brain import Memory


class BrainService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def add_memory(self, user_id: uuid.UUID, data: dict) -> Memory:
        row = Memory(user_id=user_id, **data)
        self._db.add(row)
        await self._db.flush()
        return row

    async def list_memories(self, user_id: uuid.UUID) -> list[Memory]:
        rows = await self._db.execute(
            select(Memory).where(Memory.user_id == user_id, Memory.user_visible.is_(True))
            .order_by(Memory.created_at.desc())
        )
        return list(rows.scalars().all())

    async def delete_memory(self, user_id: uuid.UUID, memory_id: uuid.UUID) -> None:
        row = await self._db.get(Memory, memory_id)
        if row is None or row.user_id != user_id:
            raise NotFound("MEMORY_NOT_FOUND", "Memory not found.")
        await self._db.delete(row)

    async def profile(self, user_id: uuid.UUID) -> dict:
        """Derive non-judgmental behavioral patterns from tagged memories."""
        rows = await self._db.execute(
            select(Memory.tag).where(Memory.user_id == user_id, Memory.tag.is_not(None))
        )
        counts: dict[str, int] = {}
        for (tag,) in rows.all():
            counts[tag] = counts.get(tag, 0) + 1
        # A pattern is surfaced only with repeated signal (avoid over-diagnosis).
        patterns = sorted([t for t, c in counts.items() if c >= 2])
        note = (
            "Observed tendencies are reflections to discuss, not diagnoses."
            if patterns
            else "Not enough history yet to surface behavioral patterns."
        )
        return {"patterns": patterns, "note": note}

    @staticmethod
    def simulate(data: dict) -> dict:
        amount = data["amount"]
        r = data["annual_return_pct"] / 100
        d = data["debt_interest_pct"] / 100
        years = data["horizon_years"]
        invest_fv = amount * ((1 + r) ** years)
        # Simple interest saved by repaying debt now instead of carrying it.
        interest_saved = amount * d * years
        rec = (
            "Repaying debt likely wins when its interest exceeds expected returns."
            if d > r
            else "Investing may win when expected returns exceed debt interest, but "
            "consider risk and liquidity."
        )
        return {
            "invest_future_value": round(invest_fv, 2),
            "repay_interest_saved": round(interest_saved, 2),
            "recommendation": rec,
            "assumptions": {
                "annual_return_pct": data["annual_return_pct"],
                "debt_interest_pct": data["debt_interest_pct"],
                "horizon_years": years,
                "model": "deterministic; compounding returns vs simple interest saved",
            },
        }

    @staticmethod
    def stress_test(data: dict) -> dict:
        months = data["liquid_savings"] / data["monthly_expenses"]
        severity = "high" if months < 3 else "moderate" if months < 6 else "low"
        plan = ["Map essential vs discretionary expenses."]
        if months < 6:
            plan.append("Aim to extend liquid savings toward 6 months of expenses.")
        if months < 3:
            plan.append("Identify quick income sources and pause non-essential spending.")
        return {
            "scenario": data["scenario"],
            "months_survivable": round(months, 1),
            "severity": severity,
            "action_plan": plan,
        }

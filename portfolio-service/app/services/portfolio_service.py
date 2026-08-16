"""Portfolio computation: positions, unrealized P/L, allocation by sector."""
from __future__ import annotations

import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.portfolio import Holding


def _position(h: Holding) -> dict:
    qty = h.quantity
    last = Decimal(str(h.last_price))
    cost = Decimal(str(h.avg_cost))
    current_value = last * qty
    cost_basis = cost * qty
    return {
        "symbol": h.symbol, "sector": h.sector, "quantity": qty,
        "avg_cost": float(cost), "last_price": float(last),
        "price_source": h.price_source, "price_as_of": h.price_as_of,
        "current_value": float(current_value), "cost_basis": float(cost_basis),
        "unrealized_pl": float(current_value - cost_basis),
    }


class PortfolioService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def sync_holding(self, data: dict) -> Holding:
        existing = (
            await self._db.execute(
                select(Holding).where(
                    Holding.user_id == data["user_id"], Holding.symbol == data["symbol"]
                )
            )
        ).scalar_one_or_none()
        if existing:
            for k, v in data.items():
                setattr(existing, k, v)
            return existing
        row = Holding(**data)
        self._db.add(row)
        await self._db.flush()
        return row

    async def _holdings(self, user_id: uuid.UUID) -> list[Holding]:
        rows = await self._db.execute(
            select(Holding).where(Holding.user_id == user_id, Holding.quantity > 0)
        )
        return list(rows.scalars().all())

    async def positions(self, user_id: uuid.UUID) -> list[dict]:
        return [_position(h) for h in await self._holdings(user_id)]

    async def summary(self, user_id: uuid.UUID) -> dict:
        positions = await self.positions(user_id)
        total_value = sum(Decimal(str(p["current_value"])) for p in positions)
        total_cost = sum(Decimal(str(p["cost_basis"])) for p in positions)

        by_sector: dict[str, Decimal] = {}
        for p in positions:
            by_sector[p["sector"]] = by_sector.get(p["sector"], Decimal("0")) + Decimal(
                str(p["current_value"])
            )
        allocation = [
            {
                "sector": sector,
                "value": float(value),
                "weight": float(value / total_value) if total_value else 0.0,
            }
            for sector, value in sorted(by_sector.items(), key=lambda kv: kv[1], reverse=True)
        ]
        return {
            "total_value": float(total_value),
            "total_cost": float(total_cost),
            "total_unrealized_pl": float(total_value - total_cost),
            "allocation": allocation,
        }

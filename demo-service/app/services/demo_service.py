"""Demo trading logic: instant fills against simulated cash + holdings."""
from __future__ import annotations

import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import BadRequest
from app.models.demo import START_CASH, DemoAccount, DemoHolding, DemoOrder, Side


class DemoService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_account(self, user_id: uuid.UUID) -> DemoAccount:
        acct = (
            await self._db.execute(select(DemoAccount).where(DemoAccount.user_id == user_id))
        ).scalar_one_or_none()
        if acct is None:
            acct = DemoAccount(user_id=user_id, cash_balance=START_CASH, starting_cash=START_CASH)
            self._db.add(acct)
            await self._db.flush()
        return acct

    async def holdings(self, user_id: uuid.UUID) -> list[DemoHolding]:
        rows = await self._db.execute(
            select(DemoHolding).where(DemoHolding.user_id == user_id, DemoHolding.quantity > 0)
        )
        return list(rows.scalars().all())

    async def _holding(self, user_id: uuid.UUID, symbol: str) -> DemoHolding | None:
        return (
            await self._db.execute(
                select(DemoHolding).where(
                    DemoHolding.user_id == user_id, DemoHolding.symbol == symbol
                )
            )
        ).scalar_one_or_none()

    async def place_order(
        self, user_id: uuid.UUID, *, symbol: str, side: Side, quantity: int, price: float
    ) -> DemoOrder:
        acct = await self.get_account(user_id)
        cost = Decimal(str(price)) * quantity
        holding = await self._holding(user_id, symbol)

        if side == Side.buy:
            if Decimal(str(acct.cash_balance)) < cost:
                raise BadRequest("DEMO_INSUFFICIENT_CASH", "Not enough demo cash for this order.")
            acct.cash_balance = Decimal(str(acct.cash_balance)) - cost
            if holding is None:
                holding = DemoHolding(user_id=user_id, symbol=symbol, quantity=0, avg_price=0)
                self._db.add(holding)
                await self._db.flush()
            new_qty = holding.quantity + quantity
            # Weighted-average cost basis.
            prev_cost = Decimal(str(holding.avg_price)) * holding.quantity
            holding.avg_price = (prev_cost + cost) / new_qty
            holding.quantity = new_qty
        else:  # sell
            if holding is None or holding.quantity < quantity:
                raise BadRequest("DEMO_INSUFFICIENT_HOLDING", "Not enough quantity to sell.")
            holding.quantity -= quantity
            acct.cash_balance = Decimal(str(acct.cash_balance)) + cost

        order = DemoOrder(
            user_id=user_id, symbol=symbol, side=side, quantity=quantity,
            price=price, status="filled",
        )
        self._db.add(order)
        await self._db.flush()
        return order

    async def reset(self, user_id: uuid.UUID) -> DemoAccount:
        acct = await self.get_account(user_id)
        for h in await self.holdings(user_id):
            await self._db.delete(h)
        acct.cash_balance = START_CASH
        acct.starting_cash = START_CASH
        return acct

    async def top_up(self, user_id: uuid.UUID, amount: float) -> DemoAccount:
        acct = await self.get_account(user_id)
        acct.cash_balance = Decimal(str(acct.cash_balance)) + Decimal(str(amount))
        return acct

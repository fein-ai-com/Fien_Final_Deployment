"""Trading logic: pre-trade risk/readiness, idempotent submit, cancel.

Readiness checks are stubbed for the prototype (real impl calls onboarding/funds
services). Broker submission is simulated; raw refs stored separately.
"""
from __future__ import annotations

import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import Conflict, NotFound
from app.models.trading import Order, OrderStatus, Side

CHARGE_RATE = Decimal("0.0015")  # brokerage+taxes approximation
MAX_ORDER_VALUE = Decimal("1000000")  # ₹10L per-order risk cap


class TradingService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    def _readiness(self, *, symbol: str, quantity: int, price: float) -> list[str]:
        """Returns blocking reasons (empty = passes). Stub for prototype."""
        reasons: list[str] = []
        value = Decimal(str(price)) * quantity
        if value > MAX_ORDER_VALUE:
            reasons.append("Order value exceeds the per-order risk limit.")
        if not symbol.isalnum():
            reasons.append("Unknown or invalid instrument.")
        return reasons

    def preview(self, *, symbol: str, side: Side, quantity: int, price: float) -> dict:
        value = Decimal(str(price)) * quantity
        charges = (value * CHARGE_RATE).quantize(Decimal("0.01"))
        reasons = self._readiness(symbol=symbol, quantity=quantity, price=price)
        return {
            "symbol": symbol, "side": side, "quantity": quantity, "limit_price": price,
            "estimated_value": float(value), "estimated_charges": float(charges),
            "warnings": reasons, "passed": not reasons,
        }

    async def submit(
        self,
        user_id: uuid.UUID,
        *,
        idempotency_key: str,
        symbol: str,
        side: Side,
        quantity: int,
        price: float,
    ) -> Order:
        # Idempotency: same key returns the original order, no double-submit.
        existing = (
            await self._db.execute(
                select(Order).where(
                    Order.user_id == user_id, Order.idempotency_key == idempotency_key
                )
            )
        ).scalar_one_or_none()
        if existing:
            return existing

        reasons = self._readiness(symbol=symbol, quantity=quantity, price=price)
        order = Order(
            user_id=user_id, idempotency_key=idempotency_key, symbol=symbol, side=side,
            quantity=quantity, limit_price=price,
        )
        if reasons:
            order.status = OrderStatus.rejected
            order.reject_reason = "; ".join(reasons)
        else:
            # Simulated broker submission.
            order.status = OrderStatus.open
            order.broker_reference = f"BRK-{idempotency_key[:12]}"
        self._db.add(order)
        await self._db.flush()
        return order

    async def get(self, user_id: uuid.UUID, order_id: uuid.UUID) -> Order:
        order = await self._db.get(Order, order_id)
        if order is None or order.user_id != user_id:
            raise NotFound("ORDER_NOT_FOUND", "Order not found.")
        return order

    async def list_orders(self, user_id: uuid.UUID) -> list[Order]:
        rows = await self._db.execute(
            select(Order).where(Order.user_id == user_id).order_by(Order.created_at.desc())
        )
        return list(rows.scalars().all())

    async def cancel(self, user_id: uuid.UUID, order_id: uuid.UUID) -> Order:
        order = await self.get(user_id, order_id)
        cancellable = (OrderStatus.open, OrderStatus.submitted, OrderStatus.partially_filled)
        if order.status not in cancellable:
            raise Conflict(
                "ORDER_NOT_CANCELLABLE", f"Order in '{order.status}' cannot be cancelled."
            )
        order.status = OrderStatus.cancelled
        return order

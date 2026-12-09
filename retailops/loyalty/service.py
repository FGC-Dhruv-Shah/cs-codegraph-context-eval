"""Awards points for purchases and redeems them for order discounts."""
from __future__ import annotations

import logging

from retailops.loyalty.models import (
    LedgerEntryType,
    points_earned_for_purchase,
    redemption_value_cents,
)
from retailops.loyalty.repository import LoyaltyRepository

logger = logging.getLogger("retailops.loyalty.service")


class InsufficientPointsError(Exception):
    pass


class LoyaltyService:
    def __init__(self, loyalty: LoyaltyRepository) -> None:
        self._loyalty = loyalty

    def award_points_for_order(self, customer_id: int, total_cents: int, order_id: int) -> int:
        points = points_earned_for_purchase(total_cents)
        if points > 0:
            self._loyalty.insert_entry(
                customer_id, LedgerEntryType.EARNED, points, note=f"order {order_id}"
            )
            logger.info(
                "loyalty points awarded",
                extra={"customer_id": customer_id, "points": points, "order_id": order_id},
            )
        return points

    def redeem_points(self, customer_id: int, points: int) -> int:
        """Redeems `points` for a discount, in cents, applied to a future
        order. Raises InsufficientPointsError if the customer's balance
        can't cover the redemption."""
        balance = self._loyalty.balance_for_customer(customer_id)
        if points > balance:
            raise InsufficientPointsError(
                f"Customer {customer_id} has {balance} points, requested {points}"
            )
        self._loyalty.insert_entry(customer_id, LedgerEntryType.REDEEMED, -points)
        return redemption_value_cents(points)

    def get_balance(self, customer_id: int) -> int:
        return self._loyalty.balance_for_customer(customer_id)

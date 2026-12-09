"""Prices a cart: subtotal, tier discount, promo discount, and final total."""
from __future__ import annotations

import logging

from retailops.db.customer_repository import CustomerRepository
from retailops.db.product_repository import ProductRepository
from retailops.services.discount_engine import apply_discount_stack

logger = logging.getLogger("retailops.services.pricing")


class InvalidDiscountError(Exception):
    """Raised when the requested combination of discounts cannot be applied."""


class PricingService:
    def __init__(self, products: ProductRepository, customers: CustomerRepository) -> None:
        self._products = products
        self._customers = customers

    def price_cart(
        self, customer_id: int, items: list[tuple[int, int]], promo_percent: int = 0
    ) -> dict:
        """`items` is a list of (product_id, quantity) pairs.

        Returns a dict with subtotal_cents, discount_cents and total_cents.
        Raises InvalidDiscountError if the customer's tier discount combined
        with `promo_percent` would exceed the allowed maximum -- the caller
        (OrderService) must not place the order in that case.
        """
        customer = self._customers.get_by_id(customer_id)
        if customer is None:
            raise ValueError(f"Unknown customer {customer_id}")

        subtotal_cents = 0
        for product_id, quantity in items:
            product = self._products.get_by_id(product_id)
            if product is None:
                raise ValueError(f"Unknown product {product_id}")
            subtotal_cents += product.unit_price_cents * quantity

        tier_percent = customer.tier_discount_percent()
        try:
            discount_cents = apply_discount_stack(subtotal_cents, [tier_percent, promo_percent])
        except ValueError as exc:
            # The combined discount is invalid -- this order cannot be priced
            # as requested, so it must be rejected rather than placed with an
            # unclear or silently-wrong total.
            logger.warning(
                "rejecting cart: invalid discount combination",
                extra={"customer_id": customer_id, "tier_percent": tier_percent,
                       "promo_percent": promo_percent},
            )
            raise InvalidDiscountError(str(exc)) from exc

        return {
            "subtotal_cents": subtotal_cents,
            "discount_cents": discount_cents,
            "total_cents": subtotal_cents - discount_cents,
        }

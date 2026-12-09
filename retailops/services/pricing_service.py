"""Prices a cart: subtotal, tier discount, promo discount, and final total."""
from __future__ import annotations

import logging
from dataclasses import dataclass

from retailops.db.customer_repository import CustomerRepository
from retailops.db.product_repository import ProductRepository
from retailops.services.discount_engine import (
    NamedDiscount,
    apply_named_discount_stack,
    largest_single_discount,
)

logger = logging.getLogger("retailops.services.pricing")


class InvalidDiscountError(Exception):
    """Raised when the requested combination of discounts cannot be applied."""


@dataclass(frozen=True)
class CartLinePricing:
    product_id: int
    quantity: int
    unit_price_cents: int
    is_discountable: bool

    def line_subtotal_cents(self) -> int:
        return self.unit_price_cents * self.quantity


class PricingService:
    def __init__(self, products: ProductRepository, customers: CustomerRepository) -> None:
        self._products = products
        self._customers = customers

    def price_cart(
        self, customer_id: int, items: list[tuple[int, int]], promo_percent: int = 0
    ) -> dict:
        """`items` is a list of (product_id, quantity) pairs.

        Returns a dict with subtotal_cents, discount_cents, total_cents,
        receipt_lines, and excluded_from_discount_cents (clearance/gift-card
        lines that never participate in promotions).
        """
        customer = self._customers.get_by_id(customer_id)
        if customer is None:
            raise ValueError(f"Unknown customer {customer_id}")

        lines = self._resolve_lines(items)
        discountable_subtotal_cents, excluded_cents = self._split_discountable_subtotal(lines)

        tier_percent = customer.tier_discount_percent()
        discounts = [
            NamedDiscount(name="Loyalty tier discount", percent=tier_percent),
            NamedDiscount(name="Promo code", percent=promo_percent),
        ]
        breakdown = apply_named_discount_stack(discountable_subtotal_cents, discounts)
        top_discount = largest_single_discount(discounts)

        subtotal_cents = discountable_subtotal_cents + excluded_cents
        return {
            "subtotal_cents": subtotal_cents,
            "discount_cents": breakdown.discount_cents,
            "total_cents": subtotal_cents - breakdown.discount_cents,
            "receipt_lines": breakdown.as_receipt_lines(),
            "excluded_from_discount_cents": excluded_cents,
            "top_discount_name": top_discount.name if top_discount else None,
        }

    def _resolve_lines(self, items: list[tuple[int, int]]) -> list[CartLinePricing]:
        lines = []
        for product_id, quantity in items:
            product = self._products.get_by_id(product_id)
            if product is None:
                raise ValueError(f"Unknown product {product_id}")
            lines.append(
                CartLinePricing(
                    product_id=product_id, quantity=quantity,
                    unit_price_cents=product.unit_price_cents,
                    is_discountable=product.is_discountable(),
                )
            )
        return lines

    @staticmethod
    def _split_discountable_subtotal(lines: list[CartLinePricing]) -> tuple[int, int]:
        discountable_cents = 0
        excluded_cents = 0
        for line in lines:
            if line.is_discountable:
                discountable_cents += line.line_subtotal_cents()
            else:
                excluded_cents += line.line_subtotal_cents()
        return discountable_cents, excluded_cents

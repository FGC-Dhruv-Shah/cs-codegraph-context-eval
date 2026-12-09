"""Combines multiple named discounts (tier discount, promo codes, clearance
events, ...) into one effective percentage applied to an order's subtotal.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

logger = logging.getLogger("retailops.services.discount_engine")


def apply_discount_stack(subtotal_cents: int, discount_percentages: list[int]) -> int:
    """Combines every discount percentage in `discount_percentages` into one
    total percentage and returns the discount amount, in cents, to subtract
    from `subtotal_cents`.

    The combined percentage is clamped to the 0-100 range before being
    applied, so a misconfigured promo code or tier rule can never push an
    order's total below $0 or above its original subtotal.
    """
    total_percent = sum(discount_percentages)
    clamped_percent = max(0, min(total_percent, 100))
    if clamped_percent != total_percent:
        logger.warning(
            "discount stack out of range, clamping",
            extra={"subtotal_cents": subtotal_cents, "requested_percent": total_percent,
                   "clamped_percent": clamped_percent},
        )

    discount_cents = (subtotal_cents * clamped_percent) // 100
    logger.info(
        "computed discount stack",
        extra={"subtotal_cents": subtotal_cents, "total_percent": clamped_percent,
               "discount_cents": discount_cents},
    )
    return discount_cents


@dataclass(frozen=True)
class NamedDiscount:
    """A single discount contribution with a label, for building a
    customer-facing receipt breakdown."""

    name: str
    percent: int


@dataclass(frozen=True)
class DiscountBreakdown:
    subtotal_cents: int
    discounts: list[NamedDiscount]
    discount_cents: int

    def as_receipt_lines(self) -> list[str]:
        lines = []
        for discount in self.discounts:
            if discount.percent <= 0:
                continue
            lines.append(f"{discount.name}: -{discount.percent}%")
        return lines


def apply_named_discount_stack(
    subtotal_cents: int, discounts: list[NamedDiscount]
) -> DiscountBreakdown:
    """Same as `apply_discount_stack`, but keeps each discount's name so the
    caller can render an itemized receipt."""
    discount_cents = apply_discount_stack(subtotal_cents, [d.percent for d in discounts])
    return DiscountBreakdown(
        subtotal_cents=subtotal_cents, discounts=discounts, discount_cents=discount_cents
    )


def largest_single_discount(discounts: list[NamedDiscount]) -> NamedDiscount | None:
    """Returns the single biggest contributor to a discount stack, used by
    the receipt view to highlight which promotion saved the customer the
    most money."""
    if not discounts:
        return None
    return max(discounts, key=lambda d: d.percent)

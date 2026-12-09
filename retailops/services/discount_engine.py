"""Combines multiple named discounts (tier discount, promo codes, clearance
events, ...) into one effective percentage applied to an order's subtotal.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("retailops.services.discount_engine")


def apply_discount_stack(subtotal_cents: int, discount_percentages: list[int]) -> int:
    """Combines every discount percentage in `discount_percentages` into one
    total percentage and returns the discount amount, in cents, to subtract
    from `subtotal_cents`.

    Raises ValueError if the combined percentage would exceed 100 -- an
    order can never cost less than $0, and a combined total over 100% means
    a promo code or tier rule was misconfigured upstream. Callers are
    expected to treat this as a hard validation failure and reject the
    order rather than silently continue.
    """
    total_percent = sum(discount_percentages)
    if total_percent > 100:
        raise ValueError(
            f"Combined discount of {total_percent}% exceeds the maximum of 100%"
        )
    if total_percent < 0:
        raise ValueError(f"Combined discount of {total_percent}% cannot be negative")

    discount_cents = (subtotal_cents * total_percent) // 100
    logger.info(
        "computed discount stack",
        extra={"subtotal_cents": subtotal_cents, "total_percent": total_percent,
               "discount_cents": discount_cents},
    )
    return discount_cents

"""Validates promo codes and folds them into the discount stack."""
from __future__ import annotations

import logging
from datetime import datetime

from retailops.promotions.repository import PromoCodeRepository
from retailops.services.discount_engine import apply_discount_stack

logger = logging.getLogger("retailops.promotions.service")


class InvalidPromoCodeError(Exception):
    pass


class PromotionService:
    def __init__(self, promo_codes: PromoCodeRepository) -> None:
        self._promo_codes = promo_codes

    def validate_and_redeem(self, code: str, now: datetime | None = None) -> int:
        """Validates `code` and marks one redemption against it. Returns
        the discount percentage to fold into the order's discount stack.
        Raises InvalidPromoCodeError if the code is unknown, expired, or
        exhausted."""
        now = now or datetime.utcnow()
        promo = self._promo_codes.get_by_code(code)
        if promo is None:
            raise InvalidPromoCodeError(f"Unknown promo code: {code}")
        if not promo.is_redeemable(now):
            raise InvalidPromoCodeError(f"Promo code {code} is expired or exhausted")

        self._promo_codes.increment_redemption_count(code)
        logger.info("promo code redeemed", extra={"code": code})
        return promo.discount_percent

    def apply_promo_to_subtotal(
        self, subtotal_cents: int, other_discount_percentages: list[int], code: str
    ) -> int:
        promo_percent = self.validate_and_redeem(code)
        return apply_discount_stack(subtotal_cents, other_discount_percentages + [promo_percent])

"""Promo code models."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class PromoCode:
    code: str
    discount_percent: int
    max_redemptions: int
    redemption_count: int = 0
    expires_at: datetime | None = None

    def is_expired(self, now: datetime) -> bool:
        return self.expires_at is not None and now >= self.expires_at

    def has_redemptions_remaining(self) -> bool:
        return self.redemption_count < self.max_redemptions

    def is_redeemable(self, now: datetime) -> bool:
        return not self.is_expired(now) and self.has_redemptions_remaining()

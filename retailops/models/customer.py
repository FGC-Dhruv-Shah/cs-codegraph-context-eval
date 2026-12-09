"""Customer account model."""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class CustomerTier(str, Enum):
    STANDARD = "standard"
    SILVER = "silver"
    GOLD = "gold"
    PLATINUM = "platinum"


_TIER_DISCOUNT_PERCENT = {
    CustomerTier.STANDARD: 0,
    CustomerTier.SILVER: 5,
    CustomerTier.GOLD: 10,
    CustomerTier.PLATINUM: 15,
}


@dataclass
class Customer:
    id: int
    email: str
    full_name: str
    tier: CustomerTier = CustomerTier.STANDARD
    lifetime_spend_cents: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)

    def tier_discount_percent(self) -> int:
        """The flat percentage this customer's tier grants on every order,
        before any additional promotional discounts are applied."""
        return _TIER_DISCOUNT_PERCENT[self.tier]

    def is_eligible_for_tier_upgrade(self, spend_threshold_cents: int) -> bool:
        return self.lifetime_spend_cents >= spend_threshold_cents

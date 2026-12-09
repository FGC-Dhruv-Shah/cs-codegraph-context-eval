"""Loyalty points ledger models."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

POINTS_PER_DOLLAR_SPENT = 1
POINTS_PER_REDEMPTION_CENT = 100  # 100 points redeems for $1.00


class LedgerEntryType(str, Enum):
    EARNED = "earned"
    REDEEMED = "redeemed"
    EXPIRED = "expired"
    ADJUSTMENT = "adjustment"


@dataclass
class LoyaltyLedgerEntry:
    id: int
    customer_id: int
    entry_type: LedgerEntryType
    points: int
    created_at: datetime = field(default_factory=datetime.utcnow)
    note: str = ""


def points_earned_for_purchase(total_cents: int) -> int:
    dollars_spent = total_cents // 100
    return dollars_spent * POINTS_PER_DOLLAR_SPENT


def redemption_value_cents(points: int) -> int:
    return points // POINTS_PER_REDEMPTION_CENT

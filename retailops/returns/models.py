"""Return merchandise authorization (RMA) models."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ReturnReason(str, Enum):
    DEFECTIVE = "defective"
    WRONG_ITEM = "wrong_item"
    NO_LONGER_NEEDED = "no_longer_needed"
    DAMAGED_IN_SHIPPING = "damaged_in_shipping"


class ReturnStatus(str, Enum):
    REQUESTED = "requested"
    APPROVED = "approved"
    REJECTED = "rejected"
    ITEM_RECEIVED = "item_received"
    REFUNDED = "refunded"


@dataclass
class ReturnRequest:
    id: int
    order_id: int
    product_id: int
    quantity: int
    reason: ReturnReason
    status: ReturnStatus = ReturnStatus.REQUESTED
    created_at: datetime = field(default_factory=datetime.utcnow)
    refund_amount_cents: int = 0

    def is_eligible_for_restock(self) -> bool:
        """Defective and damaged items are scrapped, not put back on the
        shelf; everything else can be restocked once received."""
        return self.reason not in {ReturnReason.DEFECTIVE, ReturnReason.DAMAGED_IN_SHIPPING}

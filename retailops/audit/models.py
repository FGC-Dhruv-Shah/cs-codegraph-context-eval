"""Admin action audit trail models."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class AuditAction(str, Enum):
    PRICE_OVERRIDE = "price_override"
    ORDER_CANCELLED = "order_cancelled"
    REFUND_ISSUED = "refund_issued"
    INVENTORY_ADJUSTED = "inventory_adjusted"
    DISCOUNT_RULE_CHANGED = "discount_rule_changed"


@dataclass
class AuditLogEntry:
    id: int
    actor_email: str
    action: AuditAction
    target_type: str
    target_id: int
    details: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)

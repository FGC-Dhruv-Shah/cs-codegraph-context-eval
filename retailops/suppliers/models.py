"""Supplier and purchase-order models."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class PurchaseOrderStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PARTIALLY_RECEIVED = "partially_received"
    RECEIVED = "received"
    CANCELLED = "cancelled"


@dataclass
class Supplier:
    id: int
    name: str
    contact_email: str
    lead_time_days: int
    is_active: bool = True


@dataclass
class PurchaseOrderLine:
    product_id: int
    quantity_ordered: int
    unit_cost_cents: int
    quantity_received: int = 0

    def is_fully_received(self) -> bool:
        return self.quantity_received >= self.quantity_ordered

    def line_cost_cents(self) -> int:
        return self.quantity_ordered * self.unit_cost_cents


@dataclass
class PurchaseOrder:
    id: int
    supplier_id: int
    lines: list[PurchaseOrderLine]
    status: PurchaseOrderStatus = PurchaseOrderStatus.DRAFT
    created_at: datetime = field(default_factory=datetime.utcnow)

    def total_cost_cents(self) -> int:
        return sum(line.line_cost_cents() for line in self.lines)

    def is_fully_received(self) -> bool:
        return all(line.is_fully_received() for line in self.lines)

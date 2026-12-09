"""Order and order-line models."""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class OrderStatus(str, Enum):
    PENDING = "pending"
    PAYMENT_CAPTURED = "payment_captured"
    FULFILLING = "fulfilling"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


@dataclass
class OrderLine:
    product_id: int
    quantity: int
    unit_price_cents: int

    def line_total_cents(self) -> int:
        return self.quantity * self.unit_price_cents


@dataclass
class Order:
    id: int
    customer_id: int
    lines: list[OrderLine]
    status: OrderStatus = OrderStatus.PENDING
    subtotal_cents: int = 0
    discount_cents: int = 0
    total_cents: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    reference_code: str = ""

    def item_count(self) -> int:
        return sum(line.quantity for line in self.lines)

    def is_finalized(self) -> bool:
        return self.status in {
            OrderStatus.SHIPPED,
            OrderStatus.CANCELLED,
            OrderStatus.REJECTED,
        }

"""Inventory models: on-hand stock and in-flight reservations."""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class StockLevel:
    product_id: int
    warehouse_id: int
    on_hand_quantity: int
    reserved_quantity: int = 0

    def available_quantity(self) -> int:
        """Stock that can still be reserved for a new order."""
        return self.on_hand_quantity - self.reserved_quantity

    def is_low_stock(self, threshold: int) -> bool:
        return self.available_quantity() <= threshold


@dataclass
class StockReservation:
    id: int
    product_id: int
    warehouse_id: int
    order_id: int
    quantity: int
    created_at: datetime = field(default_factory=datetime.utcnow)
    released_at: datetime | None = None

    def is_active(self) -> bool:
        return self.released_at is None

"""Shipment tracking models."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ShipmentStatus(str, Enum):
    LABEL_CREATED = "label_created"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    RETURNED_TO_SENDER = "returned_to_sender"


class Carrier(str, Enum):
    UPS = "ups"
    FEDEX = "fedex"
    USPS = "usps"


@dataclass
class Shipment:
    id: int
    order_id: int
    carrier: Carrier
    tracking_number: str
    status: ShipmentStatus = ShipmentStatus.LABEL_CREATED
    created_at: datetime = field(default_factory=datetime.utcnow)
    delivered_at: datetime | None = None

    def is_delivered(self) -> bool:
        return self.status == ShipmentStatus.DELIVERED

    def days_in_transit(self, now: datetime) -> int:
        reference = self.delivered_at or now
        return (reference - self.created_at).days

"""Creates shipments for orders and advances them through carrier status updates."""
from __future__ import annotations

import logging
import uuid

from retailops.db.order_repository import OrderRepository
from retailops.models.order import OrderStatus
from retailops.shipping.models import Carrier, Shipment, ShipmentStatus
from retailops.shipping.repository import ShipmentRepository

logger = logging.getLogger("retailops.shipping.service")


class ShippingService:
    def __init__(self, shipments: ShipmentRepository, orders: OrderRepository) -> None:
        self._shipments = shipments
        self._orders = orders

    def create_shipment(self, order_id: int, carrier: Carrier) -> Shipment:
        tracking_number = f"{carrier.value.upper()}-{uuid.uuid4().hex[:12]}"
        shipment = self._shipments.insert_shipment(order_id, carrier, tracking_number)
        self._orders.update_status(order_id, OrderStatus.SHIPPED)
        logger.info(
            "shipment created",
            extra={"order_id": order_id, "carrier": carrier.value,
                   "tracking_number": tracking_number},
        )
        return shipment

    def mark_delivered(self, shipment_id: int) -> None:
        self._shipments.update_status(shipment_id, ShipmentStatus.DELIVERED)

    def carrier_webhook_update(self, order_id: int, new_status: ShipmentStatus) -> None:
        """Called from the carrier status webhook when a shipment advances."""
        shipment = self._shipments.get_by_order_id(order_id)
        if shipment is None:
            logger.warning("status update for unknown shipment", extra={"order_id": order_id})
            return
        self._shipments.update_status(shipment.id, new_status)

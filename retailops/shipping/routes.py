"""Shipment HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from retailops.shipping.models import Carrier, ShipmentStatus
from retailops.shipping.service import ShippingService

router = APIRouter(prefix="/shipments", tags=["shipments"])


class CreateShipmentRequest(BaseModel):
    order_id: int
    carrier: Carrier


def get_shipping_router(shipping: ShippingService) -> APIRouter:
    @router.post("/")
    def create_shipment(request: CreateShipmentRequest):
        shipment = shipping.create_shipment(request.order_id, request.carrier)
        return {"tracking_number": shipment.tracking_number, "status": shipment.status.value}

    @router.post("/webhook")
    def carrier_webhook(order_id: int, status: ShipmentStatus):
        shipping.carrier_webhook_update(order_id, status)
        return {"ok": True}

    return router

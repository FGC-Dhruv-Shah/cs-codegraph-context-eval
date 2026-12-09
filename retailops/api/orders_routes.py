"""Order placement and lookup HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from retailops.services.order_service import OrderPlacementError, OrderService

router = APIRouter(prefix="/orders", tags=["orders"])


class OrderItemRequest(BaseModel):
    product_id: int
    quantity: int


class PlaceOrderRequest(BaseModel):
    customer_id: int
    items: list[OrderItemRequest]
    card_token: str
    promo_percent: int = 0


def get_orders_router(order_service: OrderService) -> APIRouter:
    @router.post("/")
    def place_order(request: PlaceOrderRequest):
        try:
            order = order_service.place_order(
                customer_id=request.customer_id,
                items=[(item.product_id, item.quantity) for item in request.items],
                card_token=request.card_token,
                promo_percent=request.promo_percent,
            )
        except OrderPlacementError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return {
            "order_id": order.id,
            "status": order.status.value,
            "total_cents": order.total_cents,
            "reference_code": order.reference_code,
        }

    @router.get("/customer/{customer_id}")
    def get_order_history(customer_id: int):
        orders = order_service.get_order_history(customer_id)
        return {
            "orders": [
                {"id": o.id, "status": o.status.value, "total_cents": o.total_cents}
                for o in orders
            ]
        }

    return router

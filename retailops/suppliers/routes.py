"""Supplier and purchase-order HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from retailops.suppliers.service import ProcurementService, UnknownSupplierError

router = APIRouter(prefix="/suppliers", tags=["suppliers"])


class PurchaseOrderLineRequest(BaseModel):
    product_id: int
    quantity_ordered: int
    unit_cost_cents: int


class CreatePurchaseOrderRequest(BaseModel):
    supplier_id: int
    lines: list[PurchaseOrderLineRequest]


def get_suppliers_router(procurement: ProcurementService) -> APIRouter:
    @router.post("/purchase-orders")
    def create_purchase_order(request: CreatePurchaseOrderRequest):
        from retailops.suppliers.models import PurchaseOrderLine

        lines = [
            PurchaseOrderLine(
                product_id=line.product_id, quantity_ordered=line.quantity_ordered,
                unit_cost_cents=line.unit_cost_cents,
            )
            for line in request.lines
        ]
        try:
            order = procurement.create_replenishment_order(request.supplier_id, lines)
        except UnknownSupplierError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return {"purchase_order_id": order.id, "total_cost_cents": order.total_cost_cents()}

    @router.post("/purchase-orders/{order_id}/receive")
    def receive_shipment(order_id: int, product_id: int, quantity: int):
        procurement.receive_shipment(order_id, product_id, quantity)
        return {"ok": True}

    return router

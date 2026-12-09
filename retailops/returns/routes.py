"""Return/RMA HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from retailops.returns.models import ReturnReason
from retailops.returns.service import ReturnsService

router = APIRouter(prefix="/returns", tags=["returns"])


class CreateReturnRequest(BaseModel):
    order_id: int
    product_id: int
    quantity: int
    reason: ReturnReason


def get_returns_router(returns: ReturnsService) -> APIRouter:
    @router.post("/")
    def request_return(request: CreateReturnRequest):
        result = returns.request_return(
            request.order_id, request.product_id, request.quantity, request.reason
        )
        return {"return_id": result.id, "status": result.status.value}

    @router.post("/{return_id}/receive")
    def receive_item(return_id: int):
        returns.receive_item(return_id)
        return {"ok": True}

    return router

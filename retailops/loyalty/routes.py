"""Loyalty program HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from retailops.loyalty.service import InsufficientPointsError, LoyaltyService

router = APIRouter(prefix="/loyalty", tags=["loyalty"])


def get_loyalty_router(loyalty: LoyaltyService) -> APIRouter:
    @router.get("/{customer_id}/balance")
    def get_balance(customer_id: int):
        return {"balance": loyalty.get_balance(customer_id)}

    @router.post("/{customer_id}/redeem")
    def redeem(customer_id: int, points: int):
        try:
            value_cents = loyalty.redeem_points(customer_id, points)
        except InsufficientPointsError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return {"redemption_value_cents": value_cents}

    return router

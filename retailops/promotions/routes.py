"""Promo code HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from retailops.promotions.service import InvalidPromoCodeError, PromotionService

router = APIRouter(prefix="/promotions", tags=["promotions"])


class ApplyPromoRequest(BaseModel):
    code: str
    subtotal_cents: int
    other_discount_percentages: list[int] = []


def get_promotions_router(promotions: PromotionService) -> APIRouter:
    @router.post("/apply")
    def apply_promo(request: ApplyPromoRequest):
        try:
            discount_cents = promotions.apply_promo_to_subtotal(
                request.subtotal_cents, request.other_discount_percentages, request.code
            )
        except InvalidPromoCodeError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return {"discount_cents": discount_cents}

    return router

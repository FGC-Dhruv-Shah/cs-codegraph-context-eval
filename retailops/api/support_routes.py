"""Customer-support payment lookup endpoints."""
from __future__ import annotations

from fastapi import APIRouter

from retailops.services.payment_service import PaymentService

router = APIRouter(prefix="/support/payments", tags=["support"])


def get_support_router(payments: PaymentService) -> APIRouter:
    @router.get("/lookup")
    def lookup(reference_code: str):
        rows = payments.find_transactions_by_reference(reference_code)
        return {"transactions": rows}

    @router.get("/disputes")
    def disputes(status: str, merchant_note: str = ""):
        rows = payments.find_disputed_transactions(status, merchant_note)
        return {"transactions": rows}

    return router

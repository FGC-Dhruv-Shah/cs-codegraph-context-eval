"""Tax rate administration and lookup HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from retailops.tax.models import TaxJurisdiction
from retailops.tax.service import TaxService

router = APIRouter(prefix="/tax", tags=["tax"])


class SetTaxRateRequest(BaseModel):
    country_code: str
    region_code: str
    rate_basis_points: int


def get_tax_router(tax: TaxService) -> APIRouter:
    @router.post("/rates")
    def set_rate(request: SetTaxRateRequest):
        jurisdiction = TaxJurisdiction(
            country_code=request.country_code, region_code=request.region_code
        )
        tax.set_rate(jurisdiction, request.rate_basis_points)
        return {"ok": True}

    @router.get("/quote")
    def quote(country_code: str, region_code: str, taxable_amount_cents: int):
        jurisdiction = TaxJurisdiction(country_code=country_code, region_code=region_code)
        tax_cents = tax.compute_tax_cents(jurisdiction, taxable_amount_cents)
        return {"tax_cents": tax_cents}

    return router

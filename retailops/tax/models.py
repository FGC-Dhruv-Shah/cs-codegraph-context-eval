"""Tax jurisdiction and rate models."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TaxJurisdiction:
    country_code: str
    region_code: str

    def key(self) -> str:
        return f"{self.country_code}:{self.region_code}"


@dataclass(frozen=True)
class TaxRate:
    jurisdiction: TaxJurisdiction
    rate_basis_points: int  # e.g. 725 == 7.25%

    def compute_tax_cents(self, taxable_amount_cents: int) -> int:
        return (taxable_amount_cents * self.rate_basis_points) // 10_000

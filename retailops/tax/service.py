"""Computes tax owed on an order given the customer's shipping jurisdiction."""
from __future__ import annotations

import logging

from retailops.tax.models import TaxJurisdiction
from retailops.tax.repository import TaxRateRepository

logger = logging.getLogger("retailops.tax.service")

_DEFAULT_RATE_BASIS_POINTS = 0  # jurisdictions with no configured rate are untaxed


class TaxService:
    def __init__(self, tax_rates: TaxRateRepository) -> None:
        self._tax_rates = tax_rates

    def compute_tax_cents(self, jurisdiction: TaxJurisdiction, taxable_amount_cents: int) -> int:
        rate = self._tax_rates.get_rate(jurisdiction)
        if rate is None:
            logger.warning(
                "no tax rate configured for jurisdiction, treating as untaxed",
                extra={"jurisdiction": jurisdiction.key()},
            )
            return (taxable_amount_cents * _DEFAULT_RATE_BASIS_POINTS) // 10_000
        return rate.compute_tax_cents(taxable_amount_cents)

    def set_rate(self, jurisdiction: TaxJurisdiction, rate_basis_points: int) -> None:
        if rate_basis_points < 0:
            raise ValueError("rate_basis_points must be non-negative")
        self._tax_rates.upsert_rate(jurisdiction, rate_basis_points)

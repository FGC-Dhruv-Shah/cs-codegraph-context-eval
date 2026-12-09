"""Read access to tax rates by jurisdiction."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.tax.models import TaxJurisdiction, TaxRate

logger = logging.getLogger("retailops.tax.repository")


class TaxRateRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def get_rate(self, jurisdiction: TaxJurisdiction) -> TaxRate | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT rate_basis_points FROM tax_rates "
                "WHERE country_code = %s AND region_code = %s",
                (jurisdiction.country_code, jurisdiction.region_code),
            )
            if not rows:
                return None
            return TaxRate(jurisdiction=jurisdiction, rate_basis_points=rows[0]["rate_basis_points"])
        finally:
            self._pool.release_connection(conn)

    def upsert_rate(self, jurisdiction: TaxJurisdiction, rate_basis_points: int) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "INSERT INTO tax_rates (country_code, region_code, rate_basis_points) "
                "VALUES (%s, %s, %s) "
                "ON CONFLICT (country_code, region_code) "
                "DO UPDATE SET rate_basis_points = EXCLUDED.rate_basis_points",
                (jurisdiction.country_code, jurisdiction.region_code, rate_basis_points),
            )
        finally:
            self._pool.release_connection(conn)

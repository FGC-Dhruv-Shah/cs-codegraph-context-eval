"""Read/write access to promo codes."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.promotions.models import PromoCode

logger = logging.getLogger("retailops.promotions.repository")


class PromoCodeRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def get_by_code(self, code: str) -> PromoCode | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM promo_codes WHERE code = %s", (code,)
            )
            return self._row_to_promo(rows[0]) if rows else None
        finally:
            self._pool.release_connection(conn)

    def insert_code(
        self, code: str, discount_percent: int, max_redemptions: int
    ) -> PromoCode:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "INSERT INTO promo_codes (code, discount_percent, max_redemptions, "
                "redemption_count) VALUES (%s, %s, %s, 0)",
                (code, discount_percent, max_redemptions),
            )
            return PromoCode(
                code=code, discount_percent=discount_percent, max_redemptions=max_redemptions
            )
        finally:
            self._pool.release_connection(conn)

    def increment_redemption_count(self, code: str) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE promo_codes SET redemption_count = redemption_count + 1 WHERE code = %s",
                (code,),
            )
        finally:
            self._pool.release_connection(conn)

    @staticmethod
    def _row_to_promo(row: dict) -> PromoCode:
        return PromoCode(
            code=row["code"], discount_percent=row["discount_percent"],
            max_redemptions=row["max_redemptions"], redemption_count=row["redemption_count"],
            expires_at=row.get("expires_at"),
        )

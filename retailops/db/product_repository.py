"""Read/write access to the product catalog."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.models.product import Product

logger = logging.getLogger("retailops.db.products")


class ProductRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def get_by_id(self, product_id: int) -> Product | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM products WHERE id = %s AND is_active = true", (product_id,)
            )
            return self._row_to_product(rows[0]) if rows else None
        finally:
            self._pool.release_connection(conn)

    def get_by_sku(self, sku: str) -> Product | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM products WHERE sku = %s AND is_active = true", (sku,)
            )
            return self._row_to_product(rows[0]) if rows else None
        finally:
            self._pool.release_connection(conn)

    def list_by_category(self, category: str, limit: int, offset: int) -> list[Product]:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM products WHERE category = %s AND is_active = true "
                "ORDER BY name LIMIT %s OFFSET %s",
                (category, limit, offset),
            )
            return [self._row_to_product(row) for row in rows]
        finally:
            self._pool.release_connection(conn)

    def count_by_category(self, category: str) -> int:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT COUNT(*) AS n FROM products WHERE category = %s AND is_active = true",
                (category,),
            )
            return rows[0]["n"] if rows else 0
        finally:
            self._pool.release_connection(conn)

    @staticmethod
    def _row_to_product(row: dict) -> Product:
        return Product(
            id=row["id"],
            sku=row["sku"],
            name=row["name"],
            description=row["description"],
            unit_price_cents=row["unit_price_cents"],
            category=row["category"],
            is_active=row["is_active"],
        )

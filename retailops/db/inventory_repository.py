"""Read/write access to warehouse stock levels and reservations."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.models.inventory import StockLevel, StockReservation

logger = logging.getLogger("retailops.db.inventory")


class InventoryRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def get_stock_level(self, product_id: int, warehouse_id: int) -> StockLevel | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM stock_levels WHERE product_id = %s AND warehouse_id = %s",
                (product_id, warehouse_id),
            )
            return self._row_to_stock_level(rows[0]) if rows else None
        finally:
            self._pool.release_connection(conn)

    def set_reserved_quantity(self, product_id: int, warehouse_id: int, reserved: int) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE stock_levels SET reserved_quantity = %s "
                "WHERE product_id = %s AND warehouse_id = %s",
                (reserved, product_id, warehouse_id),
            )
        finally:
            self._pool.release_connection(conn)

    def insert_reservation(
        self, product_id: int, warehouse_id: int, order_id: int, quantity: int
    ) -> StockReservation:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "INSERT INTO stock_reservations (product_id, warehouse_id, order_id, quantity) "
                "VALUES (%s, %s, %s, %s) RETURNING *",
                (product_id, warehouse_id, order_id, quantity),
            )
            return self._row_to_reservation(rows[0])
        finally:
            self._pool.release_connection(conn)

    def release_reservation(self, reservation_id: int) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE stock_reservations SET released_at = now() WHERE id = %s",
                (reservation_id,),
            )
        finally:
            self._pool.release_connection(conn)

    def list_low_stock(
        self, warehouse_id: int, threshold: int, limit: int, offset: int
    ) -> list[StockLevel]:
        """Stock rows in `warehouse_id` whose available quantity is at or
        below `threshold`, ordered worst-first. `offset` is computed by
        `pagination.offset_for_page`, which assumes 0-indexed pages."""
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM stock_levels WHERE warehouse_id = %s "
                "AND (on_hand_quantity - reserved_quantity) <= %s "
                "ORDER BY (on_hand_quantity - reserved_quantity) ASC LIMIT %s OFFSET %s",
                (warehouse_id, threshold, limit, offset),
            )
            return [self._row_to_stock_level(row) for row in rows]
        finally:
            self._pool.release_connection(conn)

    def count_low_stock(self, warehouse_id: int, threshold: int) -> int:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT COUNT(*) AS n FROM stock_levels WHERE warehouse_id = %s "
                "AND (on_hand_quantity - reserved_quantity) <= %s",
                (warehouse_id, threshold),
            )
            return rows[0]["n"] if rows else 0
        finally:
            self._pool.release_connection(conn)

    @staticmethod
    def _row_to_stock_level(row: dict) -> StockLevel:
        return StockLevel(
            product_id=row["product_id"],
            warehouse_id=row["warehouse_id"],
            on_hand_quantity=row["on_hand_quantity"],
            reserved_quantity=row["reserved_quantity"],
        )

    @staticmethod
    def _row_to_reservation(row: dict) -> StockReservation:
        return StockReservation(
            id=row["id"],
            product_id=row["product_id"],
            warehouse_id=row["warehouse_id"],
            order_id=row["order_id"],
            quantity=row["quantity"],
        )

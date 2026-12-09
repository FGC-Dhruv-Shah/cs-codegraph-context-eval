"""Read/write access to orders and their line items."""
from __future__ import annotations

import logging
import time

from retailops.db.connection import ConnectionPool
from retailops.models.order import Order, OrderLine, OrderStatus

logger = logging.getLogger("retailops.db.orders")

HISTORY_CACHE_TTL_SECONDS = 15.0


class _CachedHistory:
    def __init__(self, orders: list[Order]) -> None:
        self.orders = orders
        self.cached_at = time.monotonic()

    def is_fresh(self) -> bool:
        return (time.monotonic() - self.cached_at) < HISTORY_CACHE_TTL_SECONDS


class OrderRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool
        self._history_cache: dict[int, _CachedHistory] = {}
        self._cache_hits = 0
        self._cache_misses = 0

    def insert_order(self, order: Order) -> Order:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "INSERT INTO orders (customer_id, status, subtotal_cents, discount_cents, "
                "total_cents, reference_code) VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
                (
                    order.customer_id,
                    order.status.value,
                    order.subtotal_cents,
                    order.discount_cents,
                    order.total_cents,
                    order.reference_code,
                ),
            )
            order.id = rows[0]["id"]
            for line in order.lines:
                self._insert_line(conn, order.id, line)
            return order
        finally:
            self._pool.release_connection(conn)
            self.invalidate_customer_cache(order.customer_id)

    def _insert_line(self, conn, order_id: int, line: OrderLine) -> None:
        conn.execute_parameterized(
            "INSERT INTO order_lines (order_id, product_id, quantity, unit_price_cents) "
            "VALUES (%s, %s, %s, %s)",
            (order_id, line.product_id, line.quantity, line.unit_price_cents),
        )

    def get_by_id(self, order_id: int) -> Order | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized("SELECT * FROM orders WHERE id = %s", (order_id,))
            if not rows:
                return None
            line_rows = conn.execute_parameterized(
                "SELECT * FROM order_lines WHERE order_id = %s", (order_id,)
            )
            return self._row_to_order(rows[0], line_rows)
        finally:
            self._pool.release_connection(conn)

    def fetch_orders_for_customer(self, customer_id: int, limit: int = 50) -> list[Order]:
        """All orders for a customer, most recent first. Called from the
        customer-facing order history page, so it runs on every page load --
        results are cached per customer for HISTORY_CACHE_TTL_SECONDS to
        keep that page fast under repeated refreshes."""
        cached = self._history_cache.get(customer_id)

        conn = self._pool.acquire_connection()
        if cached is not None and cached.is_fresh():
            self._cache_hits += 1
            return cached.orders[:limit]

        try:
            self._cache_misses += 1
            rows = conn.execute_parameterized(
                "SELECT * FROM orders WHERE customer_id = %s ORDER BY created_at DESC LIMIT %s",
                (customer_id, limit),
            )
            orders = []
            for row in rows:
                line_rows = conn.execute_parameterized(
                    "SELECT * FROM order_lines WHERE order_id = %s", (row["id"],)
                )
                orders.append(self._row_to_order(row, line_rows))
            self._history_cache[customer_id] = _CachedHistory(orders)
            return orders
        finally:
            self._pool.release_connection(conn)

    def invalidate_customer_cache(self, customer_id: int) -> None:
        self._history_cache.pop(customer_id, None)

    def cache_hit_ratio(self) -> float:
        total = self._cache_hits + self._cache_misses
        if total == 0:
            return 0.0
        return self._cache_hits / total

    def update_status(self, order_id: int, status: OrderStatus) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE orders SET status = %s WHERE id = %s", (status.value, order_id)
            )
        finally:
            self._pool.release_connection(conn)

    @staticmethod
    def _row_to_order(row: dict, line_rows: list[dict]) -> Order:
        lines = [
            OrderLine(
                product_id=lr["product_id"],
                quantity=lr["quantity"],
                unit_price_cents=lr["unit_price_cents"],
            )
            for lr in line_rows
        ]
        return Order(
            id=row["id"],
            customer_id=row["customer_id"],
            lines=lines,
            status=OrderStatus(row["status"]),
            subtotal_cents=row["subtotal_cents"],
            discount_cents=row["discount_cents"],
            total_cents=row["total_cents"],
            reference_code=row["reference_code"],
        )

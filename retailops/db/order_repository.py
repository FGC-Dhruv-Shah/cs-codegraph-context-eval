"""Read/write access to orders and their line items."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.models.order import Order, OrderLine, OrderStatus

logger = logging.getLogger("retailops.db.orders")


class OrderRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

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
        callers should not assume this is cheap to call in a tight loop."""
        conn = self._pool.acquire_connection()
        try:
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
            return orders
        finally:
            self._pool.release_connection(conn)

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

"""Read/write access to suppliers and purchase orders."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.suppliers.models import PurchaseOrder, PurchaseOrderLine, PurchaseOrderStatus, Supplier

logger = logging.getLogger("retailops.suppliers.repository")


class SupplierRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def get_by_id(self, supplier_id: int) -> Supplier | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM suppliers WHERE id = %s", (supplier_id,)
            )
            return self._row_to_supplier(rows[0]) if rows else None
        finally:
            self._pool.release_connection(conn)

    def list_active(self) -> list[Supplier]:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM suppliers WHERE is_active = true", ()
            )
            return [self._row_to_supplier(row) for row in rows]
        finally:
            self._pool.release_connection(conn)

    @staticmethod
    def _row_to_supplier(row: dict) -> Supplier:
        return Supplier(
            id=row["id"], name=row["name"], contact_email=row["contact_email"],
            lead_time_days=row["lead_time_days"], is_active=row["is_active"],
        )


class PurchaseOrderRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def insert_order(self, supplier_id: int, lines: list[PurchaseOrderLine]) -> PurchaseOrder:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "INSERT INTO purchase_orders (supplier_id, status) VALUES (%s, %s) RETURNING id",
                (supplier_id, PurchaseOrderStatus.DRAFT.value),
            )
            order_id = rows[0]["id"]
            for line in lines:
                conn.execute_parameterized(
                    "INSERT INTO purchase_order_lines (purchase_order_id, product_id, "
                    "quantity_ordered, unit_cost_cents) VALUES (%s, %s, %s, %s)",
                    (order_id, line.product_id, line.quantity_ordered, line.unit_cost_cents),
                )
            return PurchaseOrder(id=order_id, supplier_id=supplier_id, lines=lines)
        finally:
            self._pool.release_connection(conn)

    def mark_submitted(self, order_id: int) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE purchase_orders SET status = %s WHERE id = %s",
                (PurchaseOrderStatus.SUBMITTED.value, order_id),
            )
        finally:
            self._pool.release_connection(conn)

    def record_receipt(self, order_id: int, product_id: int, quantity_received: int) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE purchase_order_lines SET quantity_received = quantity_received + %s "
                "WHERE purchase_order_id = %s AND product_id = %s",
                (quantity_received, order_id, product_id),
            )
        finally:
            self._pool.release_connection(conn)

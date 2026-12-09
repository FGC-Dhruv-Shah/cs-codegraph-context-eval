"""Read/write access to return requests."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.returns.models import ReturnReason, ReturnRequest, ReturnStatus

logger = logging.getLogger("retailops.returns.repository")


class ReturnRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def insert_request(
        self, order_id: int, product_id: int, quantity: int, reason: ReturnReason
    ) -> ReturnRequest:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "INSERT INTO return_requests (order_id, product_id, quantity, reason, status) "
                "VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (order_id, product_id, quantity, reason.value, ReturnStatus.REQUESTED.value),
            )
            return ReturnRequest(
                id=rows[0]["id"], order_id=order_id, product_id=product_id,
                quantity=quantity, reason=reason,
            )
        finally:
            self._pool.release_connection(conn)

    def get_by_id(self, return_id: int) -> ReturnRequest | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM return_requests WHERE id = %s", (return_id,)
            )
            return self._row_to_return(rows[0]) if rows else None
        finally:
            self._pool.release_connection(conn)

    def update_status(
        self, return_id: int, status: ReturnStatus, refund_amount_cents: int = 0
    ) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE return_requests SET status = %s, refund_amount_cents = %s WHERE id = %s",
                (status.value, refund_amount_cents, return_id),
            )
        finally:
            self._pool.release_connection(conn)

    def list_pending_for_order(self, order_id: int) -> list[ReturnRequest]:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM return_requests WHERE order_id = %s AND status = %s",
                (order_id, ReturnStatus.REQUESTED.value),
            )
            return [self._row_to_return(row) for row in rows]
        finally:
            self._pool.release_connection(conn)

    @staticmethod
    def _row_to_return(row: dict) -> ReturnRequest:
        return ReturnRequest(
            id=row["id"], order_id=row["order_id"], product_id=row["product_id"],
            quantity=row["quantity"], reason=ReturnReason(row["reason"]),
            status=ReturnStatus(row["status"]), refund_amount_cents=row["refund_amount_cents"],
        )

"""Aggregate queries backing the daily sales report."""
from __future__ import annotations

import logging
from datetime import date

from retailops.db.connection import ConnectionPool

logger = logging.getLogger("retailops.reporting.repository")


class SalesReportRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def aggregate_for_date(self, report_date: date) -> dict:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT COUNT(*) AS order_count, COALESCE(SUM(total_cents), 0) AS gross_revenue "
                "FROM orders WHERE DATE(created_at) = %s AND status != 'cancelled'",
                (report_date,),
            )
            refund_rows = conn.execute_parameterized(
                "SELECT COALESCE(SUM(refund_amount_cents), 0) AS refunds FROM return_requests "
                "WHERE DATE(created_at) = %s AND status = 'refunded'",
                (report_date,),
            )
            return {
                "order_count": rows[0]["order_count"] if rows else 0,
                "gross_revenue_cents": rows[0]["gross_revenue"] if rows else 0,
                "refund_amount_cents": refund_rows[0]["refunds"] if refund_rows else 0,
            }
        finally:
            self._pool.release_connection(conn)

"""Read/write access to the loyalty points ledger."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.loyalty.models import LedgerEntryType, LoyaltyLedgerEntry

logger = logging.getLogger("retailops.loyalty.repository")


class LoyaltyRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def insert_entry(
        self, customer_id: int, entry_type: LedgerEntryType, points: int, note: str = ""
    ) -> LoyaltyLedgerEntry:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "INSERT INTO loyalty_ledger (customer_id, entry_type, points, note) "
                "VALUES (%s, %s, %s, %s) RETURNING id",
                (customer_id, entry_type.value, points, note),
            )
            return LoyaltyLedgerEntry(
                id=rows[0]["id"], customer_id=customer_id, entry_type=entry_type,
                points=points, note=note,
            )
        finally:
            self._pool.release_connection(conn)

    def balance_for_customer(self, customer_id: int) -> int:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT COALESCE(SUM(points), 0) AS balance FROM loyalty_ledger "
                "WHERE customer_id = %s",
                (customer_id,),
            )
            return rows[0]["balance"] if rows else 0
        finally:
            self._pool.release_connection(conn)

    def list_entries(self, customer_id: int, limit: int) -> list[LoyaltyLedgerEntry]:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM loyalty_ledger WHERE customer_id = %s "
                "ORDER BY created_at DESC LIMIT %s",
                (customer_id, limit),
            )
            return [
                LoyaltyLedgerEntry(
                    id=row["id"], customer_id=row["customer_id"],
                    entry_type=LedgerEntryType(row["entry_type"]), points=row["points"],
                    note=row["note"],
                )
                for row in rows
            ]
        finally:
            self._pool.release_connection(conn)

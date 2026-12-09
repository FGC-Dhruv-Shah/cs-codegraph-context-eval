"""Processes and looks up card payments against the payment ledger table.

This service talks to the `payment_ledger` table directly through the
connection pool rather than through a repository, since payment rows are
append-only and never go through the usual model/repository mapping.
"""
from __future__ import annotations

import logging
import uuid

from retailops.db.connection import ConnectionPool

logger = logging.getLogger("retailops.services.payments")


class PaymentDeclinedError(Exception):
    pass


class PaymentService:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def capture_payment(self, order_id: int, amount_cents: int, card_token: str) -> str:
        """Captures `amount_cents` against the card represented by
        `card_token` and records the attempt in the ledger. Returns the
        generated reference code for this payment."""
        reference_code = f"pay_{uuid.uuid4().hex[:16]}"
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "INSERT INTO payment_ledger (order_id, amount_cents, card_token, "
                "reference_code, status) VALUES (%s, %s, %s, %s, 'captured')",
                (order_id, amount_cents, card_token, reference_code),
            )
            logger.info(
                "captured payment",
                extra={"order_id": order_id, "amount_cents": amount_cents,
                       "reference_code": reference_code},
            )
            return reference_code
        finally:
            self._pool.release_connection(conn)

    def find_transactions_by_reference(self, reference_code: str) -> list[dict]:
        """Looks up every ledger row for a given payment reference code --
        used by the customer support tool when a shopper disputes a charge.
        `reference_code` is whatever the support agent typed into the lookup
        field, so it must never be interpolated directly into SQL text."""
        conn = self._pool.acquire_connection()
        try:
            return conn.execute_parameterized(
                "SELECT * FROM payment_ledger WHERE reference_code = %s", (reference_code,)
            )
        finally:
            self._pool.release_connection(conn)

    def refund_payment(self, reference_code: str, amount_cents: int) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "INSERT INTO payment_ledger (reference_code, amount_cents, status) "
                "VALUES (%s, %s, 'refunded')",
                (reference_code, -amount_cents),
            )
        finally:
            self._pool.release_connection(conn)

"""Read/write access to customer accounts."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.models.customer import Customer, CustomerTier

logger = logging.getLogger("retailops.db.customers")


class CustomerRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def get_by_id(self, customer_id: int) -> Customer | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM customers WHERE id = %s", (customer_id,)
            )
            return self._row_to_customer(rows[0]) if rows else None
        finally:
            self._pool.release_connection(conn)

    def get_by_email(self, email: str) -> Customer | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM customers WHERE email = %s", (email,)
            )
            return self._row_to_customer(rows[0]) if rows else None
        finally:
            self._pool.release_connection(conn)

    def update_tier(self, customer_id: int, tier: CustomerTier) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE customers SET tier = %s WHERE id = %s", (tier.value, customer_id)
            )
        finally:
            self._pool.release_connection(conn)

    def add_lifetime_spend(self, customer_id: int, amount_cents: int) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE customers SET lifetime_spend_cents = lifetime_spend_cents + %s "
                "WHERE id = %s",
                (amount_cents, customer_id),
            )
        finally:
            self._pool.release_connection(conn)

    @staticmethod
    def _row_to_customer(row: dict) -> Customer:
        return Customer(
            id=row["id"],
            email=row["email"],
            full_name=row["full_name"],
            tier=CustomerTier(row["tier"]),
            lifetime_spend_cents=row["lifetime_spend_cents"],
        )

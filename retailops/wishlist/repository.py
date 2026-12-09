"""Read/write access to customer wishlists."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.wishlist.models import WishlistItem

logger = logging.getLogger("retailops.wishlist.repository")


class WishlistRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def add_item(
        self, customer_id: int, product_id: int, notify_on_restock: bool = False
    ) -> WishlistItem:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "INSERT INTO wishlist_items (customer_id, product_id, notify_on_restock) "
                "VALUES (%s, %s, %s) ON CONFLICT (customer_id, product_id) DO NOTHING "
                "RETURNING id",
                (customer_id, product_id, notify_on_restock),
            )
            item_id = rows[0]["id"] if rows else 0
            return WishlistItem(
                id=item_id, customer_id=customer_id, product_id=product_id,
                notify_on_restock=notify_on_restock,
            )
        finally:
            self._pool.release_connection(conn)

    def remove_item(self, customer_id: int, product_id: int) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "DELETE FROM wishlist_items WHERE customer_id = %s AND product_id = %s",
                (customer_id, product_id),
            )
        finally:
            self._pool.release_connection(conn)

    def list_for_customer(self, customer_id: int) -> list[WishlistItem]:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM wishlist_items WHERE customer_id = %s", (customer_id,)
            )
            return [
                WishlistItem(
                    id=row["id"], customer_id=row["customer_id"], product_id=row["product_id"],
                    notify_on_restock=row["notify_on_restock"],
                )
                for row in rows
            ]
        finally:
            self._pool.release_connection(conn)

    def list_watchers_for_product(self, product_id: int) -> list[int]:
        """Customer ids who asked to be notified when `product_id` is back
        in stock."""
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT customer_id FROM wishlist_items WHERE product_id = %s "
                "AND notify_on_restock = true",
                (product_id,),
            )
            return [row["customer_id"] for row in rows]
        finally:
            self._pool.release_connection(conn)

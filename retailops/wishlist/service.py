"""Manages wishlist membership and notifies watchers when stock returns."""
from __future__ import annotations

import logging

from retailops.services.notification_service import NotificationService
from retailops.wishlist.models import WishlistItem
from retailops.wishlist.repository import WishlistRepository

logger = logging.getLogger("retailops.wishlist.service")


class WishlistService:
    def __init__(
        self, wishlist: WishlistRepository, notifications: NotificationService
    ) -> None:
        self._wishlist = wishlist
        self._notifications = notifications

    def add_to_wishlist(
        self, customer_id: int, product_id: int, notify_on_restock: bool = False
    ) -> WishlistItem:
        return self._wishlist.add_item(customer_id, product_id, notify_on_restock)

    def remove_from_wishlist(self, customer_id: int, product_id: int) -> None:
        self._wishlist.remove_item(customer_id, product_id)

    def list_wishlist(self, customer_id: int) -> list[WishlistItem]:
        return self._wishlist.list_for_customer(customer_id)

    def notify_restock_watchers(self, product_id: int, product_name: str) -> int:
        """Called from the inventory restock path once a product's stock
        goes from zero to positive. Returns how many watchers were
        notified."""
        watcher_ids = self._wishlist.list_watchers_for_product(product_id)
        for customer_id in watcher_ids:
            self._notifications.send_restock_alert(customer_id, product_name)
        logger.info(
            "restock watchers notified",
            extra={"product_id": product_id, "watcher_count": len(watcher_ids)},
        )
        return len(watcher_ids)

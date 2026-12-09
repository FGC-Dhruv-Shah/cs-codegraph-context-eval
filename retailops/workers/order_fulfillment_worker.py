"""Background worker that re-reserves stock for backordered lines as new
inventory arrives, and advances fulfilled orders to SHIPPED.

Runs continuously on its own thread, polling independently of the
request/response cycle -- its calls into InventoryService happen at the same
time as the synchronous checkout path's calls, not instead of them.
"""
from __future__ import annotations

import logging
import threading
import time

from retailops.db.order_repository import OrderRepository
from retailops.models.order import OrderStatus
from retailops.services.inventory_service import InsufficientStockError, InventoryService

logger = logging.getLogger("retailops.workers.fulfillment")

DEFAULT_WAREHOUSE_ID = 1


class OrderFulfillmentWorker:
    def __init__(
        self, inventory: InventoryService, orders: OrderRepository, poll_seconds: float = 2.0
    ) -> None:
        self._inventory = inventory
        self._orders = orders
        self._poll_seconds = poll_seconds
        self._stop_event = threading.Event()
        self._backordered: list[tuple[int, int, int]] = []  # (order_id, product_id, quantity)

    def queue_backorder(self, order_id: int, product_id: int, quantity: int) -> None:
        self._backordered.append((order_id, product_id, quantity))

    def run_forever(self) -> None:
        while not self._stop_event.is_set():
            self._process_backorders_once()
            time.sleep(self._poll_seconds)

    def stop(self) -> None:
        self._stop_event.set()

    def _process_backorders_once(self) -> None:
        still_pending = []
        for order_id, product_id, quantity in self._backordered:
            try:
                self._inventory.reserve_stock(
                    product_id, DEFAULT_WAREHOUSE_ID, order_id, quantity
                )
                self._orders.update_status(order_id, OrderStatus.FULFILLING)
                logger.info(
                    "backordered line fulfilled",
                    extra={"order_id": order_id, "product_id": product_id},
                )
            except InsufficientStockError:
                still_pending.append((order_id, product_id, quantity))
        self._backordered = still_pending

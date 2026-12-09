"""Reserves and releases warehouse stock for orders.

`reserve_stock` is called from two independent places that can run at the
same time: the synchronous checkout path (OrderService.place_order, on the
request/response thread) and the background fulfillment worker
(OrderFulfillmentWorker, on its own polling loop) when it top-reserves stock
for a backordered line as inventory arrives. Both paths reserve stock for the
*same* set of products, so this method must be safe to call concurrently.
"""
from __future__ import annotations

import logging
import threading

from retailops.db.inventory_repository import InventoryRepository
from retailops.models.inventory import StockReservation

logger = logging.getLogger("retailops.services.inventory")


class InsufficientStockError(Exception):
    pass


class InventoryService:
    def __init__(self, inventory: InventoryRepository) -> None:
        self._inventory = inventory
        # Guards the read-modify-write below: two threads reserving stock for
        # the same product at the same time must not both see the same
        # "available" number and both succeed when only one unit remains.
        self._lock = threading.Lock()

    def reserve_stock(
        self, product_id: int, warehouse_id: int, order_id: int, quantity: int
    ) -> StockReservation:
        with self._lock:
            stock = self._inventory.get_stock_level(product_id, warehouse_id)
            if stock is None or stock.available_quantity() < quantity:
                raise InsufficientStockError(
                    f"Only {stock.available_quantity() if stock else 0} of product "
                    f"{product_id} available in warehouse {warehouse_id}, {quantity} requested"
                )
            new_reserved = stock.reserved_quantity + quantity
            self._inventory.set_reserved_quantity(product_id, warehouse_id, new_reserved)
            reservation = self._inventory.insert_reservation(
                product_id, warehouse_id, order_id, quantity
            )
            logger.info(
                "reserved stock",
                extra={"product_id": product_id, "warehouse_id": warehouse_id,
                       "order_id": order_id, "quantity": quantity},
            )
            return reservation

    def release_stock(self, reservation_id: int, product_id: int, warehouse_id: int,
                       quantity: int) -> None:
        with self._lock:
            stock = self._inventory.get_stock_level(product_id, warehouse_id)
            if stock is not None:
                new_reserved = max(0, stock.reserved_quantity - quantity)
                self._inventory.set_reserved_quantity(product_id, warehouse_id, new_reserved)
            self._inventory.release_reservation(reservation_id)

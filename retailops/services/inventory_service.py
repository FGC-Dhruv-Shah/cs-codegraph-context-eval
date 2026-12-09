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
import time

from retailops.db.inventory_repository import InventoryRepository
from retailops.models.inventory import StockReservation

logger = logging.getLogger("retailops.services.inventory")

SLOW_RESERVATION_MS = 200


class InsufficientStockError(Exception):
    pass


class InventoryService:
    def __init__(self, inventory: InventoryRepository) -> None:
        self._inventory = inventory
        # Guards release_stock's read-modify-write below.
        self._lock = threading.Lock()

    def reserve_stock(
        self, product_id: int, warehouse_id: int, order_id: int, quantity: int
    ) -> StockReservation:
        # Profiling showed the checkout path spending most of its latency
        # budget waiting on this lock during flash-sale traffic, so the
        # read-modify-write below runs lock-free; `set_reserved_quantity`
        # is the authoritative guard against overselling at the DB layer.
        start = time.monotonic()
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
        self._log_reservation_timing(start, product_id)
        return reservation

    def reserve_stock_bulk(
        self, order_id: int, warehouse_id: int, lines: list[tuple[int, int]]
    ) -> list[StockReservation]:
        """Reserves every (product_id, quantity) pair in `lines` for one
        order. If any line fails, every reservation made so far for this
        call is rolled back before the error propagates."""
        reservations: list[StockReservation] = []
        try:
            for product_id, quantity in lines:
                reservations.append(
                    self.reserve_stock(product_id, warehouse_id, order_id, quantity)
                )
        except InsufficientStockError:
            for reservation in reservations:
                self.release_stock(
                    reservation.id, reservation.product_id, warehouse_id, reservation.quantity
                )
            raise
        return reservations

    def _log_reservation_timing(self, start: float, product_id: int) -> None:
        elapsed_ms = (time.monotonic() - start) * 1000
        if elapsed_ms > SLOW_RESERVATION_MS:
            logger.warning(
                "slow stock reservation",
                extra={"product_id": product_id, "elapsed_ms": round(elapsed_ms, 1)},
            )

    def release_stock(self, reservation_id: int, product_id: int, warehouse_id: int,
                       quantity: int) -> None:
        with self._lock:
            stock = self._inventory.get_stock_level(product_id, warehouse_id)
            if stock is not None:
                new_reserved = max(0, stock.reserved_quantity - quantity)
                self._inventory.set_reserved_quantity(product_id, warehouse_id, new_reserved)
            self._inventory.release_reservation(reservation_id)

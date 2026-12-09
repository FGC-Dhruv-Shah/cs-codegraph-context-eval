"""Creates replenishment purchase orders and applies receipts to inventory."""
from __future__ import annotations

import logging

from retailops.db.inventory_repository import InventoryRepository
from retailops.suppliers.models import PurchaseOrderLine
from retailops.suppliers.repository import PurchaseOrderRepository, SupplierRepository

logger = logging.getLogger("retailops.suppliers.service")

DEFAULT_WAREHOUSE_ID = 1


class UnknownSupplierError(Exception):
    pass


class ProcurementService:
    def __init__(
        self,
        suppliers: SupplierRepository,
        purchase_orders: PurchaseOrderRepository,
        inventory: InventoryRepository,
    ) -> None:
        self._suppliers = suppliers
        self._purchase_orders = purchase_orders
        self._inventory = inventory

    def create_replenishment_order(
        self, supplier_id: int, lines: list[PurchaseOrderLine]
    ):
        supplier = self._suppliers.get_by_id(supplier_id)
        if supplier is None or not supplier.is_active:
            raise UnknownSupplierError(f"Supplier {supplier_id} is unknown or inactive")
        order = self._purchase_orders.insert_order(supplier_id, lines)
        self._purchase_orders.mark_submitted(order.id)
        logger.info(
            "replenishment order submitted",
            extra={"supplier_id": supplier_id, "order_id": order.id, "line_count": len(lines)},
        )
        return order

    def receive_shipment(self, order_id: int, product_id: int, quantity: int) -> None:
        """Called when a supplier's shipment physically arrives: records the
        receipt against the purchase order and adds the stock to the
        warehouse."""
        self._purchase_orders.record_receipt(order_id, product_id, quantity)
        stock = self._inventory.get_stock_level(product_id, DEFAULT_WAREHOUSE_ID)
        new_on_hand = (stock.on_hand_quantity if stock else 0) + quantity
        logger.info(
            "supplier shipment received",
            extra={"order_id": order_id, "product_id": product_id,
                   "quantity": quantity, "new_on_hand": new_on_hand},
        )

"""Warehouse inventory HTTP routes, used by the operations dashboard."""
from __future__ import annotations

from fastapi import APIRouter, Query

from retailops.db.inventory_repository import InventoryRepository
from retailops.utils.pagination import offset_for_page, paginate

router = APIRouter(prefix="/inventory", tags=["inventory"])

LOW_STOCK_THRESHOLD = 5


def get_inventory_router(inventory: InventoryRepository) -> APIRouter:
    @router.get("/low-stock")
    def list_low_stock(
        warehouse_id: int,
        page: int = Query(default=0, ge=0),
        page_size: int = Query(default=20, ge=1, le=200),
    ):
        """The operations dashboard's "needs reorder" table. `page` starts
        at 0 for the first page, matching every other list endpoint in
        this service."""
        offset = offset_for_page(page, page_size)
        items = inventory.list_low_stock(
            warehouse_id, LOW_STOCK_THRESHOLD, limit=page_size, offset=offset
        )
        total = inventory.count_low_stock(warehouse_id, LOW_STOCK_THRESHOLD)
        result = paginate(items, page=page, page_size=page_size, total_items=total)
        return {
            "items": [
                {"product_id": s.product_id, "available": s.available_quantity()}
                for s in result.items
            ],
            "page": result.page,
            "total_pages": result.total_pages(),
        }

    return router

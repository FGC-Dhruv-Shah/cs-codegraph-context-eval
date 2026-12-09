"""Internal operations endpoints (cache diagnostics, etc.)."""
from __future__ import annotations

from fastapi import APIRouter

from retailops.db.order_repository import OrderRepository

router = APIRouter(prefix="/ops", tags=["ops"])


def get_ops_router(orders: OrderRepository) -> APIRouter:
    @router.get("/cache-stats")
    def cache_stats():
        return {"order_history_cache_hit_ratio": orders.cache_hit_ratio()}

    return router

"""Catalog search HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter

from retailops.search.service import CatalogSearchService

router = APIRouter(prefix="/search", tags=["search"])


def get_search_router(search: CatalogSearchService) -> APIRouter:
    @router.get("/")
    def search_products(q: str):
        results = search.search(q)
        return {"results": [{"product_id": r.product_id, "name": r.name, "score": r.score} for r in results]}

    @router.post("/index/{product_id}")
    def index_product(product_id: int):
        search.index_product(product_id)
        return {"ok": True}

    return router

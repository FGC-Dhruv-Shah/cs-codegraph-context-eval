"""Product catalog HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from retailops.db.product_repository import ProductRepository
from retailops.utils.pagination import offset_for_page, paginate

router = APIRouter(prefix="/products", tags=["products"])


def get_products_router(products: ProductRepository) -> APIRouter:
    @router.get("/{product_id}")
    def get_product(product_id: int):
        product = products.get_by_id(product_id)
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")
        return {
            "id": product.id,
            "sku": product.sku,
            "name": product.name,
            "price": product.display_price(),
        }

    @router.get("/")
    def list_products(
        category: str,
        page: int = Query(default=0, ge=0),
        page_size: int = Query(default=20, ge=1, le=200),
    ):
        offset = offset_for_page(page, page_size)
        items = products.list_by_category(category, limit=page_size, offset=offset)
        total = products.count_by_category(category)
        result = paginate(items, page=page, page_size=page_size, total_items=total)
        return {
            "items": [{"id": p.id, "sku": p.sku, "name": p.name} for p in result.items],
            "page": result.page,
            "total_pages": result.total_pages(),
            "has_next": result.has_next(),
        }

    return router

"""Wishlist HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter

from retailops.wishlist.service import WishlistService

router = APIRouter(prefix="/wishlist", tags=["wishlist"])


def get_wishlist_router(wishlist: WishlistService) -> APIRouter:
    @router.post("/{customer_id}/items/{product_id}")
    def add_item(customer_id: int, product_id: int, notify_on_restock: bool = False):
        item = wishlist.add_to_wishlist(customer_id, product_id, notify_on_restock)
        return {"item_id": item.id}

    @router.delete("/{customer_id}/items/{product_id}")
    def remove_item(customer_id: int, product_id: int):
        wishlist.remove_from_wishlist(customer_id, product_id)
        return {"ok": True}

    @router.get("/{customer_id}")
    def list_wishlist(customer_id: int):
        items = wishlist.list_wishlist(customer_id)
        return {"items": [{"product_id": i.product_id} for i in items]}

    return router

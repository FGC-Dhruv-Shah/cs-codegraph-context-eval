"""Triggers an on-demand sync of the partner product catalog."""
from __future__ import annotations

from fastapi import APIRouter

from retailops.db.product_repository import ProductRepository
from retailops.services.partner_catalog_sync import PartnerCatalogClient, sync_partner_catalog
from retailops.utils.validators import is_valid_sku

router = APIRouter(prefix="/partner-catalog", tags=["partner-catalog"])


class _StubPartnerCatalogClient:
    """Stands in for the real HTTP client in this reference implementation."""

    def fetch_page(self, offset: int, limit: int) -> list[dict]:
        return []


def _is_valid_listing(row: dict) -> bool:
    return is_valid_sku(row.get("sku", "")) and row.get("unit_price_cents", 0) > 0


def get_partner_router(products: ProductRepository) -> APIRouter:
    @router.post("/sync")
    def trigger_sync():
        client: PartnerCatalogClient = _StubPartnerCatalogClient()
        result = sync_partner_catalog(client, products, _is_valid_listing)
        return {
            "pages_fetched": result.pages_fetched,
            "products_imported": result.products_imported,
            "products_skipped": result.products_skipped,
        }

    return router

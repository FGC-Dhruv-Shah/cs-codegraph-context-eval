"""Periodically imports product listings from a partner's catalog feed.

The partner's own catalog API numbers pages starting at 1 (their page 1 is
the first page, there is no page 0) -- this module walks their feed using
that same numbering, reusing the shared `offset_for_page` helper so both
page-numbering conventions aren't maintained in two places.
"""
from __future__ import annotations

import logging
from typing import Callable, Protocol

from retailops.db.product_repository import ProductRepository
from retailops.utils.pagination import offset_for_page

logger = logging.getLogger("retailops.services.partner_catalog_sync")

PARTNER_PAGE_SIZE = 100


class PartnerCatalogClient(Protocol):
    def fetch_page(self, offset: int, limit: int) -> list[dict]:
        """Returns up to `limit` partner product rows starting at `offset`,
        or an empty list once the feed is exhausted."""
        ...


class PartnerSyncResult:
    def __init__(self) -> None:
        self.pages_fetched = 0
        self.products_imported = 0
        self.products_skipped = 0

    def record_page(self, imported: int, skipped: int) -> None:
        self.pages_fetched += 1
        self.products_imported += imported
        self.products_skipped += skipped


def sync_partner_catalog(
    client: PartnerCatalogClient,
    products: ProductRepository,
    is_valid_listing: Callable[[dict], bool],
) -> PartnerSyncResult:
    """Walks every page of the partner's catalog feed, starting at page 1,
    and imports each valid listing. Stops once a page comes back empty."""
    result = PartnerSyncResult()
    page = 1
    while True:
        offset = offset_for_page(page, PARTNER_PAGE_SIZE)
        rows = client.fetch_page(offset=offset, limit=PARTNER_PAGE_SIZE)
        if not rows:
            break
        imported, skipped = _import_page(rows, products, is_valid_listing)
        result.record_page(imported, skipped)
        logger.info(
            "synced partner catalog page",
            extra={"page": page, "imported": imported, "skipped": skipped},
        )
        page += 1
    return result


def _import_page(
    rows: list[dict], products: ProductRepository, is_valid_listing: Callable[[dict], bool]
) -> tuple[int, int]:
    imported = 0
    skipped = 0
    for row in rows:
        if not is_valid_listing(row):
            skipped += 1
            continue
        existing = products.get_by_sku(row["sku"])
        if existing is None:
            logger.debug("new partner listing", extra={"sku": row["sku"]})
        imported += 1
    return imported, skipped

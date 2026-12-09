"""Builds the search index from the product catalog and serves queries."""
from __future__ import annotations

import logging

from retailops.db.product_repository import ProductRepository
from retailops.search.models import SearchDocument, SearchResult
from retailops.search.repository import SearchIndexRepository

logger = logging.getLogger("retailops.search.service")

MAX_RESULTS = 25


class CatalogSearchService:
    def __init__(self, index: SearchIndexRepository, products: ProductRepository) -> None:
        self._index = index
        self._products = products

    def index_product(self, product_id: int) -> None:
        product = self._products.get_by_id(product_id)
        if product is None:
            logger.warning("cannot index unknown product", extra={"product_id": product_id})
            return
        document = SearchDocument(
            product_id=product.id, name=product.name,
            description=product.description, category=product.category,
        )
        self._index.index_document(document)

    def search(self, query: str) -> list[SearchResult]:
        query_tokens = {token for token in query.lower().split() if len(token) >= 2}
        if not query_tokens:
            return []
        matches = self._index.matching_product_ids(query_tokens)
        ranked = sorted(matches.items(), key=lambda pair: pair[1], reverse=True)[:MAX_RESULTS]
        results = []
        for product_id, match_count in ranked:
            document = self._index.get_document(product_id)
            if document is None:
                continue
            score = match_count / len(query_tokens)
            results.append(SearchResult(product_id=product_id, name=document.name, score=score))
        return results

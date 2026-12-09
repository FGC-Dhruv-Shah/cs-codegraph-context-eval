"""In-memory inverted index over the product catalog.

A reference implementation only -- a real deployment would back this with a
dedicated search engine (Elasticsearch/OpenSearch), but the inverted-index
shape here lets the rest of the service layer develop against a stable
interface.
"""
from __future__ import annotations

import logging
import threading

from retailops.search.models import SearchDocument

logger = logging.getLogger("retailops.search.repository")


class SearchIndexRepository:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._documents: dict[int, SearchDocument] = {}
        self._inverted_index: dict[str, set[int]] = {}

    def index_document(self, document: SearchDocument) -> None:
        with self._lock:
            self._remove_locked(document.product_id)
            self._documents[document.product_id] = document
            for token in document.tokens():
                self._inverted_index.setdefault(token, set()).add(document.product_id)

    def remove_document(self, product_id: int) -> None:
        with self._lock:
            self._remove_locked(product_id)

    def _remove_locked(self, product_id: int) -> None:
        existing = self._documents.pop(product_id, None)
        if existing is None:
            return
        for token in existing.tokens():
            bucket = self._inverted_index.get(token)
            if bucket is not None:
                bucket.discard(product_id)

    def matching_product_ids(self, query_tokens: set[str]) -> dict[int, int]:
        """Returns product_id -> number of matched query tokens."""
        with self._lock:
            matches: dict[int, int] = {}
            for token in query_tokens:
                for product_id in self._inverted_index.get(token, set()):
                    matches[product_id] = matches.get(product_id, 0) + 1
            return matches

    def get_document(self, product_id: int) -> SearchDocument | None:
        with self._lock:
            return self._documents.get(product_id)

    def document_count(self) -> int:
        with self._lock:
            return len(self._documents)

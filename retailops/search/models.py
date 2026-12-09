"""Catalog search index models."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SearchDocument:
    product_id: int
    name: str
    description: str
    category: str

    def tokens(self) -> set[str]:
        text = f"{self.name} {self.description} {self.category}".lower()
        return {token for token in text.split() if len(token) >= 2}


@dataclass(frozen=True)
class SearchResult:
    product_id: int
    name: str
    score: float

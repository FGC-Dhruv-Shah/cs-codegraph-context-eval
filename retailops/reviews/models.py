"""Product review models."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ReviewModerationStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass
class ProductReview:
    id: int
    product_id: int
    customer_id: int
    rating: int
    body: str
    status: ReviewModerationStatus = ReviewModerationStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if not 1 <= self.rating <= 5:
            raise ValueError(f"rating must be between 1 and 5, got {self.rating}")

    def is_visible(self) -> bool:
        return self.status == ReviewModerationStatus.APPROVED


@dataclass
class RatingSummary:
    product_id: int
    average_rating: float
    review_count: int

    def display_stars(self) -> str:
        full_stars = round(self.average_rating)
        return "*" * full_stars + "-" * (5 - full_stars)

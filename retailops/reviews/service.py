"""Submits reviews for moderation and surfaces approved ones with ratings."""
from __future__ import annotations

import logging

from retailops.reviews.models import ProductReview, RatingSummary, ReviewModerationStatus
from retailops.reviews.repository import ReviewRepository
from retailops.utils.validators import require_positive

logger = logging.getLogger("retailops.reviews.service")

_PROFANITY_MARKERS = {"spam", "scam"}


class ReviewService:
    def __init__(self, reviews: ReviewRepository) -> None:
        self._reviews = reviews

    def submit_review(
        self, product_id: int, customer_id: int, rating: int, body: str
    ) -> ProductReview:
        require_positive(product_id, "product_id")
        review = self._reviews.insert_review(product_id, customer_id, rating, body)
        if self._looks_like_spam(body):
            self._reviews.set_status(review.id, ReviewModerationStatus.REJECTED)
            logger.info("review auto-rejected as spam", extra={"review_id": review.id})
        return review

    def approve_review(self, review_id: int) -> None:
        self._reviews.set_status(review_id, ReviewModerationStatus.APPROVED)

    def get_product_rating(self, product_id: int) -> RatingSummary:
        return self._reviews.rating_summary(product_id)

    @staticmethod
    def _looks_like_spam(body: str) -> bool:
        lowered = body.lower()
        return any(marker in lowered for marker in _PROFANITY_MARKERS)

"""Product review HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from retailops.reviews.service import ReviewService

router = APIRouter(prefix="/reviews", tags=["reviews"])


class SubmitReviewRequest(BaseModel):
    product_id: int
    customer_id: int
    rating: int
    body: str


def get_reviews_router(reviews: ReviewService) -> APIRouter:
    @router.post("/")
    def submit_review(request: SubmitReviewRequest):
        review = reviews.submit_review(
            request.product_id, request.customer_id, request.rating, request.body
        )
        return {"review_id": review.id, "status": review.status.value}

    @router.get("/products/{product_id}/rating")
    def get_rating(product_id: int):
        summary = reviews.get_product_rating(product_id)
        return {
            "average_rating": summary.average_rating,
            "review_count": summary.review_count,
            "stars": summary.display_stars(),
        }

    return router

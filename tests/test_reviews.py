import pytest

from retailops.reviews.models import ProductReview, RatingSummary


def test_review_rejects_invalid_rating():
    with pytest.raises(ValueError):
        ProductReview(id=1, product_id=1, customer_id=1, rating=6, body="great")


def test_pending_review_not_visible():
    review = ProductReview(id=1, product_id=1, customer_id=1, rating=5, body="great")
    assert review.is_visible() is False


def test_rating_summary_display_stars():
    summary = RatingSummary(product_id=1, average_rating=4.0, review_count=10)
    assert summary.display_stars() == "****-"

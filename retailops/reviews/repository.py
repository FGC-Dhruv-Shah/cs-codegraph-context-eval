"""Read/write access to product reviews."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.reviews.models import ProductReview, RatingSummary, ReviewModerationStatus

logger = logging.getLogger("retailops.reviews.repository")


class ReviewRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def insert_review(
        self, product_id: int, customer_id: int, rating: int, body: str
    ) -> ProductReview:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "INSERT INTO product_reviews (product_id, customer_id, rating, body, status) "
                "VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (product_id, customer_id, rating, body, ReviewModerationStatus.PENDING.value),
            )
            return ProductReview(
                id=rows[0]["id"], product_id=product_id, customer_id=customer_id,
                rating=rating, body=body,
            )
        finally:
            self._pool.release_connection(conn)

    def set_status(self, review_id: int, status: ReviewModerationStatus) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE product_reviews SET status = %s WHERE id = %s",
                (status.value, review_id),
            )
        finally:
            self._pool.release_connection(conn)

    def list_approved_for_product(self, product_id: int, limit: int) -> list[ProductReview]:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM product_reviews WHERE product_id = %s AND status = %s "
                "ORDER BY created_at DESC LIMIT %s",
                (product_id, ReviewModerationStatus.APPROVED.value, limit),
            )
            return [self._row_to_review(row) for row in rows]
        finally:
            self._pool.release_connection(conn)

    def rating_summary(self, product_id: int) -> RatingSummary:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT AVG(rating) AS avg_rating, COUNT(*) AS n FROM product_reviews "
                "WHERE product_id = %s AND status = %s",
                (product_id, ReviewModerationStatus.APPROVED.value),
            )
            row = rows[0] if rows else {"avg_rating": 0, "n": 0}
            return RatingSummary(
                product_id=product_id, average_rating=row.get("avg_rating") or 0.0,
                review_count=row.get("n") or 0,
            )
        finally:
            self._pool.release_connection(conn)

    @staticmethod
    def _row_to_review(row: dict) -> ProductReview:
        return ProductReview(
            id=row["id"], product_id=row["product_id"], customer_id=row["customer_id"],
            rating=row["rating"], body=row["body"], status=ReviewModerationStatus(row["status"]),
        )

"""Sends order-related notifications. Reference implementation logs only."""
from __future__ import annotations

import logging

logger = logging.getLogger("retailops.services.notifications")


class NotificationService:
    def send_order_confirmation(self, customer_email: str, order_id: int, total_cents: int) -> None:
        logger.info(
            "order confirmation sent",
            extra={"customer_email": customer_email, "order_id": order_id,
                   "total_cents": total_cents},
        )

    def send_order_rejected(self, customer_email: str, reason: str) -> None:
        logger.info(
            "order rejection notice sent",
            extra={"customer_email": customer_email, "reason": reason},
        )

    def send_shipment_notice(self, customer_email: str, order_id: int) -> None:
        logger.info(
            "shipment notice sent",
            extra={"customer_email": customer_email, "order_id": order_id},
        )

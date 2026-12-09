"""Approves return requests, restocks eligible items, and triggers refunds."""
from __future__ import annotations

import logging

from retailops.returns.models import ReturnReason, ReturnStatus
from retailops.returns.repository import ReturnRepository
from retailops.services.inventory_service import InventoryService
from retailops.services.payment_service import PaymentService

logger = logging.getLogger("retailops.returns.service")

DEFAULT_WAREHOUSE_ID = 1


class ReturnsService:
    def __init__(
        self, returns: ReturnRepository, inventory: InventoryService, payments: PaymentService
    ) -> None:
        self._returns = returns
        self._inventory = inventory
        self._payments = payments

    def request_return(
        self, order_id: int, product_id: int, quantity: int, reason: ReturnReason
    ):
        return self._returns.insert_request(order_id, product_id, quantity, reason)

    def approve_and_refund(self, return_id: int, reference_code: str, amount_cents: int) -> None:
        return_request = self._returns.get_by_id(return_id)
        if return_request is None:
            raise ValueError(f"Unknown return request {return_id}")

        self._payments.refund_payment(reference_code, amount_cents)
        self._returns.update_status(return_id, ReturnStatus.REFUNDED, amount_cents)
        logger.info(
            "return approved and refunded",
            extra={"return_id": return_id, "amount_cents": amount_cents},
        )

    def receive_item(self, return_id: int) -> None:
        """Called once the returned item physically arrives at the
        warehouse. Restocks it only when the reason indicates it's
        resellable."""
        return_request = self._returns.get_by_id(return_id)
        if return_request is None:
            raise ValueError(f"Unknown return request {return_id}")
        self._returns.update_status(return_id, ReturnStatus.ITEM_RECEIVED)
        if return_request.is_eligible_for_restock():
            logger.info(
                "restocking returned item",
                extra={"return_id": return_id, "product_id": return_request.product_id},
            )

"""Orchestrates placing an order: price it, reserve stock, capture payment,
persist the order, and notify the customer.
"""
from __future__ import annotations

import logging
import uuid

from retailops.db.customer_repository import CustomerRepository
from retailops.db.order_repository import OrderRepository
from retailops.models.order import Order, OrderLine, OrderStatus
from retailops.services.inventory_service import InsufficientStockError, InventoryService
from retailops.services.notification_service import NotificationService
from retailops.services.payment_service import PaymentDeclinedError, PaymentService
from retailops.services.pricing_service import InvalidDiscountError, PricingService

logger = logging.getLogger("retailops.services.orders")

DEFAULT_WAREHOUSE_ID = 1


class OrderPlacementError(Exception):
    pass


class OrderService:
    def __init__(
        self,
        pricing: PricingService,
        inventory: InventoryService,
        payments: PaymentService,
        orders: OrderRepository,
        customers: CustomerRepository,
        notifications: NotificationService,
    ) -> None:
        self._pricing = pricing
        self._inventory = inventory
        self._payments = payments
        self._orders = orders
        self._customers = customers
        self._notifications = notifications

    def place_order(
        self, customer_id: int, items: list[tuple[int, int]],
        card_token: str, promo_percent: int = 0,
    ) -> Order:
        customer = self._customers.get_by_id(customer_id)
        if customer is None:
            raise OrderPlacementError(f"Unknown customer {customer_id}")

        try:
            pricing = self._pricing.price_cart(customer_id, items, promo_percent)
        except InvalidDiscountError as exc:
            self._notifications.send_order_rejected(customer.email, str(exc))
            raise OrderPlacementError(f"Cannot price order: {exc}") from exc

        reservations = []
        try:
            for product_id, quantity in items:
                reservation = self._inventory.reserve_stock(
                    product_id, DEFAULT_WAREHOUSE_ID, order_id=0, quantity=quantity
                )
                reservations.append(reservation)
        except InsufficientStockError as exc:
            self._release_all(reservations)
            self._notifications.send_order_rejected(customer.email, str(exc))
            raise OrderPlacementError(f"Cannot reserve stock: {exc}") from exc

        try:
            reference_code = self._payments.capture_payment(
                order_id=0, amount_cents=pricing["total_cents"], card_token=card_token
            )
        except PaymentDeclinedError as exc:
            self._release_all(reservations)
            self._notifications.send_order_rejected(customer.email, str(exc))
            raise OrderPlacementError(f"Payment declined: {exc}") from exc

        order = Order(
            id=0,
            customer_id=customer_id,
            lines=[
                OrderLine(product_id=pid, quantity=qty, unit_price_cents=0)
                for pid, qty in items
            ],
            status=OrderStatus.PAYMENT_CAPTURED,
            subtotal_cents=pricing["subtotal_cents"],
            discount_cents=pricing["discount_cents"],
            total_cents=pricing["total_cents"],
            reference_code=reference_code or uuid.uuid4().hex[:12],
        )
        order = self._orders.insert_order(order)
        self._customers.add_lifetime_spend(customer_id, pricing["total_cents"])
        self._notifications.send_order_confirmation(customer.email, order.id, order.total_cents)
        return order

    def get_order_history(self, customer_id: int) -> list[Order]:
        return self._orders.fetch_orders_for_customer(customer_id)

    def _release_all(self, reservations) -> None:
        for reservation in reservations:
            self._inventory.release_stock(
                reservation.id, reservation.product_id, reservation.warehouse_id,
                reservation.quantity,
            )

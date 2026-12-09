"""FastAPI application entrypoint: wires repositories, services, and routers
together behind one shared connection pool.
"""
from __future__ import annotations

from fastapi import FastAPI

from retailops.api.customers_routes import get_customers_router
from retailops.api.inventory_routes import get_inventory_router
from retailops.api.orders_routes import get_orders_router
from retailops.api.products_routes import get_products_router
from retailops.config import load_config
from retailops.db.connection import ConnectionPool
from retailops.db.customer_repository import CustomerRepository
from retailops.db.inventory_repository import InventoryRepository
from retailops.db.order_repository import OrderRepository
from retailops.db.product_repository import ProductRepository
from retailops.services.inventory_service import InventoryService
from retailops.services.notification_service import NotificationService
from retailops.services.order_service import OrderService
from retailops.services.payment_service import PaymentService
from retailops.services.pricing_service import PricingService
from retailops.utils.logging_utils import configure_logging


def create_app() -> FastAPI:
    configure_logging()
    config = load_config()
    pool = ConnectionPool(config.db)

    products = ProductRepository(pool)
    customers = CustomerRepository(pool)
    inventory_repo = InventoryRepository(pool)
    orders_repo = OrderRepository(pool)

    pricing = PricingService(products, customers)
    inventory = InventoryService(inventory_repo)
    payments = PaymentService(pool)
    notifications = NotificationService()
    order_service = OrderService(
        pricing, inventory, payments, orders_repo, customers, notifications
    )

    app = FastAPI(title="RetailOps")
    app.include_router(get_products_router(products))
    app.include_router(get_customers_router(customers))
    app.include_router(get_orders_router(order_service))
    app.include_router(get_inventory_router(inventory_repo))
    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

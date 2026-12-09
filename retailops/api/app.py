"""FastAPI application entrypoint: wires repositories, services, and routers
together behind one shared connection pool.
"""
from __future__ import annotations

from fastapi import FastAPI

from retailops.api.customers_routes import get_customers_router
from retailops.api.inventory_routes import get_inventory_router
from retailops.api.orders_routes import get_orders_router
from retailops.api.products_routes import get_products_router
from retailops.api.support_routes import get_support_router
from retailops.audit.repository import AuditLogRepository
from retailops.audit.routes import get_audit_router
from retailops.audit.service import AuditService
from retailops.config import load_config
from retailops.db.connection import ConnectionPool
from retailops.db.customer_repository import CustomerRepository
from retailops.db.inventory_repository import InventoryRepository
from retailops.db.order_repository import OrderRepository
from retailops.db.product_repository import ProductRepository
from retailops.loyalty.repository import LoyaltyRepository
from retailops.loyalty.routes import get_loyalty_router
from retailops.loyalty.service import LoyaltyService
from retailops.promotions.repository import PromoCodeRepository
from retailops.promotions.routes import get_promotions_router
from retailops.promotions.service import PromotionService
from retailops.reporting.repository import SalesReportRepository
from retailops.reporting.routes import get_reporting_router
from retailops.reporting.service import ReportingService
from retailops.returns.repository import ReturnRepository
from retailops.returns.routes import get_returns_router
from retailops.returns.service import ReturnsService
from retailops.reviews.repository import ReviewRepository
from retailops.reviews.routes import get_reviews_router
from retailops.reviews.service import ReviewService
from retailops.search.repository import SearchIndexRepository
from retailops.search.routes import get_search_router
from retailops.search.service import CatalogSearchService
from retailops.services.inventory_service import InventoryService
from retailops.services.notification_service import NotificationService
from retailops.services.order_service import OrderService
from retailops.services.payment_service import PaymentService
from retailops.services.pricing_service import PricingService
from retailops.shipping.repository import ShipmentRepository
from retailops.shipping.routes import get_shipping_router
from retailops.shipping.service import ShippingService
from retailops.suppliers.repository import PurchaseOrderRepository, SupplierRepository
from retailops.suppliers.routes import get_suppliers_router
from retailops.suppliers.service import ProcurementService
from retailops.tax.repository import TaxRateRepository
from retailops.tax.routes import get_tax_router
from retailops.tax.service import TaxService
from retailops.utils.logging_utils import configure_logging
from retailops.wishlist.repository import WishlistRepository
from retailops.wishlist.routes import get_wishlist_router
from retailops.wishlist.service import WishlistService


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

    shipping = ShippingService(ShipmentRepository(pool), orders_repo)
    returns = ReturnsService(ReturnRepository(pool), inventory, payments)
    procurement = ProcurementService(
        SupplierRepository(pool), PurchaseOrderRepository(pool), inventory_repo
    )
    reviews = ReviewService(ReviewRepository(pool))
    loyalty = LoyaltyService(LoyaltyRepository(pool))
    wishlist = WishlistService(WishlistRepository(pool), notifications)
    tax = TaxService(TaxRateRepository(pool))
    audit = AuditService(AuditLogRepository(pool))
    search = CatalogSearchService(SearchIndexRepository(), products)
    reporting = ReportingService(SalesReportRepository(pool))
    promotions = PromotionService(PromoCodeRepository(pool))

    app = FastAPI(title="RetailOps")
    app.include_router(get_products_router(products))
    app.include_router(get_customers_router(customers))
    app.include_router(get_orders_router(order_service))
    app.include_router(get_inventory_router(inventory_repo))
    app.include_router(get_shipping_router(shipping))
    app.include_router(get_returns_router(returns))
    app.include_router(get_suppliers_router(procurement))
    app.include_router(get_reviews_router(reviews))
    app.include_router(get_loyalty_router(loyalty))
    app.include_router(get_wishlist_router(wishlist))
    app.include_router(get_tax_router(tax))
    app.include_router(get_audit_router(audit))
    app.include_router(get_search_router(search))
    app.include_router(get_reporting_router(reporting))
    app.include_router(get_promotions_router(promotions))
    app.include_router(get_support_router(payments))
    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

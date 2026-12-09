from retailops.models.customer import Customer, CustomerTier
from retailops.models.inventory import StockLevel
from retailops.models.product import Product


def test_product_display_price_formats_cents_as_dollars():
    product = Product(
        id=1, sku="SKU-1", name="Widget", description="", unit_price_cents=1999, category="misc"
    )
    assert product.display_price() == "$19.99"


def test_clearance_products_are_not_discountable():
    product = Product(
        id=1, sku="SKU-1", name="Widget", description="", unit_price_cents=500,
        category="clearance",
    )
    assert product.is_discountable() is False


def test_gold_tier_discount_percent():
    customer = Customer(id=1, email="a@example.com", full_name="A", tier=CustomerTier.GOLD)
    assert customer.tier_discount_percent() == 10


def test_stock_level_available_quantity():
    stock = StockLevel(product_id=1, warehouse_id=1, on_hand_quantity=10, reserved_quantity=3)
    assert stock.available_quantity() == 7
    assert stock.is_low_stock(threshold=5) is False
    assert stock.is_low_stock(threshold=8) is True

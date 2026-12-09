from retailops.suppliers.models import PurchaseOrder, PurchaseOrderLine


def test_purchase_order_total_cost():
    order = PurchaseOrder(
        id=1, supplier_id=1,
        lines=[
            PurchaseOrderLine(product_id=1, quantity_ordered=10, unit_cost_cents=500),
            PurchaseOrderLine(product_id=2, quantity_ordered=5, unit_cost_cents=200),
        ],
    )
    assert order.total_cost_cents() == 6000


def test_purchase_order_not_fully_received_by_default():
    order = PurchaseOrder(
        id=1, supplier_id=1,
        lines=[PurchaseOrderLine(product_id=1, quantity_ordered=10, unit_cost_cents=500)],
    )
    assert order.is_fully_received() is False


def test_line_fully_received_when_quantities_match():
    line = PurchaseOrderLine(
        product_id=1, quantity_ordered=10, unit_cost_cents=500, quantity_received=10
    )
    assert line.is_fully_received() is True

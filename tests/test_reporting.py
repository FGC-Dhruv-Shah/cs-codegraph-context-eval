from datetime import date

from retailops.reporting.models import DailySalesReport


def test_net_revenue_subtracts_refunds():
    report = DailySalesReport(
        report_date=date(2026, 1, 1), order_count=10,
        gross_revenue_cents=100_000, refund_amount_cents=5_000,
    )
    assert report.net_revenue_cents() == 95_000


def test_average_order_value():
    report = DailySalesReport(
        report_date=date(2026, 1, 1), order_count=4,
        gross_revenue_cents=40_000, refund_amount_cents=0,
    )
    assert report.average_order_value_cents() == 10_000


def test_average_order_value_zero_orders():
    report = DailySalesReport(
        report_date=date(2026, 1, 1), order_count=0,
        gross_revenue_cents=0, refund_amount_cents=0,
    )
    assert report.average_order_value_cents() == 0

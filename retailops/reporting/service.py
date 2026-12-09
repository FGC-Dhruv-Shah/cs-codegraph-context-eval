"""Builds the daily sales report from aggregate order and return data."""
from __future__ import annotations

import logging
from datetime import date

from retailops.reporting.models import DailySalesReport
from retailops.reporting.repository import SalesReportRepository

logger = logging.getLogger("retailops.reporting.service")


class ReportingService:
    def __init__(self, sales: SalesReportRepository) -> None:
        self._sales = sales

    def build_daily_report(self, report_date: date) -> DailySalesReport:
        aggregate = self._sales.aggregate_for_date(report_date)
        report = DailySalesReport(
            report_date=report_date,
            order_count=aggregate["order_count"],
            gross_revenue_cents=aggregate["gross_revenue_cents"],
            refund_amount_cents=aggregate["refund_amount_cents"],
        )
        logger.info(
            "daily sales report built",
            extra={"report_date": report_date.isoformat(),
                   "net_revenue_cents": report.net_revenue_cents()},
        )
        return report

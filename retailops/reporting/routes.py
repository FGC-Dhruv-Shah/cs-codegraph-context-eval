"""Reporting HTTP routes."""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter

from retailops.reporting.service import ReportingService

router = APIRouter(prefix="/reports", tags=["reports"])


def get_reporting_router(reporting: ReportingService) -> APIRouter:
    @router.get("/daily-sales")
    def daily_sales(report_date: date):
        report = reporting.build_daily_report(report_date)
        return {
            "order_count": report.order_count,
            "gross_revenue_cents": report.gross_revenue_cents,
            "net_revenue_cents": report.net_revenue_cents(),
            "average_order_value_cents": report.average_order_value_cents(),
        }

    return router

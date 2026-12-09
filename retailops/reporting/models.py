"""Sales reporting models."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass
class DailySalesReport:
    report_date: date
    order_count: int
    gross_revenue_cents: int
    refund_amount_cents: int

    def net_revenue_cents(self) -> int:
        return self.gross_revenue_cents - self.refund_amount_cents

    def average_order_value_cents(self) -> int:
        if self.order_count == 0:
            return 0
        return self.gross_revenue_cents // self.order_count

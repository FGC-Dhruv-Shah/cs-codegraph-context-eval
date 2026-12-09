"""Product catalog model."""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Product:
    id: int
    sku: str
    name: str
    description: str
    unit_price_cents: int
    category: str
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)

    def display_price(self) -> str:
        """Formats the unit price as a dollar string, e.g. "$19.99"."""
        dollars, cents = divmod(self.unit_price_cents, 100)
        return f"${dollars}.{cents:02d}"

    def is_discountable(self) -> bool:
        """Clearance and gift-card categories never participate in promotions."""
        return self.category not in {"clearance", "gift_card"}

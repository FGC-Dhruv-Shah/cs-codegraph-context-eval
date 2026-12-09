"""Customer wishlist models."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class WishlistItem:
    id: int
    customer_id: int
    product_id: int
    added_at: datetime = field(default_factory=datetime.utcnow)
    notify_on_restock: bool = False

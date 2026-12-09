"""Shared input validation helpers for the API layer."""
from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_SKU_RE = re.compile(r"^[A-Z0-9][A-Z0-9-]{2,31}$")


def is_valid_email(value: str) -> bool:
    return bool(_EMAIL_RE.match(value))


def is_valid_sku(value: str) -> bool:
    return bool(_SKU_RE.match(value))


def clamp(value: int, minimum: int, maximum: int) -> int:
    return max(minimum, min(value, maximum))


def require_positive(value: int, field_name: str) -> int:
    if value <= 0:
        raise ValueError(f"{field_name} must be a positive integer, got {value}")
    return value

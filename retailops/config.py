"""Central configuration, read once at process start."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class DatabaseConfig:
    host: str
    port: int
    user: str
    password: str
    database: str
    pool_size: int = 10
    pool_timeout_seconds: float = 5.0


@dataclass(frozen=True)
class AppConfig:
    db: DatabaseConfig
    max_discount_percent: int = 100
    default_page_size: int = 20
    max_page_size: int = 200
    low_stock_threshold: int = 5
    order_fulfillment_poll_seconds: float = 2.0


def load_config() -> AppConfig:
    db = DatabaseConfig(
        host=os.getenv("RETAILOPS_DB_HOST", "localhost"),
        port=int(os.getenv("RETAILOPS_DB_PORT", "5432")),
        user=os.getenv("RETAILOPS_DB_USER", "retailops"),
        password=os.getenv("RETAILOPS_DB_PASSWORD", ""),
        database=os.getenv("RETAILOPS_DB_NAME", "retailops"),
        pool_size=int(os.getenv("RETAILOPS_DB_POOL_SIZE", "10")),
    )
    return AppConfig(db=db)

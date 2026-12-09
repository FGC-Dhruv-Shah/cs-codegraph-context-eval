import pytest

from retailops.config import DatabaseConfig
from retailops.db.connection import ConnectionPool, PoolExhaustedError


def _config(pool_size=2):
    return DatabaseConfig(
        host="localhost", port=5432, user="u", password="p", database="d",
        pool_size=pool_size, pool_timeout_seconds=0.2,
    )


def test_pool_starts_with_configured_size():
    pool = ConnectionPool(_config(pool_size=3))
    assert pool.available_count() == 3


def test_acquire_reduces_available_count():
    pool = ConnectionPool(_config(pool_size=2))
    pool.acquire_connection()
    assert pool.available_count() == 1


def test_release_restores_available_count():
    pool = ConnectionPool(_config(pool_size=2))
    conn = pool.acquire_connection()
    pool.release_connection(conn)
    assert pool.available_count() == 2


def test_exhausted_pool_raises_after_timeout():
    pool = ConnectionPool(_config(pool_size=1))
    pool.acquire_connection()
    with pytest.raises(PoolExhaustedError):
        pool.acquire_connection()

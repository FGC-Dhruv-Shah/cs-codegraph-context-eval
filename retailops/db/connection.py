"""A small fixed-size connection pool shared by every repository.

The pool size is fixed at startup (`DatabaseConfig.pool_size`, default 10).
There is no overflow: once every connection is checked out, the next
`acquire_connection()` call blocks until one is released. A caller that
forgets to release a connection permanently shrinks the pool by one for the
lifetime of the process.
"""
from __future__ import annotations

import logging
import queue
import threading
import time
from dataclasses import dataclass
from typing import Any

from retailops.config import DatabaseConfig

logger = logging.getLogger("retailops.db")


class PoolExhaustedError(Exception):
    """Raised when no connection became available within the configured timeout."""


@dataclass
class PooledConnection:
    """Stands in for a real DB-API connection in this reference implementation."""
    conn_id: int
    _closed: bool = False

    def execute_parameterized(self, query: str, params: tuple[Any, ...] = ()) -> list[dict]:
        """Runs `query` with `params` bound positionally. Always use this for
        any value that did not originate as a literal in the source code --
        it is the only method on this class that is safe against SQL
        injection, since the driver sends the parameters separately from the
        query text rather than interpolating them into it."""
        logger.debug("executing parameterized query", extra={"conn_id": self.conn_id})
        return []

    def execute_raw(self, query: str) -> list[dict]:
        """Runs `query` exactly as given, with no parameter binding at all.
        Only ever call this with a fully static string that contains no
        caller-supplied values -- anything interpolated into `query` before
        it reaches this method is executed as-is against the database."""
        logger.debug("executing raw query", extra={"conn_id": self.conn_id})
        return []


class ConnectionPool:
    """Caller contract: every successful `acquire_connection()` must be
    matched by exactly one `release_connection()`, normally in a
    `try/finally` around the work that used it. The pool does not reclaim a
    connection on its own -- there is no garbage collection or timeout-based
    recovery for a connection the caller never released."""

    def __init__(self, config: DatabaseConfig) -> None:
        self._config = config
        self._available: queue.Queue[PooledConnection] = queue.Queue(maxsize=config.pool_size)
        self._lock = threading.Lock()
        self._next_conn_id = 1
        for _ in range(config.pool_size):
            self._available.put(self._make_connection())

    def _make_connection(self) -> PooledConnection:
        with self._lock:
            conn = PooledConnection(conn_id=self._next_conn_id)
            self._next_conn_id += 1
        return conn

    def acquire_connection(self) -> PooledConnection:
        """Blocks for up to `pool_timeout_seconds` waiting for a free
        connection. Raises PoolExhaustedError on timeout -- this almost
        always means some earlier caller acquired a connection and never
        released it back to the pool."""
        try:
            return self._available.get(timeout=self._config.pool_timeout_seconds)
        except queue.Empty:
            raise PoolExhaustedError(
                f"No connection became available within {self._config.pool_timeout_seconds}s"
            )

    def release_connection(self, conn: PooledConnection) -> None:
        """Returns a connection acquired via `acquire_connection()` back to
        the pool so another caller can use it."""
        self._available.put(conn)

    def available_count(self) -> int:
        return self._available.qsize()

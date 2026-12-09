"""Read/write access to shipments."""
from __future__ import annotations

import logging

from retailops.db.connection import ConnectionPool
from retailops.shipping.models import Carrier, Shipment, ShipmentStatus

logger = logging.getLogger("retailops.shipping.repository")


class ShipmentRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def insert_shipment(
        self, order_id: int, carrier: Carrier, tracking_number: str
    ) -> Shipment:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "INSERT INTO shipments (order_id, carrier, tracking_number, status) "
                "VALUES (%s, %s, %s, %s) RETURNING id",
                (order_id, carrier.value, tracking_number, ShipmentStatus.LABEL_CREATED.value),
            )
            return Shipment(
                id=rows[0]["id"], order_id=order_id, carrier=carrier,
                tracking_number=tracking_number,
            )
        finally:
            self._pool.release_connection(conn)

    def get_by_order_id(self, order_id: int) -> Shipment | None:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM shipments WHERE order_id = %s", (order_id,)
            )
            return self._row_to_shipment(rows[0]) if rows else None
        finally:
            self._pool.release_connection(conn)

    def update_status(self, shipment_id: int, status: ShipmentStatus) -> None:
        conn = self._pool.acquire_connection()
        try:
            conn.execute_parameterized(
                "UPDATE shipments SET status = %s WHERE id = %s", (status.value, shipment_id)
            )
        finally:
            self._pool.release_connection(conn)

    def list_in_transit(self, carrier: Carrier, limit: int) -> list[Shipment]:
        conn = self._pool.acquire_connection()
        try:
            rows = conn.execute_parameterized(
                "SELECT * FROM shipments WHERE carrier = %s AND status = %s LIMIT %s",
                (carrier.value, ShipmentStatus.IN_TRANSIT.value, limit),
            )
            return [self._row_to_shipment(row) for row in rows]
        finally:
            self._pool.release_connection(conn)

    @staticmethod
    def _row_to_shipment(row: dict) -> Shipment:
        return Shipment(
            id=row["id"], order_id=row["order_id"], carrier=Carrier(row["carrier"]),
            tracking_number=row["tracking_number"], status=ShipmentStatus(row["status"]),
        )

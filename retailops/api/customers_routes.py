"""Customer account HTTP routes."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from retailops.db.customer_repository import CustomerRepository

router = APIRouter(prefix="/customers", tags=["customers"])


def get_customers_router(customers: CustomerRepository) -> APIRouter:
    @router.get("/{customer_id}")
    def get_customer(customer_id: int):
        customer = customers.get_by_id(customer_id)
        if customer is None:
            raise HTTPException(status_code=404, detail="Customer not found")
        return {
            "id": customer.id,
            "email": customer.email,
            "full_name": customer.full_name,
            "tier": customer.tier.value,
        }

    return router

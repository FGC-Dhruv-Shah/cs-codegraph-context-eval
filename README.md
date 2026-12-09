# RetailOps

A backend service for a mid-sized retail operation: product catalog, customer
accounts, inventory reservation, order placement, pricing and discounts,
payment processing, and order fulfillment.

## Layout

```
retailops/
  models/      Plain data classes shared across the service layer.
  db/          Connection pooling and repositories (one per aggregate).
  services/    Business logic: pricing, inventory, orders, payments, notifications.
  api/         Thin HTTP route handlers that delegate to services.
  utils/       Cross-cutting helpers: logging, validation, pagination.
  workers/     Background jobs that run outside the request/response cycle.
tests/         Unit tests for the service layer.
```

## Running locally

```bash
pip install -r requirements.txt
python -m retailops.api.app
```

## Conventions

- Every repository method that acquires a pooled connection is documented with
  who is responsible for releasing it back to the pool.
- Services never construct SQL themselves; they call a repository method.
- Money is always represented in integer cents, never floats.

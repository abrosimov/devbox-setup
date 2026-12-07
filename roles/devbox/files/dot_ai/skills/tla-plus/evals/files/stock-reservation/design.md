# Stock reservation

## Domain model

Aggregate `StockItem` (root): `sku`, `available` (units on the shelf not yet promised).
Entity `Reservation`: `id`, `sku`, `qty`.

| Command | Actor | Preconditions | Postconditions | Emits |
|---------|-------|---------------|----------------|-------|
| `Reserve(sku, qty)` | checkout | `qty > 0`, `available >= qty` | `available' = available - qty`, a `Reservation(sku, qty)` exists | `StockReserved` |

| ID | Predicate | Description | Severity |
|----|-----------|-------------|----------|
| INV-1 | `available >= 0` | Stock on the shelf is never negative | critical |
| INV-2 | `available + sum(reservation.qty) = initial` | Every unit is either on the shelf or promised to exactly one reservation | critical |

## Design notes (architect)

- The reservation service is stateless; two instances run behind a round-robin load balancer.
- Storage is PostgreSQL at the default isolation level. Each statement is sent on its own, with
  autocommit on.
- The handler of `Reserve`:
  1. `SELECT available FROM stock WHERE sku = $1`
  2. in the service: reject when `available < qty`; otherwise compute `remaining = available - qty`
  3. `UPDATE stock SET available = $remaining WHERE sku = $1`
  4. `INSERT INTO reservation (id, sku, qty) VALUES (...)`
- Checkout retries a rejected or timed-out `Reserve` at most once.
- Typical load: a popular SKU receives several `Reserve` calls in the same second.
- An oversold unit raises no error anywhere: it is discovered only when the warehouse cannot
  pick it.

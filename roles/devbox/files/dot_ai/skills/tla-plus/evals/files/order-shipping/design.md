# Order fulfilment and payment

## Domain model

Two bounded contexts share the `Order` aggregate's status: `Created`, `Paid`, `Shipped`,
`Delivered`, `Cancelled`.

### Fulfilment

| Command | Actor | Preconditions | Postconditions | Emits |
|---------|-------|---------------|----------------|-------|
| `Ship(order)` | warehouse | `status = Paid` | `status' = Shipped` | `ShipmentConfirmed` |
| `Deliver(order)` | carrier | `status = Shipped` | `status' = Delivered` | `OrderDelivered` |
| `Cancel(order)` | customer | `status = Created` | `status' = Cancelled` | `OrderCancelled` |

### Payments

The customer's card is authorised at checkout; an authorisation holds the amount without moving
money. To avoid charging for goods that never leave the warehouse, funds are captured late.

| Command | Actor | Preconditions | Postconditions | Emits |
|---------|-------|---------------|----------------|-------|
| `Authorise(order)` | checkout | order exists | `authorised' = TRUE` | `PaymentAuthorised` |
| `Capture(order)` | payments, on `ShipmentConfirmed` | `authorised`, shipment confirmed | `captured' = TRUE` | `CaptureSucceeded` |
| `MarkPaid(order)` | payments, on `CaptureSucceeded` | `captured` | `status' = Paid` | `OrderPaid` |

## Invariants

| ID | Predicate | Description | Severity |
|----|-----------|-------------|----------|
| INV-1 | `status \in {Shipped, Delivered} => authorised` | Nothing ships without an authorised card | critical |
| INV-2 | `status = Delivered => captured` | A delivered order has been charged | critical |
| INV-3 | `status = Cancelled => ~captured` | A cancelled order is never charged | high |

## Design notes (architect)

- The two contexts are separate services; each reacts to the other's events over a broker with
  at-least-once delivery. Handlers are idempotent.
- An order that never ships raises no error: it keeps its status and nothing alerts anyone.

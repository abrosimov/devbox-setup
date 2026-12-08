# Outbox relay

The accounts service records every change of an account as an event. Downstream consumers
(statements, fraud scoring) rebuild an account's state by applying its events as they arrive,
so they receive each account's events in the order the service produced them.

## Domain model

`OutboxEvent`: `seq` (assigned by the database, increasing), `account`, `payload`, `sent`.

| Command | Actor | Preconditions | Postconditions | Emits |
|---------|-------|---------------|----------------|-------|
| `Record(account, payload)` | accounts service | none | a new `OutboxEvent` with `sent = FALSE` and the next `seq` | — |
| `Relay()` | relay worker | unsent events exist | the claimed events are published to the broker and marked `sent` | `EventPublished` |

| ID | Predicate | Description | Severity |
|----|-----------|-------------|----------|
| INV-1 | `sent => published` | An event marked sent is on the broker | critical |
| INV-2 | every event is published at most once | No duplicate on the broker | high |

## Design notes (architect)

- Two relay workers run for availability.
- A worker's loop, in one database transaction: `SELECT ... FROM outbox WHERE sent = false
  ORDER BY seq LIMIT 10 FOR UPDATE SKIP LOCKED`; publish each claimed event to the broker in
  `seq` order; `UPDATE outbox SET sent = true` for them; commit.
- The broker keeps the order in which it received messages on a topic partition; all events of
  one account go to one partition.
- A worker that crashes before commit releases its rows; publishing is made idempotent by the
  broker's deduplication on `seq`.
- A consumer that applies an account's events out of order computes a wrong state and raises
  no error.

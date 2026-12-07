# Bounded work queue

An in-process queue between request threads (producers) and worker threads (consumers).

## Domain model

`Queue`: a buffer of at most `K` items.

| Command | Actor | Preconditions | Postconditions | Emits |
|---------|-------|---------------|----------------|-------|
| `Put(item)` | producer | buffer not full; otherwise the thread waits | item appended | — |
| `Take()` | consumer | buffer not empty; otherwise the thread waits | first item removed and returned | — |

| ID | Predicate | Description | Severity |
|----|-----------|-------------|----------|
| INV-1 | `Len(buffer) <= K` | The buffer never exceeds its capacity | critical |
| INV-2 | not all threads are waiting at once | The queue never stops with every producer and consumer asleep | critical |

## Design notes (architect)

- One monitor (a single lock with one wait set) guards the buffer.
- `Put`: while the buffer is full, `wait()`; then append and call `notify()`.
- `Take`: while the buffer is empty, `wait()`; then remove the head and call `notify()`.
- `notify()` wakes one thread of the wait set, chosen by the runtime; a woken thread re-checks
  its condition.
- The unit tests run one producer and one consumer with `K = 1`. Production runs several request
  threads and a smaller pool of workers; `K` is configured per deployment and is often small.
- When the queue stops, nothing fails and nothing is logged: requests hang until their clients
  time out.

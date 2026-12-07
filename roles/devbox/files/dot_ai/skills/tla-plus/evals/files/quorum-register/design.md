# Replicated configuration register

## Domain model

A single value (the active configuration) is stored on `N` replicas, each holding
`(version, value)`.

| Command | Actor | Preconditions | Postconditions | Emits |
|---------|-------|---------------|----------------|-------|
| `Write(v)` | operator | none | a new version, higher than any the coordinator saw, is stored on the replicas that acknowledged | `ConfigWritten` once enough replicas acknowledged |
| `Read()` | any service | none | returns the value with the highest version among the replicas asked | — |

| ID | Predicate | Description | Severity |
|----|-----------|-------------|----------|
| INV-1 | a `Read` that starts after `ConfigWritten(v)` returns `v` or a later write | No service acts on a configuration older than one already confirmed | critical |

## Design notes (architect)

- The coordinator of a `Write` first asks replicas for their versions, picks `max + 1`, sends the
  write to all replicas and reports `ConfigWritten` as soon as 2 replicas acknowledged.
- A `Read` asks all replicas and answers as soon as 2 replies arrived, with the highest version.
- Replicas can be slow or unreachable; a message to a replica may be delayed for any time. No
  replica loses stored data.
- The cluster runs 3 replicas today. Two more are added next quarter for a second availability
  zone; the read and write paths are not changed for that.
- A service that reads an older configuration runs with it silently; nothing reports the
  difference.

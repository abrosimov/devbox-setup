# Report jobs with leases

## Domain model

`Job`: `id`, `state` (`Queued`, `Running`, `Done`), `owner` (a worker or none), `lease_until`.

| Command | Actor | Preconditions | Postconditions | Emits |
|---------|-------|---------------|----------------|-------|
| `Submit(job)` | user | none | `state' = Queued` | `JobSubmitted` |
| `Claim(job, w)` | worker `w` | `state = Queued`, or `state = Running` and the lease has expired | `state' = Running`, `owner' = w`, a fresh lease; work starts from the beginning | `JobClaimed` |
| `Complete(job, w)` | worker `w` | `owner = w`, the lease has not expired, `w` has finished the work | `state' = Done` | `JobCompleted` |

| ID | Predicate | Description | Severity |
|----|-----------|-------------|----------|
| INV-1 | a job has at most one owner | Two workers never hold the same job at once | critical |
| INV-2 | `state = Done` is final | A completed job is never run again | high |
| INV-3 | every submitted job is eventually `Done` | No report is left unfinished | critical |

## Design notes (architect)

- Three workers poll the job table; a claim is one conditional `UPDATE` and is atomic.
- The lease is 30 seconds and is set once, at claim. A worker checks its lease only when it
  completes; a `Complete` after expiry is rejected and the worker drops its result.
- Most reports take 5 to 10 seconds. Month-end reports take several minutes.
- Workers do not crash in the scope of this model; the scheduler runs every runnable worker.
- A dropped result is not logged; the report simply never appears.

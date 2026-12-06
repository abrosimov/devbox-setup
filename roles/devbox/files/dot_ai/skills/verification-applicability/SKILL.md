---
name: verification-applicability
description: >
  Decides and records how far up the verification ladder a design goes: ordinary tests (rung 1),
  property-based and scenario tests (2), a model-checked formal model in TLA+ or Quint (3), a
  machine-checked proof (4). Use when asking whether a design, saga, protocol or state machine
  needs a formal model, whether tests are enough, which rung or notation fits, what a mistake
  would cost, or when `verification_decision.md` is missing, stale or overruled. Not for writing
  or running a model: that is `tla-plus` or `quint`.
problem: "Whether to model is decided from structure alone and never recorded, so cheap designs get models, costly ones get tests, and nobody can say why."
related: [tla-plus, quint, fuzzing-applicability, formal_model_writer, domain_modeller, implementation_planner]
---

# Verification applicability

Return a rung with its tool and time-box, a named missing input, or a reasoned "no model", as the
record `verification_decision.md` (§6), written before any model is. This text describes the
method. Whoever performs it (§1) writes the record; the record is of that one performance and
shows what was decided and on what grounds, not that the design is sound.

| Rung | Means | Finds |
|------|-------|-------|
| 1 | Types, linters, example tests | What an author thought to try |
| 2 | Property-based and scenario tests, stateful ones included | Edge cases of a rule over generated inputs and command sequences |
| 3 | A formal model run through a model checker | Interleavings, partial failures and orderings no test schedules |
| 4 | A machine-checked proof | Every instance, for the one invariant proved |

"The owner" below is the person who answers for the design and accepts decisions about it; by
default the user.

## 1. When, and who performs it

- Perform it when a design exists (a domain model, a protocol description) and no record covers
  it, before planning. A record is reused while every entry of its `design_sources` still has
  the commit or sha256 recorded; a new session is no reason to repeat it. When a source changed,
  reassess what the change touches.
- **Screen** (§3): performed by the session that coordinates the work. It writes no model, so
  neither answer gains it anything.
- **Assessment** (§4): performed by the `formal-model-writer` agent, dispatched to decide only:
  it writes the record and stops.
- **Writing a model** is a further dispatch, made after the record exists and says rung 3. A
  brief that asks for the decision and the model together still gets the record first, and the
  model only where §5 lets it start.

## 2. The two inputs: cost of error, then structure

Answer cost first. An assessor who has already seen an interesting state machine finds a cost
that justifies modelling it.

**Cost of error**, per named failure (what goes wrong, in domain words):

| Class | The failure is |
|-------|----------------|
| `low` | Noticed in test or undone by a redeploy |
| `medium` | Bad data, repairable, bounded reach |
| `high` | Money, loss, authorisation, safety, or state that cannot be recovered |

The three classes are a default the owner may redefine. Source, strongest first, recorded with
the class:

| Source | Standing |
|--------|----------|
| `owner` | The owner's words, quoted |
| `spec` | The specification says what the failure costs |
| `severity column — not owner-stated` | The `Severity` column of the domain model's invariants table: `critical` and `high` read as `high`, `medium` as `medium`, `low` as `low`. Whoever filled the column stated it, usually an agent; it is a default input, and §5 treats a rung it alone lifts as resting on an assumed cost |
| `assumed — proposed` | The assessor's own reading |

**Structure**, each signal cited by file and line:

| Signal | Yes when |
|--------|----------|
| Concurrency | Two or more actors update shared state without one serialising lock |
| Distribution | State lives on more than one node, or messages can be lost, duplicated, reordered |
| Failure handling | Crash, restart or partial failure must leave an invariant intact |
| Multi-step protocol | A transaction, handshake, saga or workflow spans several messages or commits |
| Quantity under races | Money or inventory must never go negative or be double-spent |
| Non-trivial state machine | More than four states (a default, not a law), or transitions that depend on other aggregates |

| Class | The design is |
|-------|---------------|
| `S0` | Sequential, or one writer: no signal, or the state machine alone |
| `S1` | Rich relational constraints with one writer (permissions, configuration, schema) |
| `S2` | Interleaving on shared state, or several steps with partial failure, inside one store |
| `S3` | Distributed: the Distribution signal holds |

## 3. The screen

Write down the cost class of each failure with its source, then five yes/no answers from the
design artefacts:

1. Is the cost `high` for any failure, or given by no source? (The screener's own reading is not
   a source.)
2. Concurrency, or a quantity under races?
3. Distribution, or failure handling?
4. Multi-step protocol?
5. Relational constraints (`S1`), or a business rule with edge cases?

Cleared when answer 1 is no and either every cost is `low` or answers 2 to 5 are all no: these
are the cells of §4's table that say rung 1. Write the short record (fields 1 to 4 of §6, the
five answers, `cleared: rung 1`) and report it in one line. Otherwise: the assessment. The
screen gives no other answer and names no tool.

## 4. The assessment

Read the default from the table, then apply the three tests.

| | `low` | `medium` | `high` |
|---|---|---|---|
| `S0` | 1 | 1; 2 where a business rule has edge cases | 2 |
| `S1` | 1 | 2 | 2 against a reference model, or 3 in a small scope; fill `notation_gap` |
| `S2` | 1 | 2, stateful property tests | 3 |
| `S3` | 1 | 3, time-boxed, safety only | 3; whether one invariant is proved is the owner's question |

1. **Scenarios.** Write them before anything else is chosen (field 6): what the design must
   forbid and what it must allow, in domain words. Walk each `must_allow` scenario through the
   design's commands and preconditions. One the design as written cannot perform is a finding
   made by reading: report it first, as a question to the design's author; the answer is then
   `missing information` and the rung is decided again when the source changes. Only when
   the brief asks for a model all the same does the record say rung 3 "to show the finding",
   class `thinking aid`, with the finding stated first as found by reading.
2. **Rung below.** The named scenarios can always be written as tests. State which executions of
   the same failure a test written from them would not schedule, and why those are plausible in
   this design (which actors interleave, which message is redelivered, which step fails half
   way). If the named scenarios are the whole class, go down a rung.
3. **Proportion.** State a time-box in two parts, the writer's run budget and the reviewer's
   minutes for the packet, that the cost class justifies. Not justified, or no reviewer has the
   minutes: go down a rung and say what stays uncovered.

No published criteria support the cells of the table; it is a default, and the tests lean
downward because most systems are served by rung 2. The `outcome` field collects what a later
revision of the table needs.

**Rung 3 has a class.** `evidence`: a reviewer who owns the design is named and the scenarios
are named by the owner. Otherwise `thinking aid`: the model may find flaws, and no invariant is
reported as checked by it.

**Tool.** The set is closed: TLC, Apalache and TLAPS for TLA+, and Quint, as far as the
pre-flight of the `tla-plus` and `quint` skills finds them installed. Quint when every property
is safety, TLA+ otherwise. When another notation would fit better (Alloy for relations, P for
message machines), fill `notation_gap` and answer inside the set or with a lower rung; never
report a result from a tool outside it.

**An answer below rung 3 says which kind it is**: a justified negative (the tests above went
down); missing information (what, and from whom: a question in `model_requirements.md`, and the
work may continue on an assumption marked `proposed`); or an unsupported technique (the rung
that fits needs a tool outside the set).

## 5. Who decides

Defaults the owner may change. A run is **unattended** unless the dispatch says a person is
present to answer; an assessor that must wait stops and returns the question to the session
that dispatched it.

| Situation | Decided by | The owner's part |
|-----------|------------|------------------|
| The screen clears to rung 1 | The screening session | One report line |
| Rung 1 or 2 at `low` or `medium` cost | The assessor | A report line; may overrule |
| Rung 3 at `medium` cost | The assessor; a model may be written, as a thinking aid | A report line; the card of the next row is offered, and with a named reviewer is what makes the model evidence |
| Any answer at `high` cost | Attended: waits for the owner. Unattended: the record stays `proposed`, a model may be written only as a thinking aid, and nothing cites the record or the model as evidence | Accepts on one card: cost class, scenarios, rung |
| A cost from `severity column` or `assumed` alone, where the next class down gives a lower rung | Attended: the assessor asks once, naming the rung each class gives. Unattended: as the row above | States the class |
| Rung 4, or a notation outside the closed set | Never the assessor | Only the owner |

- **Acceptance** is the owner's own words, copied into `status` with the date by the session
  that received them. The assessor never writes it on its own judgement, and an approval of
  something else ("looks fine", a go-ahead for the plan) is not an acceptance.
- **Overrule**: one line from the owner, in either direction, copied into `status` the same way
  with the reason if given. The fields of the new rung are then filled, and the assessor's
  earlier reasons stay as written beside them. The assessor states a disagreement once, in one
  sentence, and follows.

## 6. The record

`verification_decision.md`, beside the design's other working records. One heading per field, in
this order; a field that does not apply says `n/a` and why.

| # | Field | Content |
|---|-------|---------|
| 1 | `subject` | The design decided on, in one line |
| 2 | `design_sources` | Each path read, with its commit or sha256 |
| 3 | `status` | `proposed`; `accepted by <who> on <date>: "<their words>"`; `overruled by <who> on <date>: "<their line>"`. With `performed_by` (who screened, who assessed) and the screen's five answers |
| 4 | `cost_of_error` | Per named failure: class and source (§2) |
| 5 | `structure` | Class, with file and line for each signal that holds |
| 6 | `scenarios` | `must_forbid` `F-n` (at least one; two at rung 3), each naming the failure of field 4 it realises, and `must_allow` `A-n` (at least three at rung 3); every one `named by owner` or `drafted — proposed` |
| 7 | `rung` | 1 to 4, or `not decided: missing information`; below 3, the kind of answer (§4) |
| 8 | `rung_below_reason`, `rung_above_reason` | The first from rung 2 up (test 2); the second when the cost is `medium` or `high` and the rung is 1 or 2 |
| 9 | `tool`, `time_box` | From the closed set; the two-part box of test 3 |
| 10 | `notation_gap` | `none`; or the notation, the structure that calls for it and what the substitute cost; after a validity review, whether the reviewer could judge the packet |
| 11 | `covers`, `does_not_cover` | Carried word for word into the model's README |
| 12 | `assurance_class` | Rung 3: `evidence` or `thinking aid`; the reviewer; the replay route (`none: the record expires when code lands`, `tests in <language>`, `trace validation`) |
| 13 | `routing` | Who receives what (§7) |
| 14 | `validity` | `unconfirmed`; or `confirmed by <who> on <date> for model digest <d>` with the reviewer's verdict per scenario, as `tla-plus` §11 says who writes it and from what |
| 15 | `revisit_when` | The change that makes the record stale beyond a changed source |
| 16 | `outcome` | After delivery: flaws the chosen rung found, flaws that escaped it, time against the box, the owner's minutes, `retrospective: yes` or `no` |

`accepted` (field 3) is the owner's agreement to cost, scenarios and rung; `confirmed`
(field 14) is a reviewer's judgement of a model. Neither stands for the other. Fields 6 and 8
are the ones a reader can refute; a rung without field 8, or a cost class without its source,
is not a decision.

## 7. What follows

| Answer | Next |
|--------|------|
| Rung 1 | Nothing further |
| Rung 2 | `routing` lists the `must_forbid` scenarios and the named properties as tests to be written |
| Rung 3, thinking aid | A model is written; findings go to the domain modeller and architect; its report opens "thinking aid: no invariant is checked by this model" |
| Rung 3, evidence | A model is written; its results stay "in an unconfirmed model" until field 14 is filled |
| Rung 4 | A question to the owner. Inside the set only TLAPS on an invariant Apalache found inductive. A verifying language (Dafny, Verus) verifies code, not a design: a question about the implementation language for the architect, and no model decision |
| Missing information | The question is asked; other work may continue on the `proposed` assumption |

---
name: tla-plus
description: >
  TLA+ toolchain: TLA+/PlusCal specs, TLC, Apalache, TLAPS, trace validation. Use when deciding
  whether a design needs a formal model, encoding invariants, choosing a checker, triaging a
  counterexample, or when safety, liveness, refinement or model checking is mentioned.
problem: "Formal models get written as prose or as specs nobody runs, with no record of which invariants a check covered and under which bounds."
related: [fpf-thinking, domain_modeller, formal_model_writer, quint]
---

# TLA+ Toolchain

Installed under `~/.local/share/tlaplus/<tool>/` (Java from `temurin@21`): `tla2tools.jar`
(`$TLA2TOOLS_JAR`: SANY, TLC, PlusCal), `communitymodules/CommunityModules-deps.jar` (`Json`,
`IOUtils`), `apalache-mc`, `tlapm`. Whether a model is written, and which notation and checker it
gets, is decided by §1; Quint has its own skill (`quint`).

## 1. Decide whether to model

By default there is no model and nothing is written. A model is considered only when the design
text shows both of the following, each by a sentence quoted from it:

1. **A shape**:
   - several things (processes, services, timers, people) acting on their own on state one rule
     covers (support: moderate);
   - a multi-step operation that can stop half-way (moderate);
   - a guarded lifecycle nobody can vouch for (weak; with few states it gets a table, no tool);
   - a rule that must hold for every arrangement of who has what: say "no tool here" in one line
     and propose no model.
2. **A consequence**, in a sentence showing one of these categories (the names are categories,
   not words to find in the text): harm that cannot be put back, or a result wrong with no error,
   opens the gate alone; nobody looks, or much will rest on it, counts only together with one of
   those two. These are starting levels, to be revisited after the first uses.

With both, add one sentence: "the flaw a model could show is …; found late it would cost …".
Else reply with one line, write nothing, and stop: "better served by tests — not here" (one
actor in a fixed order, or the idea lives in code), "prototype first" (the rule cannot yet be
stated), or "no model — this is a question of latency/load/cost, which no tool here answers". No
numeric threshold decides any of this. A model covers a part of the design, never the whole; name
the part. A model written by someone else, handed in with a request to check it, skips the gate;
the switch and §10 still apply.

**Switch**:

- Behaviour: a Quint model of one interaction (`quint` skill), the default notation for a new
  model unless the owner names one.
- Interleaving, an operation left half-finished, a possible stop, or harm that cannot be put
  back: an exhaustive or bounded check as well, TLC (on the generated module for a Quint model),
  `quint verify`, or Apalache bounded on a TLA+ model. The simulator samples; its pass alone is not a result (it said
  "ok" on a deadlocking model).
- "Must eventually": TLC on the generated module; any property under fairness, a TLA+ model
  (daidalos D-078).
- A property for every size (unbounded parameters): only on the owner's word, TLAPS on the TLA+
  model, with Apalache's counterexamples to induction at a fixed size used to find the invariant
  first (§7).
- Not the formal model writer's: P (no checking result beyond TLC and Quint), proofs about code,
  testing techniques, except trace validation (§8) when the plan asks for it.

## 2. Inputs and the link to prose

Read `domain_model.md` (invariants `INV-n`, commands with pre/postconditions, state machines) and
`domain_analysis.md` (constraints, invalidated assumptions). Each property in the spec is tied to
the note that states its invariant by a kadmos code anchor on the line above it
(`standards/code-anchors.md` of the project's vault, present when the repository root has
`.vault-root`):

```tla
\* ariadne-kadmou[orders-paid-implies-ordered|evidences|kadmos://oikos/invariants/INV-00001-paid-implies-ordered.md#Statement]
PaidImpliesOrdered == \A c \in Customers : c \in payments => orders[c] /= <<>>
```

- Slug: lowercase kebab-case, unique in the repository, prefixed with the spec name. Relation:
  `evidences` for a spec property, `tests` for a property-based or trace test, `implements` for
  code. Reference: the `kadmos://oikos/<path>.md#<heading>` of the note; read the vault for it,
  never invent a path.
- If the note carries `anchored_by`, add the slug (the field is exact when present).
- The page's claims (§10) carry these slugs. Without a vault they carry `INV-n` ids and the page
  says so in its first line.

Every gap is a question in `model_requirements.md` addressed to its owner: business meaning to
the domain-expert, missing invariants and transitions to the domain-modeller, environment faults
and fairness to the architect. Ask, in order: safety (what never happens), liveness (what
eventually happens, under which fairness), environment (crash-stop, crash-recovery, loss,
duplication, reordering, clock skew), bounds (actors, keys, retries, messages). Continue with the
answer the model assumes, marked `proposed`; a `proposed` property is never reported as verified.

## 3. Spec rules

- `TypeOK` is the first invariant in every configuration. Write it so both TLC and Apalache
  evaluate it: no `\in Seq(S)`, which TLC evaluates and Apalache does not; bound sequences by
  `Len` and element membership.
- Every variable is in `vars`; every action ends with `UNCHANGED` for what it leaves alone.
- Actions are named after domain commands, properties after the invariant they encode. A name
  that promises more than the predicate says (`NoDoublePayment` over a set) is a defect.
- Constants are assigned by the `.cfg` (TLC) or `CInit` (Apalache); the spec never hardcodes them.
- Fairness only where a liveness property needs it, per action (`WF_vars(Ship(c))`), and the
  page says which.
- WF when the action stays enabled continuously until taken. SF only when it is enabled again
  and again but not continuously (a lock others keep taking), and only after WF is shown
  insufficient: SF is the stronger assumption, so a spec that needs it assumes more.
- Fairness is an assumption the implementation must honour: an unfair mutex or scheduler makes
  an SF assumption false and the proof void. The page lists each fairness assumption, the
  action it covers and who confirmed the implementation meets it (the architect), else `proposed`.
- Never put fairness on an environment failure action (crash, message loss, reorder): it would
  force faults to happen or to stop. Recovery liveness needs an explicit assumption instead,
  e.g. "a message resent for ever is eventually delivered", stated as an assumption on the
  page and owned by the architect.
- No `CONSTRAINT` the guards already imply; liveness under a `CONSTRAINT` is advisory only.

## 4. Choose the checker

| Need | Tool | Gives | Does not give |
|------|------|-------|---------------|
| First feedback on safety and liveness | TLC, small instance | Counterexample in minutes | Anything beyond the instance |
| Liveness with fairness | TLC | `~>`, `[]<>` with WF/SF | Large instances |
| Safety beyond a handful of constants | Apalache bounded (`--length`, `CInit`) | A constant family per run | Beyond `--length` steps |
| Safety for every reachable state, on the owner's word (§1) | Apalache inductive invariant | No step bound, for the instances `CInit` admits | Other parameter values (only TLAPS covers all); finding the invariant is the work |
| A citable proof, on the owner's word (§1) | TLAPS on the inductive invariant | Machine-checked | Expensive; one or two invariants |
| Algorithm with loops and locks | PlusCal, translated | Readable to engineers | Coarse labels hide interleavings |
| Abstract and detailed spec | Refinement (`INSTANCE`, `Spec => A!Spec`) in TLC | Detail keeps the guarantees | Needs a mapping |
| Implementation exists | Trace validation (§8) | The logged executions are behaviours of the spec | Any execution not logged; that the code does what the spec allows elsewhere |

Ladder: TLC small instance → Apalache bounded with `CInit` when one instance is not enough; the
inductive invariant and TLAPS only for a property for every size, on the owner's word (§1).
Budgets: a TLC run stops at thirty minutes or fifty million distinct states and reports the
partial result; inductive strengthening stops after six rounds (both are defaults). Record every run's command,
instance, distinct states or length, time and outcome as the tool printed them.

## 5. Run

Layout: `<Spec>.tla` (the specification), `MC<Spec>.tla` + `.cfg` (TLC instance: constants,
`Permutations` for symmetry), `Apa<Spec>.tla` (Apalache entry: `CInit`, assignable invariant,
`EXTENDS Apalache`; SANY cannot resolve that module, so keep it out of the TLC files),
`Trace<Spec>.tla` + `.cfg` (§8), `README.md` with every command.

```bash
CP="$TLA2TOOLS_JAR:$HOME/.local/share/tlaplus/communitymodules/CommunityModules-deps.jar"
java -cp "$CP" tla2sany.SANY Spec.tla                                       # parse
java -cp "$CP" pcal.trans Algo.tla                                          # PlusCal → TLA+
java -XX:+UseParallelGC -cp "$CP" tlc2.TLC -config MCSpec.cfg -workers auto -noTE -cleanup MCSpec.tla
java -cp "$CP" tlc2.TLC -config MCSpec.cfg -simulate num=1000 -depth 50 MCSpec.tla   # when BFS is too big
apalache-mc typecheck ApaSpec.tla
apalache-mc check --cinit=CInit --inv=Safety --length=8 --out-dir="$(mktemp -d)" ApaSpec.tla
tlapm Spec.tla
```

`.cfg` keys: `SPECIFICATION`, `CONSTANTS` (model values or sets), `INVARIANTS`, `PROPERTIES`,
`SYMMETRY` (never with a temporal property: TLC warns that it can miss violations; with
invariants only it is sound), `CHECK_DEADLOCK`, `POSTCONDITION`. TLC
flags: `-deadlock` turns deadlock checking off, `-coverage 1` prints action coverage (zero
coverage is a dead action), `-dump dot out.dot` draws small graphs. A TLAPS proof is the standard
`Init => Inv`, `Inv /\ [Next]_vars => Inv'`, `Inv => Safety`, `QED BY ..., PTL DEF Spec` with
`EXTENDS TLAPS`; prove only an invariant Apalache already found inductive.

## 6. Apalache specifics

Apalache refuses a module with an unannotated constant or variable (`typecheck` exits 255,
`Expected a type annotation`); the rung has then not run. Annotate every `CONSTANT` and `VARIABLE` on the line before it (`\* @type: Set(Str);`); types are
`Int`, `Bool`, `Str`, `Set(T)`, `Seq(T)`, `A -> B`, `<<A, B>>`, `{ f: Int }`, operators
`(Int, Str) => Bool`. Operators are inferred; annotate one only when `typecheck` asks. Model
values from a `.cfg` are strings. `CInit` constrains constants symbolically
(`Customers \in SUBSET {"c1","c2","c3"}`), which is how one run covers a family.

| Construct | Apalache | Use instead |
|-----------|----------|-------------|
| `a..b` with a bound that is not a literal (a `CInit` constant fixed by `\in`) | unsupported | fix that constant with `=` in `CInit` |
| `--init=P` where `P` does not assign every variable with `=` or `\in` | fails | an `ApaTypeOK` written as assignments: `f = [x \in S |-> Gen(n)]`, `s \in SUBSET S` |
| `CHOOSE` | unsupported | `Guess(S)` when any element will do; folds for a deterministic pick |
| `RECURSIVE`, recursive functions | unsupported | `ApaFoldSet`, `ApaFoldSeqLeft` |
| `Seq(S)` as a set, quantification over `Nat`, `Int`, `Seq(S)` | unsupported | `Gen(n)` with a length bound; ranges |
| `Reals`, string operations beyond `=`, `ENABLED`, `TLCGet`, `Permutations` | unsupported | integers scaled; model values; TLC |
| `SYMMETRY`, `CONSTRAINT`, `POSTCONDITION` in `.cfg` | ignored | nothing (bounded steps) |
| `ASSUME` | unreliable | put every constant constraint in `CInit` |
| Temporal properties (`--temporal`) | never check one | TLC (see below) |

**Never check a temporal property with Apalache.** Measured on Apalache 0.62.4: with fairness it
stops with `Handling fairness is not supported yet!`; without fairness it reported no violation
for a property TLC shows violated, because it looks for a loop only among the spec's own steps,
with no stuttering, to a bounded depth. A "no violation" from Apalache on a temporal property is
not a result: never report it, rerun on TLC.

Output goes to `_apalache-out/` or `--out-dir`: `violation<N>.tla` and `violation<N>.itf.json`.
ITF is untagged JSON; `proto/apalache/itf/v1/itf.proto` is the typed contract a converter maps it
onto, with conformance vectors next to it.

### Liveness runs

- **Paired run**: every liveness property is checked twice on the same instance. Without its
  fairness it must FAIL with a lasso; with it, it must HOLD. A property that holds without
  fairness is vacuous or trivially true; one only ever seen to hold has not been shown to be
  checked at all. Report both runs side by side.
- **Bounded response** is the cheaper alternative to `~>`: "within N steps" over a step counter
  is a safety property, so TLC, Apalache and the inductive-invariant rung all cover it. Cost: N
  must be chosen and defended, the counter enlarges the state space, and the property is
  stricter than `~>` (it fails on a slow but fair run). Use it when unbounded liveness cannot be
  checked at the instance size; say on the page that it is not `~>`.

## 7. Inductive invariant

1. `IndInv == TypeOK /\ Safety`, in the Apalache-assignable form of §6.
2. Base: `--init=Init --inv=IndInv --length=0`. Step: `--init=IndInv --inv=IndInv --length=1`.
3. A step counterexample starts from an unreachable state: add the conjunct the spec maintains
   that excludes it, rerun.
4. `--init=IndInv --inv=Safety --length=0`, then TLC on the small instance with `IndInv` as an
   ordinary invariant (catches a conjunct too strong to be true).

## 8. Trace validation

A behaviour log of the implementation replayed against the spec by TLC. It is a verification
fixture: not an OpenTelemetry trace, never the service logger or the telemetry pipeline.

- **Schema**: a protobuf `Event` with a `oneof action`, one member per spec action carrying its
  arguments, an optional `Snapshot` of spec variables, `node` and `seq` for distributed logs
  (`proto/<spec>/trace/v1/trace.proto`). On disk one protojson object per line, because the
  `Json` module reads it. protojson: field
  names lowerCamelCase; scalars and repeated fields at their default are omitted (ids start at 1;
  guard snapshot fields with `\in DOMAIN`); a set message is written as `{}`; 64-bit integers
  become strings, so anything TLC compares is 32-bit. `buf lint` always; `buf breaking` before a
  change lands.
- **Contract** `trace_contract.md`: one row per action — `oneof` member, spec action, arguments,
  code point, emitted when (at the commit point, never before) — plus abstraction rules. The SE
  writes the emitter from it: own package, off by default, enabled by `TRACE_PATH`.
- **Trace spec**: `Trace == ndJsonDeserialize(IOEnv.TRACE_PATH)`, a line index `l`,
  `IsEvent(name) == l <= Len(Trace) /\ name \in DOMAIN Trace[l] /\ l' = l + 1`; an argument on the line fixes the step, a missing one is chosen with
  `\E`; `POSTCONDITION TraceAccepted` with `TLCGet("stats").diameter = Len(Trace) + 1`;
  `CHECK_DEADLOCK FALSE`. A rejected trace names the first unmatched line.
- **Scenarios**: happy path single and concurrent (three actors by default), each admitted failure injected
  once, restart. Report accepted, rejected, and actions never exercised.

| Artefact | In git | Edited |
|----------|--------|--------|
| schema, contract, trace spec, `.cfg`, labelled fixtures in `traces/` | yes | yes |
| harness recordings, counterexamples | no (`.runs/`, `_apalache-out/`) | never |
| a recording or counterexample attached to a finding | yes, next to the page, with scenario, commit, date | never |

## 9. Counterexample triage

| Class | Evidence | Action |
|-------|----------|--------|
| Spec error | The step is forbidden by the real design (missing guard, wrong `UNCHANGED`) | Fix the spec, rerun, note it |
| Abstraction too coarse | Possible only because a detail was abstracted away | Refine for that detail, record it |
| Environment assumption | Needs a fault the owners ruled out, or one they did not | Question to the architect |
| Design flaw | A legal execution of the design as described | Blocker to domain-modeller and architect as a story, trace as appendix |

**Reading a liveness counterexample.** It is a lasso: a finite prefix and a loop that repeats for
ever. TLC prints a trace ending in `Back to state N` (the loop starts at state N) or in
`Stuttering` (the system stands still for ever in the last state). Check, in order: (1) in the
loop, is some action of the property enabled and never taken? Then fairness is missing or too
weak (WF vs SF, §3). (2) Is nothing enabled in the loop or at the stutter? Then it is a stall
or deadlock of the design: rerun with deadlock checking on (without the `-deadlock` flag) to
tell them apart, and classify it as a design flaw. (3) Does the loop contain a fault action? Then it is an environment
assumption. Never add fairness just to remove the lasso without asking which of these it is.

Never weaken a property to make a run pass; never edit tool output.

## 10. Admission and the page

A result counts only when every property fails on a deliberately broken variant of the model (for
liveness, the paired run of §6); every mechanism is reached by a witness scenario, a run that
ends in a state where the mechanism has acted (TLC: an invariant stating the state is never
reached, which must fail; Quint: `--observation`; `-coverage 1` only finds dead actions); no property was changed after a violation without the
owner's word; and every result line states how far it reaches (bounds, steps, sampled or
exhaustive). Otherwise the page's first line calls the model a thinking aid, never assurance.

One page per model, in `model_report.md` (one top-level section per model when there are several):

- the decision: the quoted shape and consequence, the flaw sentence, the part modelled, the switch;
- each claim in plain words, linked to its invariant or property by name and `file:line` in the
  model, with the check that ran it (tool, mode, bounds) and its outcome line verbatim; a
  counterexample with its class (§9);
- one scenario per mechanism, step by step;
- a table "model action ↔ design step (quoted)", with a row for each step missing from the model
  and each action the design does not have;
- the broken variants and the property each broke;
- what was not checked: beyond the bounds, assumptions, fairness conditions (§3).

No claim without a pointer into the model and a run record: the command, its bounds and the
outcome lines as printed (the README, §5, holds only the commands). Every number is
copied from tool output.

## Sources

- Lamport, *Specifying Systems* — https://lamport.azurewebsites.net/tla/book.html ; PlusCal
  manual — https://lamport.azurewebsites.net/tla/p-manual.pdf
- Hillel Wayne, *Practical TLA+*; TLA+ Examples — https://github.com/tlaplus/Examples
- TLC options and trace validation — https://docs.tlapl.us ; Cirstea, Kuppe, Loillier, Merz,
  *Validating Traces of Distributed Programs Against TLA+ Specifications* (2024) —
  https://arxiv.org/abs/2404.16075
- Apalache manual and ADR-015 (ITF) — https://apalache-mc.org/docs/ ; TLAPS — https://proofs.tlapl.us
- kadmos `standards/code-anchors.md`, `standards/cross-instance-references.md`

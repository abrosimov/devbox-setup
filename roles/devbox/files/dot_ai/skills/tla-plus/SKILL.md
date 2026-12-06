---
name: tla-plus
description: >
  TLA+ toolchain: TLA+/PlusCal specs, TLC, Apalache, TLAPS, trace validation. Use when encoding
  invariants, choosing a checker, triaging a counterexample, reporting what a run showed, or when
  safety, liveness, refinement or model checking is mentioned. Whether a design needs a model at
  all is `verification-applicability`.
problem: "Formal models get written as prose or as specs nobody runs, with no record of which invariants a check covered and under which bounds."
related: [fpf-thinking, domain_modeller, formal_model_writer, quint, verification-applicability]
---

# TLA+ Toolchain

Installed under `~/.local/share/tlaplus/<tool>/` (Java from `temurin@21`): `tla2tools.jar`
(`$TLA2TOOLS_JAR`: SANY, TLC, PlusCal), `communitymodules/CommunityModules-deps.jar` (`Json`,
`IOUtils`), `apalache-mc`, `tlapm`. Quint is the accepted second language for models whose
properties are safety only (the `quint` skill covers it); a model that needs liveness, refinement
or a proof stays TLA+. The tool set is closed: when Alloy, P or SPIN would fit better, fill
`notation_gap` in the decision record (§1) and model inside the set or not at all, as the record
says; never report a result from a tool outside it.

## 1. Decide whether to model

The decision is made before this skill is used, following `verification-applicability`, and
recorded in `verification_decision.md`: the rung (a model is rung 3), the tool, the time-box, the
scenarios the model must allow and forbid, and the model's class (evidence or thinking aid). No
record, or one whose design sources changed: perform that skill first. A record below rung 3:
write no model.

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
- The coverage table (`INV`, kind, slug, property, status) is the scan of these anchors. Without
  a vault it is written by hand with `INV-n` ids and the report says so in its first line.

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
  report says which.
- WF when the action stays enabled continuously until taken. SF only when it is enabled again
  and again but not continuously (a lock others keep taking), and only after WF is shown
  insufficient: SF is the stronger assumption, so a spec that needs it assumes more.
- Fairness is an assumption the implementation must honour: an unfair mutex or scheduler makes
  an SF assumption false and the proof void. The report lists each fairness assumption, the
  action it covers and who confirmed the implementation meets it (the architect), else `proposed`.
- Never put fairness on an environment failure action (crash, message loss, reorder): it would
  force faults to happen or to stop. Recovery liveness needs an explicit assumption instead,
  e.g. "a message resent for ever is eventually delivered", stated as an assumption in the
  report and owned by the architect.
- No `CONSTRAINT` the guards already imply; liveness under a `CONSTRAINT` is advisory only.

## 4. Choose the checker

| Need | Tool | Gives | Does not give |
|------|------|-------|---------------|
| First feedback on safety and liveness | TLC, small instance | Counterexample in minutes | Anything beyond the instance |
| Liveness with fairness | TLC | `~>`, `[]<>` with WF/SF | Large instances |
| Safety beyond a handful of constants | Apalache bounded (`--length`, `CInit`) | A constant family per run | Beyond `--length` steps |
| Safety for every reachable state | Apalache inductive invariant | No step bound, for the instances `CInit` admits | Other parameter values (only TLAPS covers all); finding the invariant is the work |
| A citable proof | TLAPS on the inductive invariant | Machine-checked | Expensive; one or two invariants |
| Algorithm with loops and locks | PlusCal, translated | Readable to engineers | Coarse labels hide interleavings |
| Abstract and detailed spec | Refinement (`INSTANCE`, `Spec => A!Spec`) in TLC | Detail keeps the guarantees | Needs a mapping |
| Implementation exists | Trace validation (§8) | The logged executions are behaviours of the spec | Any execution not logged; that the code does what the spec allows elsewhere |

Ladder: TLC small instance → Apalache bounded with `CInit` → inductive invariant for the safety
property the owners rank first → trace validation once code exists; TLAPS only on request.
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
  checked at the instance size; say in the report that it is not `~>`.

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
| a recording or counterexample attached to a finding | yes, next to the report, with scenario, commit, date | never |

## 9. Counterexample triage

| Class | Evidence | Action |
|-------|----------|--------|
| Spec error | The step is forbidden by the real design (missing guard, wrong `UNCHANGED`), or the design's owner rejected a witness (§11) | Fix the spec, rerun, note it |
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

## 10. Report

`model_report.md`: decision (the record of §1: rung, class, tool, time-box), why this combination
and where the ladder stopped, coverage table, runs, counterexamples with class, assumptions and
bounds, not covered, the validity packet (§11), trace validation. Every number is copied from tool
output.

A run, its record and a claim about the design are three things. Every reported result carries
one claim line with two independent labels, `<run standing>; model <model standing>`:

| Label | Values |
|-------|--------|
| Run standing | `local exploration`: the tools of this host, with their identity block (below). `image run`: the tool bytes are pinned by an image digest, which the line names. `gate observation`: a run by CI or a gate declared apart from any agent; an agent's own run is never one |
| Model standing | `unconfirmed`, or `confirmed by <who>` once the `validity` field of the record is filled (§11) |

| Write | Only when |
|-------|-----------|
| "no violation found for `<property>` on `<instance or bound>`", with its bound class and the claim line | Always, from tool output. Bound classes: exhaustive on an instance, bounded to depth k, sampled n runs, proved |
| "holds in an unconfirmed model" | The check held and the model is unconfirmed |
| An invariant's status `checked` | The model is confirmed, the record's class is evidence, and the result names its bound class |
| "thinking aid: no invariant is checked by this model", as the report's first line | The record's class is thinking aid |

Never write "verified" or "the design is correct"; never report a host run without its label.

The identity block names the platform and, for each tool that ran, its version as printed and
the sha256 of the file that holds its code, not of a launcher script: `tla2tools.jar` (SANY,
TLC, PlusCal); `apalache.jar`; the `tlapm` binary; for Quint the version it prints, its
`quint_evaluator` and the `apalache.jar` it drives.

A status in the coverage table is one of: `checked` (as above); `holds — unconfirmed model`;
`violated` (with the counterexample's class, §9); `proposed` (§2); `not modelled`.

## 11. Validity: is the model the design

A passing check shows that the model satisfies its properties, not that the model is the design.
The scenarios of the decision record (`must_allow` `A-n`, `must_forbid` `F-n`) were written before
the model; this guard runs them through it and puts the result before a person who owns the
design. None of it needs TLA+ or Quint from that person.

- **Witnesses.** Each `A-n` is a reachability check that produces its trace: an invariant saying
  the scenario's end never happens, expected violated (TLC, Apalache, `quint run`). Every action
  is taken in some kept trace, or is listed **never exercised** (`-coverage 1` shows zero). A
  scenario with no witness, or no variant that reaches it, is listed **not shown**.
- **Broken variants.** For each property, at least one named, plausible design mistake (the lock
  removed, a guard dropped, the acknowledgement sent before the commit), switched by a constant
  or a second configuration so the design's module is not edited, that violates it. Each `F-n` is
  reachable in a variant and unreachable in the design. A property no variant violates is
  reported **unkilled**: nothing shows it can fail.
- **The packet**, a section `Validity packet` of `model_report.md`, in this order: scope and
  non-claims (the record's `covers` and `does_not_cover`); assumptions and bounds; the broken
  variants, then the witnesses, each under its scenario id as numbered steps in domain words with
  the model's values beside them; unkilled properties; never-exercised actions; the digest of the
  model (below).
- **The reviewer's part.** Per scenario one verdict on the steps shown, `legal` (the design
  as intended permits this sequence), `illegal` or `cannot tell`, and what is missing. `illegal` on a witness, or `legal` on a variant's violation, means the model
  is not the design: a spec error (§9). `cannot tell` is a result: the model stays unconfirmed
  and the record's `notation_gap` says whether the rendering or the notation was the cause.
- **Confirmation** is the reviewer's own verdict on every scenario, quoted with the date in the
  record's `validity` field by the session that received it, and bound to the model's
  digest: the sha256 of the `sha256sum` listing, sorted by path in byte order, of the specification, its
  configurations and the kept traces. Any change of the digest returns the field to
  `unconfirmed`, and the next review covers only what changed. The writer of the model keeps
  that state and never writes a confirmation on its own judgement; a general approval, or the
  owner's acceptance of the decision (`status`), is not one. Where a tool has a command that
  approves kept traces (daidalos: `check --update-kept`), running it is the reviewer's act.

The reviewer judges the scenarios shown, not the ones nobody thought of, and a confirmation
records that a review took place, not how closely.

## Sources

- Lamport, *Specifying Systems* — https://lamport.azurewebsites.net/tla/book.html ; PlusCal
  manual — https://lamport.azurewebsites.net/tla/p-manual.pdf
- Hillel Wayne, *Practical TLA+*; TLA+ Examples — https://github.com/tlaplus/Examples
- TLC options and trace validation — https://docs.tlapl.us ; Cirstea, Kuppe, Loillier, Merz,
  *Validating Traces of Distributed Programs Against TLA+ Specifications* (2024) —
  https://arxiv.org/abs/2404.16075
- Apalache manual and ADR-015 (ITF) — https://apalache-mc.org/docs/ ; TLAPS — https://proofs.tlapl.us
- kadmos `standards/code-anchors.md`, `standards/cross-instance-references.md`

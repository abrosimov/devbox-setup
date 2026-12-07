---
name: quint
description: >
  Quint (`.qnt`) typed specification language: writing models, `quint typecheck`, `quint test`,
  the simulator `quint run`, `quint verify` on Apalache, ITF traces, `quint compile --target
  tlaplus`. Use when a model is written or checked in Quint, when choosing between Quint and TLA+,
  or when a Quint run reports a violation, an error or nothing. Not for plain TLA+, TLC, PlusCal
  or TLAPS work: that is `tla-plus`.
problem: "Quint looks like a friendlier TLA+, but its checks stop at safety, and two of its routes report a result that was never computed."
related: [tla-plus, formal_model_writer]
---

# Quint

Companion of `tla-plus`: the decision whether to model at all (§1), the link from invariants to
prose (§2), counterexample triage (§9), admission and the page per model (§10) stay there and
apply unchanged.

Every fact below was run on Quint 0.35.0 with Apalache 0.62.4 and evaluator v0.8.0 (JDK 25.0.5+8, linux/amd64, network
blocked, 2026-11-28 and 2026-11-30); nothing else was measured. The help of 0.35.0 also lists a
third backend, `veil`; nothing about it was measured, so do not use it. Another version may differ: re-run before relying
on a row.

## 1. Quint or TLA+

`tla-plus` §1 decides whether there is a model and which checks it needs; this table follows it.

| Property asked | Language | Why |
|----------------|----------|-----|
| Behaviour of one interaction: invariants, deadlock, a bounded response as an invariant over a step counter | Quint, the default for a new model | Every check Quint has is sound for safety, and the simulator gives feedback in seconds |
| "Must eventually" | Quint, checked by TLC on the generated module (§4) | Only TLC checks it soundly |
| Liveness under fairness as the main property | TLA+ (D-078) | Only TLC checks it soundly, and Quint reaches TLC only through generated TLA+ with unreadable names (§4) |
| Refinement of an abstract model | TLA+ | A refinement over generated TLA+ breaks on any rename (§6) |
| A property for every size, on the owner's word | TLA+ | TLAPS reads TLA+; a generated module has no `Spec` and unreadable names. An inductive invariant that stops at the checker is Quint's (§2) |

Say on the model's page which language was chosen and why.

## 2. The ladder

| Rung | Command | Gives | Does not give | Measured |
|------|---------|-------|---------------|----------|
| Type check | `quint typecheck m.qnt` | Types and syntax | Any behaviour | 0.8 s |
| Tests | `quint test --main inst m.qnt` | `run` definitions named `...Test` pass, 10 000 samples each; `--match` selects | Coverage of the state space | 2.5 s |
| Simulator | `quint run --main inst --invariant Inv --max-steps 30 --max-samples 10000 m.qnt` | Random runs; finds violations | A proof; temporal properties are ignored | 4.1 s (Rust evaluator), 23.1 s with `--backend typescript` |
| Verify | `quint verify --main inst --invariant Inv --max-steps 18 m.qnt` | Safety up to the step bound, on Apalache; a deadlock is reported (`error: reached a deadlock`) | Anything beyond `--max-steps`; temporal properties (§3) | 29.3 s for 18 steps of a two-process model |
| Inductive invariant | `quint verify --invariant Inv --inductive-invariant Ind m.qnt` | `Ind` holds initially, every step keeps it, and it implies `Inv`: no step bound, for this instance | Other instances; `Ind` must open with an assignment (`x.in(0.to(3))`), else `x is used before it is assigned` | 4.6 s on a one-variable model |
| Reachability | `quint run --observation Reached --max-steps 30 m.qnt` | In how many traces a state was reached: the witness that a pass is not vacuous | That an unobserved state is unreachable | 13 ms |

- `--main` names the module to check; for an instantiated module, the instance
  (`counterLock`), not the parameterised one. An invariant is a `val` of that module, named by
  `--invariant`. `--seed N` fixes the simulator.
- Simulator verdicts: `[ok] No violation found (...)` and exit 0, or the trace from `[State 0]`
  to the violating state, `[violation] Found an issue`, `error: Invariant violated`, exit 1;
  `Use --seed=... to reproduce` is printed either way. Verify verdicts: `The outcome is: NoError`
  and `[ok] No violation found`, or `[violation] Found an issue` and `error: found a
  counterexample`, exit 1.
- Variables of an instance print fully qualified: `counterLock::counter::pc`.
- Choosing `--max-steps`: an `[ok]` says nothing past the bound. Either say why the bound
  reaches every state of the instance, or report "no violation up to N steps". Measured: a
  deadlock of a 3-producer, 2-consumer queue held at 16 steps and was found at 24; the simulator
  at 30 steps and 10 000 samples missed it and found it at 60 steps and 100 000.
- `verify` is slow per step: on a ledger model whose TLA+ twin has 35 distinct states it took
  200 s for 6 steps and gave no result in 290 s for 10. A timeout is not a result. The simulator does not report
  a deadlock at all; only `verify` does.
- `--witnesses` is deprecated in favour of `--observation`.
- `--out-itf dir/f_{seq}.itf.json` into a missing directory crashes the CLI with a Node stack
  trace; create the directory first.
- Ladder: typecheck, tests, simulator; then, where the design has interleaving, an operation
  left half-finished, a possible stop or harm that cannot be put back (`tla-plus` §1), `verify`
  or TLC on the generated module (§4). A simulator pass alone is not a result: report runs, steps
  and seed, and say it proved nothing. Record every command, bound, time and outcome as printed.

## 3. Traps

| Rule | Evidence |
|------|----------|
| Never check a temporal property through Apalache. With fairness it stops; without, it can say "holds" for a property TLC shows violated | `Handling fairness is not supported yet!`, exit 1. Without fairness, `Termination = eventually(allDone)` gave `The outcome is: NoError`, `[ok] No violation found`, exit 0 after 454 s to 20 steps; TLC on the same model: exit 13, a lasso ending in stuttering. Apalache searches only among the transitions of `step`, and that has no stuttering transition |
| Never run `quint verify` with a temporal property where stdin is not a person. Never treat exit 0 alone as a result | Before any temporal property Quint asks `Do you want to proceed with Apalache anyway? (y/N)`. Answered `n`: exit 1, `Aborted`. Stdin at end-of-file (`< /dev/null`): exit 0, only the prompt printed, nothing checked. No flag answers it |
| Do not use `--backend tlc` (its help lists `--tlc-config`, a JSON file; not measured) | It runs a TLC inside `apalache.jar` whose banner is the time of the run, not a build; passes `-deadlock`, so deadlock checking is off; fixed `-workers auto`, 8 GB heap, no `-fp` or `-seed`; every invariant becomes one `q_inv`, so the violation does not name yours; TLC exit codes 12 and 13 become 1; `--out-itf` is accepted and no file is written |
| A violation and a Quint error both exit 1: read the output, not the code | A missing evaluator or Apalache also exits 1; exit 0 is the only code that means a check ran and held, and only for a mode that ran (previous row) |
| Offline, the simulator needs its evaluator installed beforehand | `run` and `test` default to `--backend rust`, a separate binary (`quint_evaluator`, at the version Quint expects) fetched on first use; offline: `TypeError: fetch failed`. Quint finds it only at `$QUINT_HOME/rust-evaluator-v<version Quint expects>/quint_evaluator`; `--backend typescript` avoids it at about five times the time |
| `quint verify` needs the Apalache version this Quint release expects, and nothing else | 0.35.0 expects 0.62.4. Found as a running server (`--server-endpoint`, default `localhost:8822`), else at `$QUINT_HOME/apalache-dist-0.62.4/apalache/bin/apalache-mc` (`QUINT_HOME` defaults to `~/.quint`). Absent, Quint tries to download it. A different `--apalache-version` is a different directory name |
| `quint verify` writes `_apalache-out/` into the working directory | Run it from a scratch directory, or against a server started beforehand |

## 4. TLC on the generated module

The exhaustive check of a Quint model, and the only sound route for liveness, is the generated
TLA+ checked by ordinary TLC. Weak fairness is written in Quint as the antecedent of the property
and survives the generator untouched:

```quint
temporal FairTermination =
  weakFair(step, (pc, counter, lock, tmp, done)) implies eventually(allDone)
```

1. Start the Apalache server first (`apalache-mc server --port=8822`, wait until the port
   answers), then `quint compile --target tlaplus --main inst --invariant Inv --temporal P,Q
   m.qnt > inst.tla`. When Quint starts the server itself, the server's log lines land above the
   `MODULE` line and two compilations of one model differ; against a started server, two
   compilations were byte-identical.
2. Commit the `.tla`. Compile writes no `.cfg`; write it by hand with `INIT q_init`,
   `NEXT q_step`, `INVARIANT` or `PROPERTY` naming the generated operator
   (`counterLock_counter_FairTermination`). There is no `Spec` and no `vars`: fairness lives in
   the property.
3. Run TLC from `tla2tools.jar` with `Apalache.tla` and `Variants.tla` (taken from `apalache.jar`)
   on `-DTLA-Library=<dir>`; without them SANY stops with `Cannot find source file for module
   Apalache`.
4. The `tla-plus` rules apply from here, the paired run included: without fairness the property
   must fail with a lasso ending in stuttering (TLC exit 13), with fairness it must hold (exit 0).
   Report both.

The price: names change (`counterLock::counter::pc` in ITF, `counterLock_counter_pc` in TLC
output), constants become operators fixed in the module (no `CONSTANTS`, strings not model
values), and generated identifiers are unreadable. When liveness is the model's main property,
write TLA+ instead.

## 5. Traces

- `quint run --out-itf` and `quint verify --out-itf` write ADR-015 ITF; a strict ITF reader
  accepted both. Verify's file is Apalache's own, passed through.
- `--mbt` adds `mbt::actionTaken` and `mbt::nondetPicks` and lists each twice in `vars`; a strict
  reader refuses the file. Without it no trace names the action taken. Replay of `--mbt` traces
  against code is not a step of the formal model writer: on real code it caught exactly what a
  hand-written reference model in the test language caught. A project that wants it sets
  `--n-traces` equal to `--max-samples` (the default selection kept only the longest traces and
  dropped every refusal), models refusals as steps, and fails the replay on zero scenarios and on
  an unmapped action.
- The TLC route writes TLC's own dump, not ITF; `--backend tlc` writes nothing (§3).
- Names differ by route and with `--main`; traces of one model from two routes are not comparable
  without a renaming.

## 6. Refinement

Not offered for Quint models. A hand-written refinement module over the generated TLA+ was
checked by TLC, but it binds to generator names (`<main>_<module>_<name>`, `q_init`, `q_step`):
renaming the Quint instance module, or one variable, made it fail at parse time (SANY exit 150,
`Unknown operator`). Route the request to TLA+ (`tla-plus` §4).

## 7. Pre-flight

Before any mode, check what it needs; a missing tool stops that mode and is reported, never
fetched ad hoc.

| Mode | Check |
|------|-------|
| All | `quint --version` prints `0.35.0` (or the pinned version; then the facts above are unverified) |
| `run`, `test` | `$QUINT_HOME/rust-evaluator-v<version Quint expects>/quint_evaluator` exists, else use `--backend typescript` and say so |
| `verify`, `compile` | `$QUINT_HOME/apalache-dist-<version Quint expects>/apalache/bin/apalache-mc` exists, or a server answers on the endpoint |
| TLC on generated TLA+ | `tla2tools.jar`, a JDK, and the two Apalache modules on `TLA-Library` |

A check that cannot run is a gap in the report, not a pass.

## Sources

- Quint documentation — https://quint.sh (not fetched in the spike; the spike's own runs
  are the authority for every row above)
- Apalache manual — https://apalache-mc.org/docs/
- Spike `ws-00039` of the daidalos repository (`spikes/ws-00039/README.md`, `q1.sh` to `q7.sh`),
  run 2026-11-28; decision D-078 (accepted 2026-11-30)

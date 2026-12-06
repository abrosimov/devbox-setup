# Planner detail absent from the candidate specification

Answers: what the planners proposed for carrying out an option, where `05_revised_candidates.md` holds
the rule but not this detail (use: implementing the chosen option).

Kind: planner proposals, not re-reviewed after the revision; present tense means "proposed".
`05_revised_candidates.md` wins on every conflict. Identifier spellings (`~n`, `.n`, `REQ-42.1`) and
names (`product-shaping`, `spec_auditor`, `bounded-context`) are the planners'; what stands is in
`05_revised_candidates.md § 2.3` and `06_acceptance.md § 2.0`. Candidate letters: W, A, P of planner B
are the parents of KN, NE, CP, and D1, D2, D3 of planner D carry the posture, steward and analyst
arrangements (`03_design_space.md § 2`). Marks as in the header of `01_goals.md`; also `[U]`
unverified premise, `[M]` measured by the planner, `[G]` the goals file, `K/` a path in kadmos,
`BIN/` `roles/devbox/files/dot_claude/bin/`. The planner files are superseded by this file and stay
in the tree until the owner approves their removal; each section names its source lines, which are
the same in the tree and in `git show 6800482:"research_notes/Kadmos spec design/<file>"`,
with B = `02_planner_B_prose_first.md`, C = `02_planner_C_meaning_first.md`,
D = `02_planner_D_agents_first.md`.

## 1. Writing rules beyond `05_revised_candidates.md § 2.4`

Source: B 146–216.

**U — unit.**
- U1. A note states one thing a later note could depend on, agree with or contradict separately.
  Split when two statements would be changed, accepted or met independently; keep together what
  cannot be understood apart (a demand and how it would be known to be met). In W and A the
  unit is one demand, one concept, one invariant; in P it is one capability and the demand is a
  paragraph.
- U2. The first paragraph after the title is the statement itself, not an introduction to it. A
  reader who stops there has the claim.
- U3. Length bound: W and A — the note fits one screen (about 40 lines of body); P — at most seven
  demands and about 80 lines, otherwise it is two capabilities.

**S — sentence forms** (none is claimed better by evidence `[G §4]`; they are combined by role). S1 and
S2 differ from `05_revised_candidates.md § 2.4` rule 5 and from the notes in `06_acceptance.md § 2`,
which write `## Demand` and `## Acceptance` and no capitalised modal:
- S1. A demand is one sentence in EARS shape — optional trigger or state, then "the system SHALL
  …" with one response. `SHALL` is written in capitals only in that sentence; `MUST NOT` only for a
  prohibition. No other RFC 2119 word is capitalised anywhere, so a search for capitals finds the
  demands.
- S2. "How we would know" follows under `## Met when`: a fit criterion in one sentence when the
  demand is a quantity ("95 % of invoices are issued within 10 minutes of period close, measured
  over a calendar month"), otherwise one to three Given/When/Then scenarios, one paragraph each,
  each with a block anchor (`^ac-1`). A demand with an empty `## Met when` is incomplete and the
  note may not take `status: accepted`. Acceptance criteria are written here once; a plan refers to
  them by block link and does not rewrite them.
- S3. Marked terms, in the SBVR manner but with Obsidian's means: in the statement sentence every
  word that names a domain concept is a link to that concept's note. A domain word that has no
  note is either given one or is not a domain word. This is what makes "which words carry a
  defined meaning here" visible without typography.
- S4. An invariant is one sentence in the present tense with no modal ("An account has exactly one
  currency."); a definition is one sentence of genus and difference, followed by what it is not.

**L — links.**
- L1, L3, L4 = `05_revised_candidates.md § 2.4` rule 1.
- L2. The display text is the phrase the sentence needs. A bare target is used only when the
  basename already is that phrase. The display text is never an identifier, unless the sentence is
  about the identifier.
- L5. Each note the statement depends on is linked at its first mention in each section; later
  mentions in the same section are plain words. This bounds the noise a session reads.
- L6. The display text does not say more than the target says (CAD-FR-21's point from the other
  side: the words that carry the linked note's claim are the link; the writer does not add a second
  claim of his own under it).
- L7. Inside one vault a link is a wikilink; into another vault it is a Markdown link with a
  `kadmos://` target and the same display-text rule; a note never links into code (D-065, kept).
- L8. A link to a paragraph uses the block anchor (`[[note#^ac-1|the March case]]`); a link to a
  heading is used only for a section as a whole.

**F — frontmatter against prose.** Prose holds everything a reader must read to understand the
statement. Frontmatter holds only what a checker or a query needs and what may change after
landing: kind, lifecycle state, succession, the sort of change, and — per candidate — relations.
Nothing is in frontmatter that the path or the file name already says (the planned
`[[frontmatter-trim]]` asks the same `[F roadmaps/note-kinds/frontmatter-trim.md]`).

Parts of these rules a program can check, and parts it cannot:

| Rule | Checkable by pattern | Left to the author and the reviewer |
|---|---|---|
| L1, L3 | a parenthesis whose content is only links and punctuation; a list item that is only a link | whether the link sits on the right words |
| L2 | display text equal to the target or matching an id grammar | whether the phrase is the right phrase |
| L4 | a level-two section whose non-blank lines are all links | — |
| S1, S2 | exactly one capitalised `SHALL`/`MUST NOT` sentence per demand; non-empty `## Met when` when accepted | whether the demand is one demand and is testable |
| S3 | at least one link to a term note in the statement paragraph | whether every domain word is linked |

## 2. Entering a multi-domain specification

Source: B 310–326. W keeps counter handles and a `bounded_context` field; A puts the domain in the
identifier and the path.

No candidate has an index note, a map of content or a status table (D-020). What a reader uses:

| Reader starts from | W | A |
|---|---|---|
| "what domains are there" | the `domains/` directory | the same |
| a domain | its domain note (purpose, users, neighbours, goals — statements, not a list); the members are the notes whose `bounded_context` links it, shown by Obsidian's backlinks pane `[U]` or a file search for the field value | its domain note; the members are the directory `<home>/<domain>/` under each home |
| one requirement | the note; one hop to each term, decision, open question and goal named in its sentences | the same; the session computes each path from the link text |
| a word | file search `TERM-*-<word>-*`; two hits show the homonym | `vocabulary/*/<dom>.term.<word>.r*` ; the domain is the directory |
| an order of reading | `refines` from general to specific; the domain note's prose names the main capabilities | the same |
| "what is unsettled" | live notes with `status: proposed`; links under `## Open` | the same |

What a session must load to act on one requirement: the requirement note; the term notes linked
in the statement sentence; the decision under `## Why` only if the task
questions the demand; nothing else. The skill says so, so that a session does not load a domain.

## 3. A woven and a trailing link, side by side

Source: B 374–509, two sentences of its example notes.

Woven:

```markdown
When a [[TERM-005-billing-period-billing|billing period]] closes, the system SHALL issue
exactly one invoice for each [[TERM-003-account-billing|account]] that had billable usage in
that period.
```

Trailing, which the rules forbid:

```markdown
At the close of a billing period the system issues one invoice per account that had billable
usage ([[TERM-003-account-billing]], [[TERM-005-billing-period-billing]]).
```

## 4. Ontology budget per feature

Source: C 161–167. `meta_kind` is in no later file.

Per new concept: one definition sentence that starts with its
genus, one example, one counter-example, and a `meta_kind` (kind · role · phase · relator · event ·
value — the OntoClean/UFO question "can an instance stop being this and still exist?"
`[R glossary §4 R; inference]`). Per feature: three to seven competency questions. Not affordable,
in any candidate: upper-ontology alignment, reasoning, numeric congruence levels, a term sheet with
nineteen positions (F.17's own gate: "a desire for a tidy table does not by itself meet the gate"
`[R fpf Q1]`).

## 5. A split, worked

Source: C 380–397. Withdrawn since and not to be built: the `revalidated` field written after landing
(`05_revised_candidates.md § 2.1`) and the `uses` edge (`05_revised_candidates.md § 2.4`); the verdicts
and who gives them are as `05_revised_candidates.md § 2.6`.

**Split, worked.** `billing.account` is found to cover two things. Landed:
`vocabulary/billing/billing.payer-account.md` ("the standing of one payer under one contract: what
is owed and what is paid") and `vocabulary/billing/billing.ledger-account.md` ("a named line of the
general ledger to which charges are posted"); `billing.account` goes to
`graveyard/2027/02/billing.account.md` with `superseded_by` naming both. What happens to the notes
that linked to it:
- `billing.req.refund-window` has `uses: [[billing.account]]` → finding "unsettled dependency".
  The product holder judges: the sentence means the payer's standing → holds → body link and edge
  repointed to `billing.payer-account`, and `revalidated: ["[[billing.payer-account]]"]` added. The
  sentence still reads "the account that was charged"; `account` is in `also` of the new entry, so
  the forbidden-word test of `05_revised_candidates.md § 2.6` passes.
- `map.billing.account--identity.account`: the modeller judges it does not hold as written (the
  loss paragraph speaks of a balance, which only one half has) → successor
  `map.billing.payer-account--identity.account`, old mapping buried.
- `D-012-…`, a record, cited `billing.account` in its rationale → untouched: a record kind
  (`05_revised_candidates.md § 2.2`).
- A test with `// ariadne-kadmou[kadmos://oikos/vocabulary/billing/billing.account.md#Meaning]`
  resolves `stale` `[F D-065 clause 3]`; the code's author re-points it.

## 6. Vocabulary checks

Source: C 471–493. The five checks planner C names, with its mark for what Lynkeus is seen to do;
its typed-target and domain-membership rows are LL and LN5 of `05_revised_candidates.md § 2.8`.

| Check | Rule | Mark |
|---|---|---|
| **circular definition** through the genus; **dangling mapping** | `broader`, `part_of` acyclic; edges resolve | today |
| **undefined term used** — the structural floor under it | `uses` has at least one target (the `uses` edge is withdrawn, `05_revised_candidates.md § 2.4`; the floor then needs a body link to a term) | today (cardinality) |
| **two preferred terms** | the same `term` twice in one domain; a word both in `also` of one entry and `term` of another; `avoid` equal to a live `term` | new (scoped uniqueness across fields) |
| **orphan concept** | an accepted entry with no inbound edge | new |
| mapping whose two ends are in one domain | — | new |

Left to judgement and said so: whether a definition is circular in its wording, whether a word in a
sentence is undefined (the reviewer's C-10 and the maintainer), whether a mapping's grade is right.

## 7. What a consumer loads

Source: D 86–121, 210–279. B3 of the source is `vocab --legacy`, `05_revised_candidates.md § 2.7`.

- **B1 — the brief carries locations.** Every command that starts a role-holder adds one line to
  the brief next to the `Context:` line of `SK/config`:
  `Spec: <path or id of each requirement note in scope>; Domain: <bounded-context note>`.
  The holder opens those notes and follows links one hop. It never globs a home
  `[F SK/config/SKILL.md:80-82 already says "never loads a home wholesale"]`.
- **B2 — a derived vocabulary view replaces the glossary table.** A script in devbox-setup
  (`kadmos_note.py vocab --context billing`) prints, from the live `term` notes of one bounded
  context, one line per concept: preferred term, admitted and forbidden terms, category, the
  note's id, and the first sentence of the definition. It is printed, never stored, so D-020 holds.
  Rough size: 25–35 tokens per concept against 3–8k tokens for a model file `[I, no real file
  measured — U7]`. The reviewer's C-10, the engineers' "use these exact terms" step and the test
  writers read this view; whoever needs a full definition opens that one note.
- **B4 — structured outputs follow.** `se_output.schema.json` `domain_compliance`
  `[F roles/devbox/files/dot_claude/schemas/se_output.schema.json:164-193]`:
  `terms_mapped[]` gains optional `concept` (the term note's id) beside `domain_term`;
  `invariants_implemented[].id` and `requirement.id` take the vault id; both additions are optional
  until migration step M7. `unit_tests_writer` already joins on these fields
  `[F AG/unit_tests_writer.md:230-231 via the note on agents]`.
- **The `show` banner.** For a dependent left undecided (`05_revised_candidates.md § 2.6`), a consuming
  session sees it because the brief is built through `kadmos_note.py show`, which prints
  `UNCONFIRMED: links superseded <P> (successor <S>, change: meaning); blocked by OQ-…` above
  the note.

## 8. Kinds: what each replaces today

Source: D 122–153. The kind list that stands is `05_revised_candidates.md § 2.5`.

| Kind | Replaces today | Cases (D-007) |
|---|---|---|
| `requirement` (new) | `FR-001` blocks, NFR bullets, the expert's constraint rows, the planner's `FR-n`/`AC-n` restatement | `REQ-…` notes in daidalos per CAD-FR-19/CAD-FR-32 `[R read through request files; vault not read — U3]`; the `Need / Requirement / Acceptance` shape of 34 landed requests `[F K/requests/.vault-spec.txtpb]` |
| `invariant` (new) | expert's numbered prose list, modeller's `INV-n` rows | `INV-00017` in daidalos (CAD-FR-32) `[R, U3]`; `INV-n` joins in `se_output` and `tla-plus` `[F]` |
| `term` (declared, empty; extended) | the Ubiquitous Language table; Commands / Events / Actors tables of both agents | declared with zero notes `[F K/vocabulary/.vault-spec.txtpb]`; first note sets the precedent — ahead of cases, marked |
| `bounded-context` (new) | the modeller's `Bounded Context:` sections and context map; the free string `bounded_context` | the modeller template; no vault case — ahead of cases by O4 default, marked |
| `goal` (new) | Personas & Goals, the expert's Quality Metrics table | TPM and expert templates only — ahead of cases; the one kind added for G10 (O6 default: one place, one owner) |
| `decision`, `open-question` (kept) | Key Decisions, `decisions.md`, `D-1` rows, Open Questions, Open Challenges, Blockers | kadmos's own |
| `agent-artifact` working record (kept; CAD-FR-34 pending; it already has a temporary home, `06_acceptance.md § 1.3`) | `research.md`, most of `domain_analysis.md` | `[F SK/config/SKILL.md:91-116]` |

Values proposed: `requirement` carries `kind: functional | quality | constraint`; commands, events,
actors, aggregates and states are `term` notes told apart by `category`.

## 9. Run conventions

Source: D 180–198.

Reused from the branch: the main session commits each run alone with one `Agent-Run` line and
pushes; subagents never touch Git; notes carry `run` and are linked to commits through run ids,
never commit ids `[F SK/config/SKILL.md:103; SK/commit-and-pr-text/SKILL.md:50-95 via the note on
agents; SK/workflow/SKILL.md:304]`. Added:

- `step` gains `specify`, `challenge`, `model`, `revalidate`, `audit`
  (today: `implement, test, review, review-fix, prove-finding` `[F SK/commit-and-pr-text/SKILL.md:88]`).
- Every specification note carries `run` and `authorship: agent | human`. The trailer does not list
  note ids: ids may still be provisional on a branch, the `run` field is not.
- A body may be corrected until the note lands on the default branch; from landing only link
  targets may change (`05_revised_candidates.md § 2.2`) `[F SK/config/SKILL.md:105; K/standards/agent-contributions.md]`.
- **Work machines.** The lean profile is the `work` profile, and on a work machine the vault is a
  directory outside the repository whose commits are left to its owner `[F SK/config/SKILL.md:43,
  :109-111]`. So on a lean machine a specification note is *not* in the branch's commit; "landed"
  means landed in the vault's own repository. Every candidate inherits this; it is the weakest
  point of S6 (§ 13) and is what question В6 of `06_acceptance.md § 5` asks about.

## 10. Roles, authors per kind, hand-offs

Source: D 402–458: planner D's arrangement D1, the parent of A1 in `05_revised_candidates.md § 3`.
Renamed since: `product-shaping` → `product-judgement`, `spec_auditor` → `vault_auditor`
(`05_revised_candidates.md § 3`, `§ 2.7`). The kind × author table omits kinds the roles are said to
write: `04_review_1_distinctions_and_facts.md § R1-F14`. Script subcommands and hooks:
`05_revised_candidates.md § 2.7`. Estimate: the mechanics skill `kadmos-notes` is about 1.5k tokens `[I]`.

| Role (description) | Holder | Decides | Writes | Reads | Reaches the owner | Tools | Lean |
|---|---|---|---|---|---|---|---|
| **product shaper** — skill `product-shaping` + command `/techne-spec` | main session | problem, persona and goal, scope and no-gos, the wording of each demand, acceptance, measures, priority | `goal`, `requirement`; product `decision`s; every `open-question` | owner's words; vocabulary view; linked notes | directly, in the conversation — **0 relays** | the main session's | same skill and command |
| `domain_modeller` (kept, re-scoped) | subagent | which word names which concept, definitions, context boundaries, invariants and their predicates | `term`, `invariant`, `bounded-context`; modelling `decision`s; weaves term links into unlanded notes named in its brief | notes named in `Spec:`; vocabulary view of the context and of neighbours | returns stop-list items with a recommended answer; the main session resolves or asks | as today | deployed `[F core.yml:153-174]` |
| `domain_expert` (kept, narrowed) | subagent | a verdict per assumption with its evidence; nothing about content | one analysis working record per run | notes named in `Spec:`, the goal, owner statements quoted in the brief | as the modeller | as today | deployed |
| research (no new role) | a read-only subagent started by `/techne-spec` when alternatives must be surveyed | nothing | returns a research record; the main session writes it | the web | — | read-only + web | available |
| `spec_auditor` (new, read-only) | subagent, on `/techne-audit spec` and before a branch with supersessions is opened as a PR | nothing; it finds | returns an audit record (findings with ids, each addressed to the author role of the note concerned; draft open questions) | a context's live notes; `dependents` and `vocab` output | through the main session | Read, Grep, Glob, Bash | deployed |
| `architect`, `designer`, `implementation_planner`, API and DB designers | subagents | their own choices | `decision` notes — `architect`, which has no write tool `[F AG/architect.md:4]`, returns a complete note draft and the main session writes it, as it already writes feedback notes `[F SK/agent-communication/SKILL.md:119-124]` | `Spec:` notes | through the main session | as today | not deployed; their decisions are then the main session's |
| `technical_product_manager` | — | — | — | — | — | — | **retired**: its judgement rules move to `product-shaping`, its templates to kadmos templates, its research step to the research subagent |

**Kind × author × profile.**

| Kind | Full | Lean |
|---|---|---|
| `goal`, `requirement` | main session under `product-shaping` | the same |
| `term`, `invariant`, `bounded-context` | `domain_modeller` | the same |
| `open-question` | main session (the only holder who knows what only the owner can answer) | the same |
| `decision` | by subject, one author each: product — main session; modelling — modeller; architecture and design — the role that chose (`architect` by draft) | product and architecture — main session; modelling — modeller |
| working records | the run's holder | the same |

**Hand-offs and what each carries.**

| From → to | Carrier | Question | Settled | Tentative | Locations | Returns |
|---|---|---|---|---|---|---|
| owner → main session | the conversation | — | — | — | — | — |
| main → modeller | brief | name and define the new words; bind the rules | owner statements, quoted; decisions landed in this branch | the draft requirement (not landed) | `Context:`, `Spec:`, `Domain:`, `New words:` | notes written; decisions made with reasons; stop-list items |
| main → expert | brief | which assumptions under these demands lack evidence | as above | the whole draft | `Spec:`, goal note | path of the analysis record; stop-list items with recommended answers |
| notes → planner, engineers, test writers, reviewer | `Spec:` line + `show` output | — | `status: accepted`, no banner | `UNCONFIRMED` / `blocked by OQ-…` banner | paths | — |
| auditor → main | audit record | — | — | findings | note ids | proposals per author role |

## 11. Files changed, in order

Source: D 483–499, 869–882, 1206–1219. Steps are those of `05_revised_candidates.md § 2.10`; the files
are listed only here.

**D1 (posture).**

| Step | Change | Files | After the step every consumer still has |
|---|---|---|---|
| M0 | corrections that are not choices (`05_revised_candidates.md § 2.10` M0) | `SK/config/SKILL.md`, `SK/tla-plus/SKILL.md`, `SK/shared-utils/SKILL.md` | everything as before |
| M1 | kadmos lands its decisions, kinds, templates, standards | (kadmos only) | as before |
| M2 | add the skill, script and hooks; commands pass `VAULT` and `Spec:` to agents (K13) | new `SK/kadmos-notes/`, `BIN/kadmos_note.py` + tests, two hook scripts, `settings.json.j2` + `settings.ai-config.json`, `CMD/techne-domain-analysis.md`, `techne-plan.md`, `techne-design.md`, `techne-api-design.md`, `techne-schema.md`, `SK/config` (Delivery Units table rewritten to point at the vault's templates; `Spec:` line) | legacy files; nothing reads the vault yet |
| M3 | consumers read the vault first and fall back to the legacy file — the shape `code_reviewer` already has, inverted `[F AG/code_reviewer.md:252]` | `AG/code_reviewer.md` (Step 2, C-10 source), `software_engineer_{go,python,frontend}.md`, `unit_tests_writer.md`, `integration_tests_writer_{go,python}.md`, `formal_model_writer.md`, `api_designer.md`, `database_designer.md`, `designer.md`, `observability_engineer.md`, `implementation_planner.md` (stops restating FR and AC), `SK/tla-plus`, `SK/go-observability`, `se_output.schema.json` (optional `concept`, vault ids) | either source |
| M4 | the modeller writes notes; `vocab --legacy` gives unswitched readers the old tables | `AG/domain_modeller.md` (modes, kinds, no `domain_model.md`), its Codex twin `dot_codex/agents/domain-modeller.toml` | notes, or the derived legacy view |
| M5 | the product side: skill, command, expert narrowed, TPM retired, auditor added | new `SK/product-shaping/`, `CMD/techne-spec.md`, `AG/spec_auditor.md`; `AG/domain_expert.md`; delete `AG/technical_product_manager.md`; `CMD/techne-think.md` (route), `techne-guide.md`, `techne-audit.md`, `techne-options.md`; `SK/agent-communication` (pipelines, registry), `SK/workflow` (roster, configuration), `SK/commit-and-pr-text` (`step` values); `CLAUDE_DELEGATION.md`, `CLAUDE_DELEGATION_LEAN.md` (one line each); `roles/devbox/defaults/main/core.yml` (drop the TPM entry; nothing added, the new parts deploy everywhere); `tests/deploy/test_lean_ai_mode.py`; `related:` lists in `designer`, `architect`, `adr_explorer`, `agent_builder` | notes |
| M6 | carry over existing artefacts (S8), one file at a time, by the modeller in an import run | none | notes with their old ids as aliases |
| M7 | remove fallbacks and make the schema fields required; forbid the old names | consumers of M3; `BIN/validate_config.py` `_STALE_PATTERNS` (`PLANS_DIR`, `PROJECT_DIR`, `domain_model.md`) `[F BIN/validate_config.py:632]` | notes only |
| M8 | followers (O12) | `dot_codex/agents/technical-product-manager.toml` removed with its name in `roles/devbox/defaults/main/codex.yml` and `tests/deploy/test_codex_assets.py`; `dot_codex/agents/spec-auditor.toml`; `dot_codex/AGENTS.md:54`; `dot_agy/bin/resolve_context.py` (still emits `PROJECT_DIR` `[R read]`); `dot_claude/README.md:14` | Codex and Antigravity keep working on the legacy view until here |

The steps can stop after any row. M3 before M4 is what keeps every reader of `domain_model.md`
fed; the derived legacy view (`vocab --legacy`) is what lets M4 precede the followers.

**D2 (manager and steward).** M0–M4 and M6–M8 as D1 (the hooks of M2 reduce to the ownership guard plus `check`). M5 differs:
rename `AG/technical_product_manager.md` → `product_manager.md` (broadened, draft output, two
rounds); new `AG/spec_steward.md`; `SK/kadmos-notes` (draft format only); `CMD/techne-spec.md`
(start the manager, relay, start the modeller, start the steward); `AG/domain_expert.md`,
`domain_modeller.md` (drafts); `step` gains `land` besides those of § 9;
`roles/devbox/defaults/main/core.yml` (the manager and the steward must not be in the exclude
list); `tests/deploy/test_lean_ai_mode.py`; `CLAUDE_DELEGATION_LEAN.md`; Codex:
`dot_codex/agents/technical-product-manager.toml` → `product-manager.toml`, new
`spec-steward.toml`, `codex.yml`, `tests/deploy/test_codex_assets.py`; `related:` lists that name
`technical_product_manager` (`designer`, `architect`, `domain_expert`); `CMD/techne-think.md`.
Roughly 50 files.

**D3 (analyst).** M0–M4 and M6–M8 as D1. M5 differs and is the largest of the three: new
`AG/product_analyst.md` (the TPM's and the expert's judgement rules merged, both template halves
dropped — target well under either file's 22 KB); delete `AG/technical_product_manager.md` and
`AG/domain_expert.md`; `AG/domain_modeller.md` (sweep mode); `CMD/techne-spec.md` new;
`CMD/techne-domain-analysis.md` folded into it or left as an alias; `CMD/techne-think.md`,
`techne-options.md`, `techne-guide.md` (routes that name the expert); `SK/adr-review/SKILL.md:171`
and `AG/adr_explorer.md` (`related: domain_expert`); `SK/agent-communication`, `SK/workflow`,
`SK/commit-and-pr-text`; `core.yml` (drop the TPM entry); `CLAUDE_DELEGATION_LEAN.md`;
`tests/deploy/test_lean_ai_mode.py`; Codex: `technical-product-manager.toml` and
`domain-expert.toml` → `product-analyst.toml`, `codex.yml`, `tests/deploy/test_codex_assets.py`,
`dot_codex/AGENTS.md:54`. Roughly 50 files.

## 12. One run traced

Source: D 500–625, arrangement D1 on the full profile, scenario S1 of `01_goals.md § 3`; the note bodies
are not kept. Proposed bound for one note body: about 250 words.

**Owner's words.** «Хочу, чтобы клиенту с просроченным счётом уходило напоминание, но не
заваливать его письмами.»

1. `/techne-spec` in the main session. Context resolves (`VAULT=<repo>/docs`). The session loads
   `product-shaping` and prints `vocab --context billing` (no "account" there; `identity` has one).
   It asks the owner three things in one message: who receives the reminder, how often, by which
   channel. Answers: the billing contact; once, then not again for a week; e-mail only. Asked about
   disputed invoices: "не знаю пока".
2. **Run `billing_reminders/1`, step `specify`, main session.** Writes `goals/GOAL-3.1.md`,
   `requirements/REQ-42.1.md` (words not yet in the vocabulary left plain),
   `decisions/2026/12/D-012-reminders-go-by-email-only.md`,
   `open_questions/2026/12/OQ-007-does-a-disputed-invoice-count-as-overdue.md` with
   `blocks: ["[[REQ-42.1]]"]`. Commit 1:
   `Agent-Run: {"run":"billing_reminders/1","agent":"main","step":"specify"}`.
3. **Run `/2`, step `model`, `domain_modeller` (vocabulary pass).** Brief: `Spec: REQ-42.1;
   Domain: CTX-billing.1; New words: account, overdue`. It sees `identity.account.1`, decides
   billing's is a different concept, writes `vocabulary/billing.account.1.md`,
   `vocabulary/billing.overdue.1.md` and `invariants/INV-9.1.md`, and weaves the three links into
   the still-unlanded `REQ-42.1`. Returns "Decisions made: billing's account is distinct from
   identity's (basis: owner said *клиент*, an organisation; identity's is one login)". Commit 2,
   `"agent":"domain-modeller","step":"model"`.
4. **Run `/3`, step `challenge`, `domain_expert`** (started because the demand rests on an
   unstated assumption). Returns an analysis record: *every account has a reachable billing
   contact* — unvalidated, evidence: 7% of rows in the sample export have none. The main session
   asks the owner; the answer becomes acceptance example `^a4`. Commit 3.
5. The owner reads `REQ-42.1` in Obsidian, says yes; `status: accepted`. PR; the merge is the
   landing.

Sessions: the main one and two subagents. Notes: 1 goal, 1 requirement, 2 terms, 1 invariant,
1 decision, 1 open question, 1 record. Relays for product questions: none.

## 13. Lean-profile walks

Source: D 626–648, 1001–1012, 1327–1336: scenario S6 of `01_goals.md § 3` under each arrangement.

**D1 (posture).**

What is deployed: `product-shaping`, `kadmos-notes`, `config`, the script and hooks,
`/techne-spec`, `domain_modeller`, `domain_expert`, `spec_auditor`; not the planner, the engineers
or `agent-communication` `[F core.yml:153-205]`. The kind × author table is the same as in the
full profile, so steps 1–5 of § 12 run unchanged. What differs:

- **The vault is outside the repository** (`work` profile). Runs 1–3 write notes into it; the
  main session names the paths in its reply and leaves that vault's commit to its owner
  `[F SK/config/SKILL.md:109-111]`. The notes' `run` fields still tie them to the branch's
  commits. Until that vault's commit lands, the notes are drafts and may be corrected.
- **Superpowers.** `CLAUDE_DELEGATION_LEAN.md` sends a feature to `brainstorming`, then
  `writing-plans` `[F CLAUDE_DELEGATION_LEAN.md:7-9]`. One line is added: the design
  conversation starts with `/techne-spec`; `product-shaping` says that while `brainstorming` is
  active its questions to the user *are* the interview, and that what the user approves is
  recorded as `goal` and `requirement` notes rather than restated in a design file. Where
  Superpowers writes its own design document was not checked `[U]`.
- **The engineer is the main session.** It builds from `show REQ-42.1` (about 350 tokens) plus
  `vocab --context billing`, then follows `test-driven-development`; each acceptance block becomes
  a failing test carrying `ariadne-kadmou[kadmos://oikos/requirements/REQ-42.1.md#^a2]`.
- **Weakest point:** on a work machine the `PreToolUse` guard must tell "landed" for a vault that
  is another repository; whether the hooks can do that was not verified `[U]`.

**D2 (manager and steward).** All four agents are deployed, so D2's full-profile trace (D 883–1000) applies, with three differences. The vault is
outside the repository, so the steward writes there and the main session reports the paths; no
branch commit carries the notes (§ 9), and whether the ownership hook can guard that directory is
unverified `[U]`. The planner and engineers are absent: the main session builds from
`show REQ-00042` and the vocabulary view, under Superpowers' `writing-plans` and
`test-driven-development`. And the lean set grows by two agents and keeps the relay — on the
profile that exists because "the agent pipeline is too slow or too costly"
`[F devbox-setup CLAUDE.md, "Lean AI mode"]`. D2 offers no lighter lean path without giving up its
one rule (one author per kind, one landing hand); that is its cost on C9 and C13.

**D3 (analyst).** Deployed: `product_analyst`, `domain_modeller`, `statement_checker`, the skill, script, hooks and
command. D3's full-profile trace (D 1220–1326) applies. Differences: the vault is outside the repository (§ 9), with
the same unverified guard `[U]`; the main session is the engineer and builds from
`show billing.R12` and the vocabulary view under Superpowers' skills; and the relay stays — on a
lean machine the owner still answers a subagent's report through the main session, once. The lean
set is the same size as today's (one agent leaves the exclude list, one deployed agent is merged
away).

## 14. Fallback: one landing role

The fallback named by flip condition F5 of `05_revised_candidates.md § 9.2`: where no Git hook can guard
the vault, one role alone writes into it. Source: D 784–852 (planner D's candidate D2); why it is
not a candidate: `03_design_space.md § 4` N5.

Every specification note carries `origin` (the first `note_id` of the item) and `author_role` (which
role is accountable for the statement). No reader of `origin` is named: `05_revised_candidates.md § 2.4`.

| Role | Holder | Decides | Writes | Reads | Reaches the owner | Tools | Lean |
|---|---|---|---|---|---|---|---|
| `product_manager` (the TPM renamed and broadened) | subagent — or, optionally, the main thread started as this agent, which would remove the relay `[U: that Claude Code can run the main thread under an agent definition was not checked here]` | problem, goals and their measures, priority, scope, the wording of each demand and its acceptance | drafts of `goal`, `requirement`, product `decision`; a research record | owner's words quoted in the brief; vocabulary view | as a subagent: one question report, relayed by the main session — **1 relay each way per round**, two rounds by rule (problem space; review of the drafts) instead of today's three pauses `[F AG/technical_product_manager.md:176-178]` | as today | **deployed** (removed from the exclude list) |
| **`spec_steward`** (new) | subagent | form and admission: handle, placement, link resolution, duplicate or two-in-one refusal, burial, which dependents are affected. **Never the statement**: a draft it will not land goes back to its author with the reason | every note in the specification homes, and the `decision` and `open-question` notes a specification run produces; revalidation and audit records | drafts; the whole of a context when auditing | through the main session | Read, Write, Edit, Grep, Glob, Bash; `globs:` over the vault's specification homes, so the ownership hook denies any other writer `[F CLAUDE_DELEGATION.md:3-11]` `[U for a vault outside the repository]` | **deployed** |

**Kind × author × profile** (author of the statement / hand that lands it; identical in both
profiles because all four agents are deployed in both):

| Kind | Author | Lands |
|---|---|---|
| `goal`, `requirement` | `product_manager` | `spec_steward` |
| `term`, `invariant`, `bounded-context` | `domain_modeller` | `spec_steward` |
| `open-question` | main session | `spec_steward` |
| `decision` | by subject, as § 10 (product: `product_manager`) | `spec_steward` |
| working records | the run's holder | main session, as today |

**Where the mechanics live.** Described once, in two places with different readers: the *draft
format* (about 600 tokens `[I]`) in skill `kadmos-notes`, loaded by every author — one fenced
block per note with `kind`, `title`, `context`, relations by plain name, and a body in which a word
to be linked is written `[[?account|account]]`; and *everything else* (templates, handles, burial,
repointing, checks) in the steward's own agent file, its only reader. The steward uses the same
script (`kadmos_note.py`), so identifiers are still produced, not typed.

**Curation.** The steward in audit mode: the same findings as the auditor of `05_revised_candidates.md § 2.7`, but it can also carry
out what an author decides (create the successor skeleton, repoint, bury).

**Hand-offs.** One more than § 10 on every path: author → steward. It carries the draft blocks, the
owner statements they rest on (quoted), what is settled against tentative (`status` per draft),
the question ("land these; refuse what breaks the form") and returns the landed paths and any
refusals. This is the hand-off the research prices highest `[R the note on roles, option c1]`.

# Planner A — identity and identifiers first (stage 2 of 4)

Stands on `00_owner_brief.md` (including its section 7, the owner ruling received during this
stage) and `01_goals.md`. Three whole candidates are returned. They are not ranked.

**Marks.** `[F path]` fact read in this session · `[R tag]` research finding (file in
`research_notes/Specification and ontology in Kadmos/`, with its own tag) · `[O]` owner statement ·
`[I]` my inference · `[U]` unverified premise, with the test that would settle it. Paths without a
prefix are in `/home/user/kadmos`. `AG/`, `SK/`, `CMD/` are
`roles/devbox/files/dot_ai/{agents,skills,commands}/` in devbox-setup.

**Words.** As in `01_goals.md` §0: note (file), statement (claim), item (what stays "the same
requirement" across notes), concept, term, identifier, path, kind, agent role, skill. One addition:
a **revision** is one landed note that states an item.

## 0. What changed during the work

The owner ruled (`00_owner_brief.md` §7 `[O]`): body immutability stays; the only admitted change to
a landed note is that its links to other notes are repointed to a successor, and repointing is the
occasion of a judgement on whether the note is still valid. I had drafted a candidate that amended
wording in place under a revision counter. It is **dropped**; nothing below relies on in-place
edits, append-only sections or version bumps. The ruling is worked as scenario **S9** in every
candidate. U5/O1 of `01_goals.md` is treated as closed: D-064 intact, D-003 not touched, D-015's
identifier clause is the only revised rule.

## 1. Problem formulations (PSDA.1)

The receiving inquiry is fixed: *what does a reference refer to, and what identifier and path rules
follow*. Formulations that change what is designed:

| # | Formulation | What it makes central | What it changes downstream | Carried? |
|---|---|---|---|---|
| P1 | **The key is mute.** A counter handle says only the kind; fix the grammar per kind. | the identifier string | grammar, minting; leaves "same item" unanswered | partly — it is the id half of every candidate, not a whole one |
| P2 | **The referent is missing.** Nothing names the item across successors; add an item key shared by revisions (jj change id, OpenFastTrace name) `[R identifier_schemes B3, B5]`. | the family of revisions | id carries item + revision; a reference is revision-pinned and its staleness is computable | **yes → candidate 1** |
| P3 | **One carrier does two jobs.** A note is both "the requirement" and "what it says today"; give the item its own carrier that outlives its statements. | the item as a note | references follow the item; revisions are a second note kind | **yes → candidate 2** |
| P4 | **The resolver is missing, not the key** (rival account of K6 in `01_goals.md`). Identity per landed note is right; what is missing is the rule that live notes are repointed and re-judged. | the repoint-and-judge rule the owner has now given | smallest change to kadmos; counters stay, minted by Lynkeus | **yes → candidate 3** (the baseline carried to completion) |
| P5 | The unit is wrong: the item is a paragraph inside a note (in-body atoms, CAD-FR-04). | sub-note addresses | block ids as identifiers | no — blocked by OQ-001, which the owner asked not to design `[R kadmos_entity_model]`; one note = one unit of meaning `[O]` |
| P6 | The mutable part is misplaced: wording should be amendable in place. | mutation modes | cheapest change | no — closed by the owner ruling |
| P7 | Identity belongs to concepts; requirements are statements over a concept graph. | the ontology | glossary first | no — it is another planner's starting position; elements reused in 2.5 |

P2, P3 and P4 are materially plural: they give three different answers to O2 ("does a code anchor
follow the item or stay on the revision"), three different things Lynkeus must compute, and three
different costs of a small change. The stopping rule: a fourth formulation I could construct (date
as the revision marker, "edition ids") changed only the spelling of P2 and was merged into it.

**FPF patterns applied and what each changed.**
- PSDA.1 — produced the table above; kept P4 alive although it contradicts the owner's remark on
  term counters, because it is the rival that the identifier survey supports (OBO, SNOMED keep
  meaning out of ids). PSDA.5 — made me include the baseline-carried-to-completion as a candidate
  and separate supported, proposed and unknown premises per candidate. PSDA.9 — produced the
  "what would flip the comparison" paragraph in section 6.
- B.5.2 / B.5.2.1 — three rivals kept; none promoted; each has a stated implication that a check
  could refute (sections "what would make it fail").
- C.40 — reuse instead of invention: `edge` fields with `inverse` and `sections` already in the
  vault language `[F decisions/.vault-spec.txtpb, katoptron/.vault-spec.txtpb]`; the deliberation
  kind's "root note with notes beside it" `[R identifier_schemes A1]`; the open-question kind and
  its answer template as the owner channel `[F templates/open_question_answer_template.md]`; the
  dropped living-note candidate is kept as a stepping stone only in this sentence.
- C.39 / C.38 — every candidate is worked on the same nine scenarios, at the same scope (vault
  form + agents + Lynkeus demands + migration), with the same premise marks.
- C.32 — each candidate is stated as parts, relations and which part carries which responsibility
  (sections x.1–x.4), with gain, loss and constraint fit, not as a feature list.
- B.5.WN (CC-WN-3, CC-WN-4) — a link must contribute a stated reason to the sentence; this is the
  prose-link rule in 2.2.
- A.7 — the review is section 8; it changed the glossary design (concept ≠ term ≠ note name).

**What FPF's own identifiers show (worked example).** `[F FPF-Spec.md headings]` The ids are
`<part letter>.<number>[.<number>][.<MNEMONIC>]`, plus `:<section>` for a place inside a pattern
(`A.1.STM:4.4`), and each pattern closes with `<id>:End`. Three lessons I use: (1) the id and the
title are separate, so a title is reworded without touching any reference (`B.5.WN` survives any
retitling); (2) a mnemonic suffix (`STM`, `ADR`, `WN`) is a memory aid that makes no claim, so it
may lag behind the title without lying; (3) where a *meaning-bearing name* was the identity
(`U.BoundedContext`), retiring it left every older text citing a dead name `[R fpf_patterns edition
warning]`. So: meaning goes in the title and the body, a mnemonic may go in the id, and a claim
must not. `:` cannot be used in a kadmos file name and `~` and `.` can
`[F .vault-spec.txtpb entry_names: 0x3A excluded, 0x2E and 0x7E admitted]`.

## 2. Common base (part of every candidate; stated once)

These elements do not differentiate the candidates. A candidate is whole as *base + its own
sections*.

### 2.1 Kinds every candidate needs, and where a requirement ends (U8)

- **requirement** — a demand on the product that an observation of the product can show met or not
  met. **decision** — a choice between options about the project, whose content is the reasoning; a
  requirement *rests on* decisions. **standard** — a rule about how notes or work are done. Test
  for a writer `[I]`: "would a test of the product verify it?" → requirement or invariant; "would
  the text be pointless without the rejected options?" → decision.
- **concept** — one meaning in one domain, with its terms. **invariant** — a condition on concepts
  that must hold in every state. **domain** — one small note per domain: what it covers and which
  role is accountable for its vocabulary. A domain is never a directory that holds all kinds
  (D-043 stays); what else carries it differs per candidate (U4).
- `external-feature-requirement` and its 34 landed requests are untouched in all three candidates:
  it stays the kind for a demand one repository files against another `[I]`; O9's permission is not
  used.
- Not added: scenario, work stream, persona, assumption, risk, metric as kinds. No author exists
  for scenarios (`bdd-spec-writer` is named and absent `[R product_vs_spec_writer_roles]`) and no
  case was readable (U3). An assumption is an open question until it is answered.

### 2.2 The prose-link rule (a new kadmos standard, `standards/note-prose-links.md`)

Decided directly in kadmos, taking the content of the proposed CAD-FR-21 `[F requests/…/CAD-FR-21]`:

1. A link sits on the words that name the linked thing or carry its claim; those words are the
   display text. `…returns the amount to [[<target>|the account]] that was charged.`
2. A restated claim followed by a bare link in brackets is not the form. A bare link is right in a
   frontmatter value and in a reference to the note as a note.
3. Display text names; it does not restate. A sentence must stay grammatical with the brackets
   removed (G1 check a).
4. New kinds have no section that consists only of links: relations are frontmatter fields, and
   every frontmatter relation target is also linked once in the body at the words that name it.
   The reverse is not required: a body link without a field is a plain mention.

Point 4 is what makes prose and typed relations checkable against each other in one direction
(T3, K10) without stating a relation word in the prose, which D-065 buried.

### 2.3 Change classes and relations

A successor of a specification note carries `change`, one of `first`, `editorial` (wording only),
`rename` (the preferred term or title changed, the meaning did not), `meaning`, `split`, `merge`,
`retire`. These are F.13's five continuity relations plus "editorial" and "meaning" `[R
fpf_patterns F.13]`. The class is asserted by the author role and is a judgement, not a check.

Relation fields (frontmatter, `edge` with `target_kinds`, `must_resolve`): on requirements
`rests_on` → decision, `blocked_by` → open-question, `uses` → concept, `serves` → goal or decision;
on concepts `kind_of`, `part_of` (within a domain; the two relations FPF and SKOS both keep distinct
`[R glossary_ontology_evolution §2; fpf_patterns]`) and, across domains, one of `same_as`,
`narrower_than`, `broader_than`, `overlaps`, `distinct_from` (SKOS mapping set plus explicit
disjointness, which a homonym needs). Supersession stays `supersedes` / `superseded_by` with
`inverse` as decisions have it `[F decisions/.vault-spec.txtpb]`.

### 2.4 The repoint rule (owner ruling), common part

- A link in a landed note, in the body or in frontmatter, may be changed from a buried note to a
  note reachable from it by `superseded_by`. Only the target changes; display text and every other
  byte of the body stay, exactly as D-062 already words it for a moved note
  `[F standards/landed-note-lifecycle.md]`. This is a new kadmos decision extending D-062, and a
  successor of the standard `landed-note-lifecycle` (the standard is itself a landed note).
- A repoint is made only as the outcome "still valid" of a judgement by the role accountable for
  the dependent note's kind. The candidates differ in what triggers the judgement, where it is
  recorded and what a reader sees meanwhile (S9 in each).
- Code is not a landed note: an anchor is changed by an ordinary code change. Under D-065 an anchor
  carries nothing but the link, so "left on purpose" cannot be written in the anchor; each
  candidate says what it does about that.

### 2.5 Agent-side base

- **One description of note-writing mechanics**, a skill `spec-notes`: frontmatter per kind, the
  prose-link rule, how to supersede and bury, how to ask Lynkeus for an id, the S9 procedure. Its
  text is shipped in kadmos's `distribution/` beside the templates and vendored into devbox-setup
  the way the FPF references are vendored `[F SK/fpf-thinking/references]`; a test in
  `tests/deploy` fails when the vendored copy differs from the pinned kadmos version. This removes
  cause K1 (nothing ties the two repositories) instead of asking for discipline `[I]`.
- **Commands pass the vault**: `CMD/techne-domain-analysis.md` already resolves `VAULT` and then
  hands `{PLANS_DIR}` to the agent `[F CMD/techne-domain-analysis.md:16-26]`; every command hands
  `VAULT` and ids.
- **Correction, not a choice**: `SK/config` and `SK/tla-plus` drop the three-field anchor and
  `anchored_by` and use `ariadne-kadmou[kadmos://oikos/<path>#<heading>]` `[R identifier_schemes A2]`.
- **Compatibility projection**: while consumers still read `domain_model.md`, that file is
  *generated* from the notes (glossary table, invariant list with ids) by a script in devbox-setup
  `bin/`, never written by hand (D-020 forbids a hand-kept index, not a derived view). Consumers
  are moved to ids one at a time; the projection is deleted last.

### 2.6 Which kadmos files change (all candidates; made as kadmos's own decisions, not requests)

New decision notes under `decisions/<yyyy>/<mm>/` (identifier rule; the specification kinds; the
repoint rule extending D-062; the prose-link form, which also answers CAD-FR-21 and CAD-FR-19
through their `resolved_by`); root `.vault-spec.txtpb` (`admits`, state implications for the new
kinds; in candidate 2 the `typed_id` role); one `.vault-spec.txtpb` per new home, and
`vocabulary/.vault-spec.txtpb` reworked; `templates/` (one per new kind); `standards/` (new
`note-prose-links.md`, `specification-notes.md`, `identifiers.md`; a successor of
`landed-note-lifecycle.md`, the old one buried); `distribution/` (spec, manifest, the `spec-notes`
skill text); roadmap items `note-kinds/requirement-and-adr-subtypes` and `specification-subtype`
answered. `standards/kadmos-links.md` and its vectors are untouched in all three.

### 2.7 Migration skeleton (G9), common order

| Step | What changes | Consumers after the step |
|---|---|---|
| M0 | `SK/config`, `SK/tla-plus`: D-065 anchor form; delete the homes and ids kadmos never accepted | unchanged inputs; no consumer reads the removed text as data |
| M1 | kadmos: decisions, directory specs, templates, standards, distribution (per candidate) | nothing in devbox-setup reads them yet |
| M2 | devbox-setup: vendor `spec-notes`; `tests/deploy` pin; `bin/` projection script | unchanged |
| M3 | Commands pass `VAULT`; `domain_modeller` writes notes **and** runs the projection | every consumer still finds `domain_model.md`, now generated; `INV-n` ids kept in a `formerly` field on each invariant note so `se_output.schema.json` `invariants_implemented[].id` and `tla-plus` keep joining |
| M4 | Requirement author (per candidate) writes requirement notes; `spec.md` no longer written | planner, designers read requirement notes by id handed in the brief |
| M5 | Consumers switch one at a time (planner, API/DB designers, engineers, test writers, `code_reviewer` C-10, `formal_model_writer`, `observability_engineer`, `tla-plus`) to notes | each switch is one file; stop is possible between any two |
| M6 | `se_output.schema.json`: id pattern widened to the new grammar (old `INV-n` still valid) | joins on new ids |
| M7 | Delete the projection; Codex TOML adapters and the Antigravity copy follow (O12: followers); lean exclusion list adjusted per candidate | — |

Artifacts already written by earlier runs stay where they are as historical files; nothing imports
them wholesale. S8 (one existing `domain_model.md`) is carried by the `domain_modeller` session:
one concept note per glossary row, one invariant note per `INV-n` with `formerly: ["INV-n"]`, the
state machine as part of the concept note it belongs to; then the projection is run and compared
with the original file by the session.

---

## 3. Candidate 1 — Named revisions

*The item is a name. Every landed note is one numbered revision of a named item. The identifier
is the file name and expands to the path.*

### 3.1 The three answers

- **What a reference refers to:** one landed note, a revision. The item is the family of notes
  that share everything in the id before `~`. A reference is therefore revision-pinned, and "has
  it changed since" is computed from the id alone (OpenFastTrace's rule that a new revision voids
  links `[R identifier_schemes B5]`).
- **Carrier of a domain (U4):** a segment of the id and a directory level under each kind's home.
  Moving an item to another domain is a new item (`change: merge`/`split` vocabulary is not used;
  the successor names the old one in `supersedes` and both ids are visible). T1 is resolved toward
  a sayable id; the cost is stated in 3.7.
- **Requirement against decision and standard (U8):** as 2.1.

### 3.2 Identifier grammar and paths

`<KIND>.<domain>.<name>~<revision>` for domain-scoped kinds; `<KIND>.<name>~<revision>` for
vault-wide kinds. `KIND` upper-case letters; `domain` and `name` lower-case words joined by `-`;
`revision` a positive integer without padding. Checkable by one regular expression:
`^[A-Z]+(\.[a-z0-9]+(-[a-z0-9]+)*){1,2}~[1-9][0-9]*$`.

| Kind | Id example | Path it expands to | Counter? | Who forms which part |
|---|---|---|---|---|
| requirement | `REQ.billing.refund-window~1` | `requirements/billing/REQ.billing.refund-window~1.md` | no — it is cited by name; the revision is `previous + 1` by rule | name: author role, once; revision: by rule |
| concept | `CON.billing.account~1` | `vocabulary/billing/CON.billing.account~1.md` | no — its natural key is the word `[O]` | same |
| invariant | `INV.billing.balance-never-negative~1` | `invariants/billing/INV.billing.balance-never-negative~1.md` | no | same |
| goal | `GOAL.fewer-support-contacts~1` | `goals/GOAL.fewer-support-contacts~1.md` | no | same |
| domain | `DOM.billing~1` | `domains/DOM.billing~1.md` | no | same |
| decision, open question, request | `D-064`, `OQ-007`, `CAD-FR-19` | unchanged dated paths; found by the glob `decisions/*/*/D-064-*.md`, then `graveyard/*/*/D-064-*.md` | **yes** — they are cited by number in speech, commits and other notes `[O]` | Lynkeus mints `[O]` |

Expansion rule: `home(KIND)/[domain/]<id>.md`. The item id (without `~n`) expands to the glob
`home/[domain/]<item>~*.md`, which matches exactly one live file. A buried revision keeps its file
name under `graveyard/<yyyy>/<mm>/` `[F .vault-spec.txtpb retention]`; because the whole id is the
basename, two domains' `account` never collide there or in Obsidian's basename resolution.

- **Rename:** the name segment never changes while the item lives; the *title* (H1) is free in
  every revision. A stale mnemonic is tolerated, as `C.32.ADR` would be. **Re-domain:** new item.
  **Burial:** file name kept, path under `graveyard/`.
- **Where the id lives in frontmatter:** `aliases`, as today; the role `typed_id → aliases` in the
  root spec is unchanged `[F .vault-spec.txtpb roles]`.
- **S5 without any minting:** two branches that add different names merge cleanly. Two branches
  that add the *same* id, or each write revision `~2` of one item, produce a Git add/add conflict
  on the path — the collision that today merges silently `[R identifier_schemes A1: TASK-00080]`
  becomes loud with no tool. A guessed id (`REQ.billing.refund-windw~1`) resolves to nothing (T10).

**Revision of D-015:** the clause "typed handle … no letter sub-ids" is extended: a kind's
descriptor may declare a *named* handle with a revision instead of a prefix and a decimal counter.
`note_id` stays the one primary key (D-042 untouched). D-064, D-065, D-043, D-003 are kept. The
dated live layout is not used for the new kinds; it is not a general rule (standards are undated
`[F standards/]`).

### 3.3 Kinds, fields, body shape

All new kinds: baseline fields, `aliases` (the id), `status`, `change`, `supersedes`,
`superseded_by`, `revalidated` (date, optional), `authorship`.

- **requirement** (`requirements/<domain>/`): `status` proposed | accepted | in-question |
  superseded; `nature` functional | quality | constraint; `serves`, `rests_on`, `blocked_by`,
  `uses`. Body, closed sections: `Demand` (one checkable demand — if two observations would be
  needed to show it met, it is two notes), `Fit` (how it would be known to be met; acceptance
  criteria are written here and nowhere else — the planner links `…#Fit`), `Why`.
- **concept** (`vocabulary/<domain>/`; the declared and empty `term` kind is retired from `admits`,
  no note exists `[F vocabulary/.vault-spec.txtpb]`): `term` (preferred), `also` (admitted),
  `not` (forbidden), `kind_of`, `part_of`, and the five cross-domain fields. Body: `Definition`,
  `Boundaries`, `Example`.
- **invariant**: `status` prose | formal | checked; `constrains` → concept; `formerly`. Body:
  `Statement`, `Why`. A formalised statement is a new revision.
- **goal**: body `Outcome`, `Measure` (the metric and its threshold; metrics have one owner, the
  product judgement holder). **domain**: `steward` (role name); body `Covers`.

### 3.4 Evolution, step by step

| Event | Steps | Files created / moved / frontmatter-edited | Ids minted |
|---|---|---|---|
| reword | write `X~n+1` with `change: editorial`; bury `X~n` | 1 / 1 / 1, plus repoints in dependents | 0 |
| change of meaning | same with `change: meaning` | 1 / 1 / 1, plus one judgement per dependent | 0 |
| rename | same with `change: rename`, new H1 and `term`; old term goes to `also` or `not` | 1 / 1 / 1 | 0 |
| split | two new items `A~1`, `B~1`, each `supersedes: [X~n]`, `change: split`; `X~n` buried with both in `superseded_by` | 2 / 1 / 1 | 0 |
| merge | one new item with both predecessors in `supersedes` | 1 / 2 / 2 | 0 |
| retire | no last revision is written; the item's live note gets `status: retired` (a new status value, since nothing supersedes it) and is buried | 0 / 1 / 1 | 0 |

The trace of the sort of change is the `change` field of the successor. The current state is the
set of live notes (D-020 kept).

### 3.5 Agents

| Kind | Author role, full profile | Author role, lean profile |
|---|---|---|
| requirement, goal, domain | **product judgement holder = the main session** working under skill `product-requirements` | same |
| concept, invariant | `domain_modeller` | `domain_modeller` (deployed on lean `[F core.yml:153-174]`) |
| decision, open question | the role that decides or asks, by kadmos's own skills (unchanged) | same |

- `technical_product_manager` is **removed as an agent**. The judgement half of its file
  (discovery, shaping, no-gos; about half of 632 lines `[R product_vs_spec_writer_roles A1]`)
  becomes the skill `product-requirements`; the template half is replaced by `spec-notes`. The
  main session talks to the owner: **zero relays** (O7), and the two profiles become the same.
- `domain_expert` writes no specification kind. It is the independent challenger: it reads
  requirement notes before they land (bodies are free until landing), returns findings, and raises
  open questions as notes. T11 is resolved as "talk directly, challenge by a separate role".
- `domain_modeller` is the accountable role for the vocabulary of every domain whose `DOM` note
  names it. Because it writes concepts before requirements cite them, the glossary is no longer
  third in the pipeline (K3).
- Consistency over time: `consistency_checker` gains a vault mode (`/techne-audit spec`). It has
  no write tool `[F AG/consistency_checker.md]`, which fits T12: it lists dependents whose links
  lead to buried notes and contradictions it finds, and hands each to the kind's author role.

### 3.6 What Lynkeus must do

Marks: **T** declared today in kadmos's own specs · **L** in the language, barely used or not seen
used this way · **N** new.

| Rule | Mark |
|---|---|
| required fields, closed field set, `status` membership, state implications (`superseded` requires `superseded_by`, burial) | T |
| `edge` fields with `target_kinds` set, `inverse` pairs | L (all 33 edges in kadmos have empty `target_kinds` `[F grep]`) |
| closed `sections` per kind | L (one use, katoptron) |
| id grammar with two separators and a revision | N (`pattern` has one `separator` `[F requests/.vault-spec.txtpb]`) |
| basename = the `aliases` id; path = expansion of the id | N |
| at most one live revision per item; successor revision = predecessor + 1 | N |
| a landed body diff changes link targets only, each from a buried note to a later revision *of the same item* (same id before `~`) or to a declared successor | N — but the same-item test is a string comparison here |
| every frontmatter relation target is linked in the body (compared without the revision) | N |
| per reference: current / outdated-equivalent / suspect, from the `change` classes between the cited and the live revision | N, load-bearing for S9 |
| mint counters for `D`, `OQ` | N `[O]`; nothing is minted for the new kinds |

Without Lynkeus: names and revisions need no minter; double mints are Git conflicts; an id expands
to a path by hand; outdated references are visible because the link leads into `graveyard/`.

### 3.7 Scenarios

**S1.** The main session writes `REQ.billing.refund-window~1` (3.8); `domain_modeller` has written
`CON.billing.account~1`. Sessions: 2. A reader answering the G1(d) question loads the requirement
note and, in one hop each, the concept, the decision and the open question.

**S2.** Reword → `~2`, `change: editorial`. Meaning change → `~3`, `change: meaning`. A prose link,
a relation field and a test anchor written against `~1` each resolve to the buried `~1`; the
report says *outdated-equivalent* after `~2` and *suspect* after `~3`. Reaching the current
statement from the old reference is the glob on the item id, not a chain walk.

**S3.** `CON.billing.account~1` and `CON.identity.account~1` are two files, two ids, two titles;
each names the other in `distinct_from` and links it in `Boundaries`. Rename: `CON.billing.account~2`,
`change: rename`, title "Billing account", `term: billing account`, `not: [account]` — the bare
word is now forbidden in billing and a reviewer (C-10) or a devbox hook greps code for it.
Redefinition: `~3`, `change: meaning`. The two events differ in the `change` field and in what the
report says about dependents. The id keeps the mnemonic `account` (it lags; it claims nothing).

**S4.** `REQ.billing.refund-eligibility~1` and `REQ.billing.refund-destination~1` supersede
`REQ.billing.refund-window~3`. The test's anchor
`ariadne-kadmou[kadmos://oikos/requirements/billing/REQ.billing.refund-window~3.md#Fit]` resolves
`stale`; the report adds "split into two"; the test writer picks one and edits the anchor.
Deliberate pinning from code cannot be recorded under D-065; candidate 1 narrows CAD-FR-32 to the
*suspect* class and does not close it.

**S5.** Described in 3.2: clean merge or a Git conflict; no landed text is rewritten.

**S6.** Identical to S1: the main session and `domain_modeller` are both present on lean.

**S7.** `REQ.billing.refund-window~2` from a commit message → `requirements/billing/REQ.billing.refund-window~2.md`;
if absent, the same name under `graveyard/*/*/`, and the live revision by the glob.

**S8.** As 2.7. `formerly: ["INV-3"]` keeps the old join.

**S9 (the owner's case).** Notes A, B, C; C's `uses` and body link `A~1` and `B~1`; `A~2`
(editorial) and `B~2` (meaning) land and the old ones are buried.
- *Found:* C is a live note with links to buried notes. Lynkeus lists it with the class per link:
  A outdated-equivalent, B suspect. In the same change that buries `B~1`, the author sets
  `status: in-question` on every live dependent of a `meaning` change (frontmatter; Lynkeus
  enforces "in-question iff a suspect link exists").
- *Who decides:* the author role of C's kind. An editorial-only dependent may be repointed by any
  writing session without a judgement; that is the one mechanical case.
- *Still valid:* the links in C's body and frontmatter are repointed to `A~2`, `B~2`; `status`
  returns to `accepted`; `revalidated: <date>` is set. Trace: those three frontmatter facts plus
  the commit; the body differs only in link targets.
- *Not valid:* `C~2` is written against `A~2`, `B~2`; `C~1` is buried with its old links, which
  stay correct as record.
- *Undecided:* C stays live with `status: in-question`, visible in Obsidian's properties and in any
  session that loads the note; its links still lead to the buried notes.
- *Prose link against frontmatter relation:* both pin a revision and both are repointed; the
  frontmatter relation is what Lynkeus classifies and what puts C in question, the prose link is
  what a reader follows. Display text is not changed, so after a rename a repointed sentence may
  say "the account" while the target is titled "Billing account" — acceptable if the judgement is
  "still valid", otherwise it is a reason for a successor.
- *Lynkeus:* the last four N-rules of 3.6.

### 3.8 Example notes

`requirements/billing/REQ.billing.refund-window~1.md`

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
aliases:
  - "REQ.billing.refund-window~1"
status: accepted
nature: functional
change: first
supersedes: []
superseded_by: []
serves: ["[[GOAL.fewer-support-contacts~1]]"]
rests_on: ["[[D-012-refunds-return-to-the-paying-instrument]]"]
blocked_by: ["[[OQ-007-refund-window-for-annual-plans]]"]
uses: ["[[CON.billing.account~1]]", "[[CON.billing.refund~1]]"]
authorship: agent
---
# Refund within fourteen days

## Demand

When a customer asks for [[CON.billing.refund~1|a refund]] within fourteen days of a charge on a
monthly plan, the system returns the full charge to [[CON.billing.account~1|the account]] that
was charged, without a support agent taking part.

## Fit

A charge refunded through the product on day fourteen is returned in full and appears in the
account's history as a refund; the same request on day fifteen is refused with the reason shown.
No support ticket is created in either case.

## Why

Refunds are today the most frequent reason to write to support, and
[[GOAL.fewer-support-contacts~1|we want fewer such contacts]]. The money goes back where it came
from because [[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying
instrument]]. Whether the same window holds for annual plans
[[OQ-007-refund-window-for-annual-plans|is still open]], so this note speaks of monthly plans only.
```

`vocabulary/billing/CON.billing.account~1.md`

```markdown
---
note_id: "20261206094200"
created: 2026-12-06
type: note
subtype: concept
gov_self_evolvement: false
retention: active
language: en
aliases:
  - "CON.billing.account~1"
status: accepted
change: first
supersedes: []
superseded_by: []
term: "account"
also: ["billing account"]
not: ["wallet", "customer"]
part_of: []
kind_of: []
distinct_from: ["[[CON.identity.account~1]]"]
rests_on: []
authorship: agent
---
# Account (billing)

## Definition

An account is the running record of what one [[CON.billing.payer~1|payer]] has been charged, has
paid and has been refunded. It has exactly one payer and one currency.

## Boundaries

It is not [[CON.identity.account~1|the account a person signs in with]]: one sign-in may pay
through several billing accounts, and a billing account outlives the sign-in that opened it. It
holds no money, which is why "wallet" is not a word for it.

## Example

A company with one sign-in and two cards has two accounts.
```

**Supersession.** `REQ.billing.refund-window~2.md` carries `change: meaning`,
`supersedes: ["[[REQ.billing.refund-window~1]]"]` and states the demand in full (D-064 lets a
successor restate a buried predecessor). `~1` moves to
`graveyard/2027/01/REQ.billing.refund-window~1.md` with `status: superseded`,
`superseded_by: ["[[REQ.billing.refund-window~2]]"]`, `retention: buried`,
`retained_from: "requirements/billing/REQ.billing.refund-window~1.md"`.

**Homonym.** `vocabulary/identity/CON.identity.account~1.md`, title "Account (identity)",
`term: "account"`, `distinct_from: ["[[CON.billing.account~1]]"]`, whose `Boundaries` says that it
is not [[CON.billing.account~1|the record billing keeps for a payer]].

### 3.9 Advantages, drawbacks, failure, tentative

**Strongest advantages.** Ids are sayable, checkable offline and expand to paths with no lookup;
no minting and no merge-time rewriting for the new kinds; "changed since referenced" is computed
from two ids and a `change` field; same-item is a string test; fewest notes per item (one live).

**Real drawbacks.** Every reword is a new file and a burial, and every dependent must be
repointed (mechanical, but many files). A domain in the id makes re-domaining an identity change.
The mnemonic lags after a rename. A requirement that spans two domains must pick one. Basenames
are long, so every prose link needs display text (the rule requires it anyway). `in-question`
is a status someone must set; without Lynkeus it can be forgotten.

**What would make it fail.** Obsidian mishandling basenames that contain `.` and `~` (it might
treat the text after the last dot as an extension) `[U — one test in Obsidian]`; writers
classifying meaning changes as editorial; reword churn so high that repoint commits drown review.

**Tentative.** All N-rows of 3.6; that an agent selects long named ids reliably (short structured
ids copy better than long random ones `[R identifier_schemes B7, blog-level]`; long *named* ids
were not tested); that descendants can adopt undated homes beside their dated ones (U3).

### 3.10 Characteristics and goals

| C | Observation |
|---|---|
| C1 | Examples pass (a)–(c): 0 parenthesised links, no link-only section; one screen. (d) needs 3 one-hop loads. |
| C2 | Prose link, field and anchor all pin a revision; current / outdated-equivalent / suspect computed; deliberate pin from code not expressible. |
| C3 | Grammar regular; nothing invented or minted for new kinds; counter only for D/OQ; path by expansion; landed ids untouched. |
| C4 | Reword 1/1/1 + k repoints; rename 1/1/1; split 2/1/1; 0 ids; class in `change`. |
| C5 | One meaning per domain by path and id; homonyms explicit; `not` list greppable; rename ≠ redefinition by `change`. Mappings are fields, with no body to state what is lost. |
| C6 | Revises D-015 (named handle with revision); extends D-062 per owner ruling. Others kept. |
| C7 | 7 N-rules, one load-bearing (reference classes); useful without Lynkeus. |
| C8 | 5 new kinds (requirement, concept, invariant, goal, domain), `term` retired; 2 skills; minus one agent. Cases: unverified (U3). |
| C9 | No empty or doubled cell; main session holds judgement; 0 relays; curator `consistency_checker`. |
| C10 | Common skeleton; lean list loses one entry; TPM's Codex adapter removed. |
| C11 | Obsidian basenames; Lynkeus N-rules; descendants. |
| C12 | Id ↔ path ↔ Git conflict ↔ same-item check all rest on the one property "the basename is the id". |
| C13 | S1: 2 sessions; G1(d): 4 notes. |

G1 reached · G2 reached for notes, partly for code (no pin) · G3 reached · G4 reached · G5 reached
except mapping loss notes · G6 partly (T4: every reword costs a note) · G7 reached · G8 reached as
a list, unverified · G9 reached · G10 reached minimally (goal kind).

---

## 4. Candidate 2 — Item roots and statement revisions

*The item has a note of its own that is never revised. What is said about it today is a second
note. Prose and code point at the item; frontmatter records which statement was relied on.*

### 4.1 The three answers

- **What a reference refers to:** the item, through its **root note**, whose path is permanent
  for the item's life. A **statement note** is one revision of what the item says. Linking the
  root means "follow the item"; linking a statement means "this exact wording". The two intents
  are distinguishable by the target (O2 answered with both available).
- **Same item means same intent.** The root's body states the need (for a requirement) or points
  at the thing meant (for a concept). If that changes, it is a new item. This is a written
  identity criterion, not an implied one.
- **Carrier of a domain (U4):** for a concept the domain is part of what it is, so it is in the id
  and the path. For a requirement it is a classification: a frontmatter relation `domains` → domain
  notes, changeable without touching identity, and a requirement may name two. T1 is resolved
  per kind.

### 4.2 Identifier grammar and paths

| Kind | Root id → path | Statement id → path | Counter? |
|---|---|---|---|
| requirement | `REQ.12` → `requirements/REQ.12.md` | `REQ.12~2` → `requirements/REQ.12~2.md` | **yes** — cited by number in briefs, commit trailers and review findings `[R identifier_schemes A2]`; no domain in it |
| invariant | `INV.7` → `invariants/INV.7.md` | `INV.7~1` → `invariants/INV.7~1.md` | yes — `INV-n` is joined on by `se_output.schema.json` and `tla-plus` `[F]` |
| concept | `CON.billing.account` → `vocabulary/billing/CON.billing.account.md` | `CON.billing.account~1` | no — keyed by word and domain |
| goal, domain, mapping | `GOAL.fewer-support-contacts`, `DOM.billing`, `MAP.account.billing-identity` → `goals/`, `domains/`, `mappings/` + `<id>.md` | none: single notes, a successor takes `~2` | no |
| decision, open question | unchanged, glob lookup | — | yes |

No padding (`REQ.12`, not `REQ.00012`): width migration is a recorded pain
`[R identifier_schemes A1]`. No slug in the file name: the title lives in `aliases`, which is
mutable frontmatter, so a retitled item never has a lying basename, and Obsidian's link suggester
offers the alias and inserts `[[REQ.12|Refund window]]` `[U — Obsidian behaviour recalled, not
tested here]`.

**Minting (S5).** On a branch a new requirement root carries a provisional handle
`REQ.x<four base-32 characters>`; at landing Lynkeus assigns the next number and rewrites, within
the branch's own diff, the file names, the `handle` values, the links and the code anchors that
mention the provisional handle. Nothing already landed is rewritten. This is kadmos's own planned
two-phase mint `[R identifier_schemes A1]`.

**Revision of D-015 (larger than candidate 1's).** The typed handle moves from `aliases` to a new
field `handle` for the new kinds (the role `typed_id` gets a second admitted property); `aliases`
holds human titles there. Landed notes keep their handle in `aliases` and stay valid. D-014's ban
on a bare `id` key is kept. D-064, D-065, D-043 kept.

### 4.3 Kinds, fields, body shape

- **requirement** (root): `handle`, `aliases` (title), `status` live | retired, `domains`,
  `serves`, `stated_by` → the live statement (`inverse: states`). Body: the need in a few
  sentences — who lacks what, and why it matters. No H1.
- **requirement-statement**: `handle`, `states` → root, `status` proposed | accepted | superseded,
  `change`, `supersedes`, `superseded_by`, `rests_on`, `blocked_by`, `uses` → concept roots,
  `as_of` → the statements of other items this one was written against, `nature`. Body sections
  `Demand`, `Fit`.
- **concept** (root): `handle`, `aliases`, `term`, `also`, `not`, `formerly`, `kind_of`,
  `part_of`, `defined_by` → live definition. Body: what is being pointed at, by example.
  **concept-definition**: `defines` → root, `change`, succession fields, `as_of`. Body
  `Definition`, `Boundaries`.
- **invariant** root and **invariant-statement**, same pattern. **mapping**: `between` (two
  concept roots), `relation` (one of the five), `rests_on`; body: the relation in a sentence and
  what is lost in translation. **goal**, **domain** as in candidate 1.

Two kinds share a home (`requirement`, `requirement-statement` in `requirements/`); D-043 is
"one home per kind", and `deliberations/` already holds three kinds `[R identifier_schemes A1]`.

### 4.4 Evolution

| Event | Steps | Created / moved / frontmatter-edited | Ids minted |
|---|---|---|---|
| reword | new statement `~n+1` (`editorial`); bury `~n`; root `stated_by` | 1 / 1 / 2; dependents: `as_of` only | 0 |
| change of meaning | same, `meaning`; if the *need* changed it is a new item | 1 / 1 / 2 + judgements | 0 |
| rename of a term | edit the concept root's `term`, `aliases`, add the old word to `formerly` and to `also` or `not` | 0 / 0 / 1 | 0 |
| split | keep the root for the part whose need stays, new statement with `change: split`; new root + statement for the other | 3 / 1 / 2 | 1 |
| merge | one root survives with a new statement; the other root is retired and buried with `superseded_by` | 1 / 3 / 3 | 0 |
| retire | root `status: retired`, root and live statement buried | 0 / 2 / 2 | 0 |

**The rename row is tentative.** It uses the standing rule that frontmatter of a landed note may
change `[F standards/landed-note-lifecycle.md]` for a *designation*, which is not a statement. The
owner's ruling says only links change. If he reads a term as content, the rename becomes a new
definition revision with `change: rename` (1 / 1 / 2) and nothing else in the candidate moves.

### 4.5 Agents

| Kind | Author role, full | Author role, lean |
|---|---|---|
| requirement root and statement, goal, domain | `product_manager` (subagent) | the main session holding the same role through skill `product-management` |
| concept root and definition, mapping, invariant root and statement | `domain_modeller` | `domain_modeller` |
| decision, open question | the deciding or asking role | same |

- `technical_product_manager` becomes **`product_manager`**: a broader role (needs, goals and
  their measures, requirement statements) whose method is the skill `product-management`; the
  agent file is a thin wrapper that adds isolation. The root/statement split matches the owner's
  own split between "formulating requirements, strategy, metrics" and writing the specification:
  one role holds both, so there is no writer without authority.
- **Owner channel:** the subagent does not return seven questions; it writes each as an
  **open-question note** that the requirement statement names in `blocked_by`, and stops. The main
  session shows them; the owner's answer is written verbatim as an answer note
  `[F templates/open_question_answer_template.md]`. One relay, but the question and the answer are
  durable, linked to what they block, and never asked twice.
- `domain_expert`: challenger, as in candidate 1. `domain_modeller`: accountable for vocabulary.
- Consistency over time has two owners by kind (`product_manager` for requirements, goals;
  `domain_modeller` for vocabulary and invariants); each works the `as_of` queue of its kinds.
  Cross-kind contradictions go to `product_manager`.

### 4.6 What Lynkeus must do

| Rule | Mark |
|---|---|
| fields, membership, implications | T |
| typed `edge` targets; `inverse` for `stated_by`/`states`, `defined_by`/`defines` | L |
| closed `sections` | L |
| handle grammar; basename = `handle`; path = expansion | N |
| exactly one live statement per live root, and `stated_by` names it | N |
| mint requirement and invariant numbers at landing; rewrite provisional handles in the branch diff, code anchors included | N, load-bearing `[O: counters by automation]` |
| body links of new kinds target roots, never statements, except in `as_of` | N |
| a note whose `as_of` names a buried statement is listed, with the `change` class | N, load-bearing for S9 |
| a landed body diff changes link targets only, from a buried root to its declared successor | N (rare here) |
| for a code anchor on a root: whether the live statement landed after the anchor's line was last changed (from Git) | N |

Without Lynkeus: concepts need no minter; requirement numbers are taken by hand as today and can
collide; `as_of` staleness is visible by opening the linked statement and finding it in
`graveyard/`.

### 4.7 Scenarios

**S1.** `product_manager` writes root `REQ.12` and statement `REQ.12~1` (4.8), and `OQ-007`;
`domain_modeller` has `CON.billing.account` and its definition `~1`. Sessions: 3 on full (main,
PM, modeller), 2 on lean. G1(d): statement + root + concept root + definition + decision + open
question = 6 notes; "what does account mean" takes two hops (root, then definition).

**S2.** Reword → `REQ.12~2`. A prose link `[[REQ.12|…]]` in another landed note and an anchor
`kadmos://oikos/requirements/REQ.12.md` keep resolving to the item — never stale. Another note's
`as_of: ["[[REQ.12~1]]"]` goes stale: *changed since referenced*, class editorial, then meaning.
A link to `REQ.12~1` itself means deliberately pinned.

**S3.** Roots `CON.billing.account` and `CON.identity.account`; the note
`MAP.account.billing-identity` says they are `distinct` and why. Rename: frontmatter of the
billing root (`term: billing account`, `formerly: [account]`, `not: [account]`). Redefinition:
`CON.billing.account~2`. The two events are visibly different: one creates no note.

**S4.** `REQ.12` keeps the eligibility part (`REQ.12~3`, `change: split`); `REQ.31` with
`REQ.31~1` takes the destination part. The test's anchor on `REQ.12` still resolves; Lynkeus's Git
comparison reports that the statement changed (split) after the anchor was written. An anchor on
`REQ.12~2` would be `stale` and reads as a deliberate pin.

**S5.** Two provisional requirement handles and two concept names; Lynkeus numbers the
requirements at landing in merge order; same concept name on both branches is a Git conflict.

**S6.** The main session loads `product-management` and writes the same two notes; nothing else
differs.

**S7.** `REQ.12~2` → `requirements/REQ.12~2.md`, else `graveyard/*/*/REQ.12~2.md`; `REQ.12` →
`requirements/REQ.12.md` → its `stated_by`.

**S8.** As 2.7; each glossary row becomes a root and a definition; `INV-3` becomes `INV.3` if free
(the old number can be kept), with `formerly: ["INV-3"]`.

**S9.** A and B are items with new statements `A~2`, `B~2`; C is a statement whose body links
roots A and B and whose `as_of` names `A~1`, `B~1`.
- *Found:* C's `as_of` names buried statements; listed by Lynkeus with classes. C's body links
  are untouched and still correct, because they name items.
- *Who decides:* the author role of C's kind.
- *Still valid:* `as_of` is repointed to `A~2`, `B~2`. That edit *is* the record of the judgement:
  "C was read against these statements and stands". No body byte changes.
- *Not valid:* a successor statement of C, with fresh `as_of`.
- *Undecided:* `as_of` stays stale. A reader sees it by opening C's properties: the named
  statements lie in `graveyard/`. No status field is needed; the state is derived (D-020).
- *Prose link against frontmatter relation:* cleanly divided — prose names the item and is never
  repointed; `as_of` pins the statements relied on and is the only thing repointed. The owner's
  admitted change (links repointed in a landed note) is used in the body only when a *root* is
  retired or merged.
- *Lynkeus:* the `as_of` rule and "body links target roots".

### 4.8 Example notes

`requirements/REQ.12.md` (root)

```markdown
---
note_id: "20261206101400"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
handle: "REQ.12"
aliases: ["Refund window"]
status: live
domains: ["[[DOM.billing]]"]
serves: ["[[GOAL.fewer-support-contacts]]"]
stated_by: "[[REQ.12~1]]"
authorship: agent
---
A customer who was charged by mistake, or changed their mind soon after paying, wants the money
back without writing to anyone. Today every such case is a support contact, and
[[GOAL.fewer-support-contacts|we want fewer of those]].
```

`requirements/REQ.12~1.md` (statement)

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: requirement-statement
gov_self_evolvement: false
retention: active
language: en
handle: "REQ.12~1"
aliases: ["Refund window, statement 1"]
states: "[[REQ.12]]"
status: accepted
nature: functional
change: first
supersedes: []
superseded_by: []
rests_on: ["[[D-012-refunds-return-to-the-paying-instrument]]"]
blocked_by: ["[[OQ-007-refund-window-for-annual-plans]]"]
uses: ["[[CON.billing.account]]", "[[CON.billing.refund]]"]
as_of: ["[[CON.billing.account~1]]", "[[CON.billing.refund~1]]"]
authorship: agent
---
## Demand

To meet [[REQ.12|the need for a refund without support]], when a customer asks for
[[CON.billing.refund|a refund]] within fourteen days of a charge on a monthly plan, the system
returns the full charge to [[CON.billing.account|the account]] that was charged, since
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
Whether annual plans get the same window
[[OQ-007-refund-window-for-annual-plans|is still open]].

## Fit

A charge refunded through the product on day fourteen is returned in full and shown in the
account's history; the same request on day fifteen is refused with the reason shown. No support
ticket is created in either case.
```

`vocabulary/billing/CON.billing.account.md` (concept root)

```markdown
---
note_id: "20261206094100"
created: 2026-12-06
type: note
subtype: concept
gov_self_evolvement: false
retention: active
language: en
handle: "CON.billing.account"
aliases: ["Account (billing)"]
status: live
term: "account"
also: ["billing account"]
not: ["wallet", "customer"]
formerly: []
kind_of: []
part_of: []
defined_by: "[[CON.billing.account~1]]"
authorship: agent
---
What billing means when it says a payer "has an account": the thing a charge is put on and a
refund comes back to. A company with one sign-in and two cards has two of them. How it differs
from the sign-in is said in [[MAP.account.billing-identity|the comparison of the two accounts]].
```

Its definition `CON.billing.account~1.md` has `defines: "[[CON.billing.account]]"` and the body
"An account is the running record of what one [[CON.billing.payer|payer]] has been charged, has
paid and has been refunded; it has exactly one payer and one currency."

**Supersession.** `REQ.12~2.md` with `supersedes: ["[[REQ.12~1]]"]`, `change: meaning`; `REQ.12~1`
moves to `graveyard/2027/01/REQ.12~1.md` (`status: superseded`, `superseded_by`, `retention:
buried`, `retained_from: "requirements/REQ.12~1.md"`); the root's `stated_by` becomes
`"[[REQ.12~2]]"`. No dependent's body changes.

**Homonym.** `mappings/MAP.account.billing-identity.md`, `between: ["[[CON.billing.account]]",
"[[CON.identity.account]]"]`, `relation: distinct`, body: "[[CON.billing.account|A billing
account]] and [[CON.identity.account|an identity account]] share a word and nothing else: the
first records money owed and paid by a payer, the second is what a person signs in with. One
sign-in may pay through several billing accounts, so neither can stand for the other in an
interface or a table name."

### 4.9 Advantages, drawbacks, failure, tentative

**Strongest advantages.** A small change touches no dependent body and no code anchor; "follow"
and "pin" are both expressible, from notes and from code, with nothing added to the anchor
grammar; the S9 judgement has a natural record (`as_of`) and needs no status; a requirement can
belong to two domains or move between them; a rename can cost one frontmatter edit; a mapping has
a body that can say what is lost.

**Real drawbacks.** Two notes per item and two kinds per item kind: the most kinds and files of
the three, and two hops to a definition. For concepts the root says little beyond the definition;
the split is thin there. File names are mute in the file tree (`REQ.12`); reading depends on
aliases and display text. Requirement numbers need Lynkeus's two-phase mint, including rewriting
code anchors on the branch. "Changed since" for an item-level code anchor needs Git history.

**What would make it fail.** Writers linking statements where they meant items (the distinction
then decays into noise); roots written as empty stubs; Lynkeus unable to do the landing-time
rewrite; the owner reading the frontmatter rename as an edit of content.

**Tentative.** The rename row; Obsidian's alias insertion; the Git-based anchor comparison; that
an "intent" stays stable enough to carry identity — no real requirement history was examined (U7).

### 4.10 Characteristics and goals

| C | Observation |
|---|---|
| C1 | Examples pass (a)–(c). (d) needs 6 notes and two hops for a definition; each note is short. |
| C2 | Item references never go stale; changed-since from `as_of` (notes) or Git (code); pin by linking a statement. |
| C3 | Regular grammar; counters only for requirement and invariant, argued; path by expansion; re-domain of a requirement changes no id. |
| C4 | Reword 1/1/2 and no dependent body touched; rename 0/0/1 (tentative) ; split 3/1/2 with 1 id. |
| C5 | Homonyms are two roots plus a mapping note with a loss statement; `not` greppable; rename and redefinition are different sorts of event. |
| C6 | Revises D-015 (handle field, composite handle, aliases as titles). D-062 extension used rarely. Others kept. Leans on frontmatter mutability for `term`. |
| C7 | 7 N-rules, two load-bearing (mint with rewrite; `as_of` staleness). |
| C8 | 9 new kinds (3 root/statement pairs, goal, domain, mapping), `term` retired; 2 skills; agent count unchanged. |
| C9 | No empty or doubled cell; `product_manager` holds judgement; 1 durable relay on full, 0 on lean; consistency owned per kind. |
| C10 | Common skeleton; `technical_product_manager` renamed in agents, Codex adapter, lean list, commands. |
| C11 | Lynkeus mint and rewrite; Obsidian aliases; frontmatter rename; stability of intent. |
| C12 | The agent split (need vs statement held by one role) mirrors the vault split; `as_of` carries what the owner's ruling asks of links. |
| C13 | S1: 3 sessions (full); G1(d): 6 notes. |

G1 reached per note, weaker as a whole (T5) · G2 reached, including code · G3 reached · G4 reached
· G5 reached · G6 reached (cheapest dependents) · G7 reached · G8 reached as a list, two rows
load-bearing and unverified · G9 reached · G10 reached (root `serves`, goal with measure).

---

## 5. Candidate 3 — Numbered statements

*Identity stays where kadmos has it: one landed note. Every kind gets a number that Lynkeus
mints; a changed statement is a new number. What keeps the graph current is the owner's rule:
live notes are repointed, and each repoint is a judgement.*

### 5.1 The three answers

- **What a reference refers to:** one landed note, as today. There is **no item key**. "The same
  requirement" is the `supersedes` chain, as with RFCs that obsolete RFCs
  `[R identifier_schemes B5]`. Continuity for a reader comes from the repoint rule: after review,
  no live note links a buried one.
- **Carrier of a domain (U4):** a frontmatter relation `domain` → a domain note, replacing the
  free string `bounded_context` `[F vocabulary/.vault-spec.txtpb]`. No directory level, nothing in
  the id. Re-domaining is a frontmatter edit.
- **U8:** as 2.1.

### 5.2 Identifier grammar and paths

`<PREFIX>-<number>`, as today, for every kind; the file name is `<handle>-<slug>.md` in the dated
layout. Composite only in the sense kadmos already has: prefix (kind) + counter.

| Kind | Id | Path | Lookup from the id |
|---|---|---|---|
| requirement | `REQ-00012` | `requirements/2026/12/REQ-00012-refund-within-fourteen-days.md` | glob `requirements/*/*/REQ-00012-*.md`, then `graveyard/*/*/REQ-00012-*.md`; one match because handles are unique and never reused |
| term | `TERM-007` | `vocabulary/2026/12/TERM-007-account-billing.md` | same |
| invariant | `INV-00003` | `invariants/2026/12/INV-00003-balance-never-negative.md` | same |
| domain | none (slug only, like a standard) | `domains/billing.md` | direct |
| decision, open question | unchanged | unchanged | same glob |

This is the layout `SK/config` and CAD-FR-19 already describe `[F SK/config/SKILL.md:65-87]`. An
id does **not** expand to a path; it leads to the file by a glob (T2 left as a lookup). Counters
everywhere because every successor needs a new, unique file name and a number is the cheapest one;
the owner's objection that a counter is mute for a term `[O]` is answered only by convention: the
slug carries the word and the domain, and every prose link carries display text.

**Minting.** Lynkeus mints all handles at landing with the same provisional-then-final rewrite as
candidate 2, for every kind.

**Revision of D-015:** none in substance — the clause stands; a new decision records that
handles are minted by Lynkeus and that widths are per kind. This candidate shows what the owner
gets if D-015 is *not* reopened.

### 5.3 Kinds, fields, body shape

- **requirement** (`requirements/<yyyy>/<mm>/`): `aliases` (handle), `status` proposed | accepted
  | in-question | superseded, `nature`, `change`, `supersedes`, `superseded_by`, `domain`,
  `serves` → decision, `rests_on`, `blocked_by`, `uses` → term, `revalidated`. Body `Demand`,
  `Fit`, `Why`.
- **term** (kept as declared, fields added): `domain` (replaces `bounded_context`), `term`,
  `also`, `not`, `status`, `change`, succession fields, `kind_of`, `part_of`, the five mapping
  fields. Body `Definition`, `Boundaries`, `Example`. The kind keeps its name although the note
  carries a concept; the mismatch is stated, not repaired.
- **invariant**: as candidate 1, with `formerly`. **domain**: `steward`; body `Covers`.
- No goal kind: what a requirement serves is a **decision** note that records the goal and its
  measure (a decision "records a change of rule, vocabulary, boundary" `[R kadmos_entity_model]`;
  a product goal is the owner's decision). G10 is met by reuse.

### 5.4 Evolution

| Event | Steps | Created / moved / frontmatter-edited | Ids minted |
|---|---|---|---|
| reword | new note, new number, `change: editorial`; bury the old | 1 / 1 / 1 + repoints | 1 |
| change of meaning | same, `meaning` | 1 / 1 / 1 + judgements | 1 |
| rename | same, `rename`; new slug | 1 / 1 / 1 | 1 |
| split | two new notes | 2 / 1 / 1 | 2 |
| merge | one new note, two buried | 1 / 2 / 2 | 1 |
| retire | `status: retired`, buried | 0 / 1 / 1 | 0 |

### 5.5 Agents

| Kind | Author role, full | Author role, lean |
|---|---|---|
| requirement | `technical_product_manager` (subagent, as today) | the main session under skill `spec-notes` plus the judgement rules lifted from the TPM file into skill `product-requirements` |
| term, invariant, domain | `domain_modeller` | `domain_modeller` |
| decision (including goals), open question | the deciding or asking role | same |

- The three agents stay agents. `technical_product_manager` keeps its relayed interview (up to
  seven questions per pause `[F AG/technical_product_manager.md:170-211]`): **relays stay as
  today** (owner → main session → subagent), T11 resolved toward independence. Its file loses the
  templates to `spec-notes`.
- `domain_expert` challenges and raises open questions; it no longer writes invariants (today's
  doubled cell in `SK/config` is removed).
- Consistency over time: `consistency_checker` vault mode, as candidate 1.

### 5.6 What Lynkeus must do

| Rule | Mark |
|---|---|
| fields, membership, implications, handle descriptor (`canonical_prefix`, `decimal_width`) | T |
| typed `edge` targets, `inverse`; closed `sections` | L |
| handle uniqueness per prefix across live, archive and graveyard | N? — only `note_id` uniqueness is declared `[R identifier_schemes A1 gap]` |
| mint every handle at landing; rewrite provisional handles in the branch diff | N, load-bearing for every kind |
| a landed body diff changes link targets only, from a buried note to one reachable by `superseded_by` (chain walk) | N |
| a live note linking a buried note is listed, with the `change` classes along the chain | N, load-bearing for S9 |
| every frontmatter relation target is linked in the body | N |

Without Lynkeus: exactly today's situation — hand minting, silent double mints.

### 5.7 Scenarios

**S1.** TPM writes `REQ-00012-…` (5.8) after one question round; modeller has
`TERM-007-account-billing`. Sessions: 3. G1(d): 4 notes.

**S2.** Reword → `REQ-00031`; meaning → `REQ-00044`. Old references resolve to the buried
`REQ-00012`; reaching the current statement is a walk of `superseded_by` (two hops here), by
Lynkeus or by hand. Classes come from the `change` fields along the chain.

**S3.** `TERM-007-account-billing` and `TERM-019-account-identity`, each with `domain` and
`distinct_from`. Rename → `TERM-031-billing-account-billing`; redefinition → `TERM-044-…`. The
events differ by `change`. In a sentence the number says nothing; the display text does.

**S4.** `REQ-00051` and `REQ-00052` supersede `REQ-00044`; the anchor on `REQ-00044`'s path is
`stale`; the test writer follows `superseded_by` and chooses. Pin from code: not expressible.

**S5.** All four notes get provisional handles; Lynkeus numbers them in merge order and rewrites
the second branch's mentions.

**S6.** No TPM on lean: the main session writes the requirement under the two skills. The author
role differs between profiles, which is one author per kind *per profile* but two descriptions of
the judgement to keep in step.

**S7.** `REQ-00012` → the glob of 5.2.

**S8.** As 2.7; `INV-3` → `INV-00003` with `formerly`.

**S9.** C links `REQ-A` and `TERM-B` in body and frontmatter; successors land and the old notes
are buried.
- *Found:* C is live and links buried notes; listed with the classes along each chain. The change
  that buries a `meaning` predecessor sets `status: in-question` on its live dependents.
- *Who decides:* the author role of C's kind.
- *Still valid:* body and frontmatter links repointed to the chain's live end; `status` back to
  `accepted`; `revalidated: <date>`.
- *Not valid:* a successor of C, with a new number.
- *Undecided:* `status: in-question`; links still lead into `graveyard/`.
- *Prose against frontmatter:* both are repointed; the frontmatter relation is what is classified.
  Because a successor has a different slug, a repointed body link shows a different target text in
  source view while its display text stays.
- *Lynkeus:* the chain-walk rules above.

### 5.8 Example notes

`requirements/2026/12/REQ-00012-refund-within-fourteen-days.md`

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
aliases:
  - "REQ-00012"
status: accepted
nature: functional
change: first
supersedes: []
superseded_by: []
domain: "[[billing]]"
serves: ["[[D-014-fewer-support-contacts-is-the-goal-for-billing]]"]
rests_on: ["[[D-012-refunds-return-to-the-paying-instrument]]"]
blocked_by: ["[[OQ-007-refund-window-for-annual-plans]]"]
uses: ["[[TERM-007-account-billing]]", "[[TERM-008-refund-billing]]"]
authorship: agent
---
# REQ-00012: Refund within fourteen days

## Demand

When a customer asks for [[TERM-008-refund-billing|a refund]] within fourteen days of a charge on
a monthly plan, the system returns the full charge to [[TERM-007-account-billing|the account]]
that was charged, without a support agent taking part.

## Fit

A charge refunded through the product on day fourteen is returned in full and shown in the
account's history; the same request on day fifteen is refused with the reason shown. No support
ticket is created in either case.

## Why

[[D-014-fewer-support-contacts-is-the-goal-for-billing|Billing's goal is fewer support contacts]],
and refunds cause most of them. The money goes back where it came from because
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
Annual plans are left out while their window
[[OQ-007-refund-window-for-annual-plans|is still open]].
```

`vocabulary/2026/12/TERM-007-account-billing.md`: frontmatter as candidate 1's concept note with
`aliases: ["TERM-007"]`, `domain: "[[billing]]"`,
`distinct_from: ["[[TERM-019-account-identity]]"]`; H1 `# TERM-007: Account (billing)`; body as in
3.8 with `[[TERM-019-account-identity|the account a person signs in with]]` and
`[[TERM-011-payer-billing|payer]]`.

**Supersession.** `requirements/2027/01/REQ-00031-refund-within-fourteen-days-of-a-charge.md`
with `supersedes: ["[[REQ-00012-refund-within-fourteen-days]]"]`; the old note at
`graveyard/2027/01/REQ-00012-refund-within-fourteen-days.md`.

**Homonym.** `TERM-007-account-billing` and `TERM-019-account-identity`: same word, two numbers,
the domain in the slug by convention and in `domain` by declaration.

### 5.9 Advantages, drawbacks, failure, tentative

**Strongest advantages.** The smallest change to kadmos and to what `SK/config` already tells
agents; no decision is revised beyond the owner's own ruling; landed and new notes share one
grammar; ids are short, which models copy most reliably `[R identifier_schemes B7]`; descendants
that already use `PREFIX-NNNNN` adopt it without a second scheme.

**Real drawbacks.** No item identity: a rename, a reword and a redefinition all change the number,
so a commit message or a head that remembers `REQ-00012` holds a dead number after any change.
Numbers are mute; for terms this is what the owner called insufficient `[O]`. An id needs a
lookup to become a path. Dense counters let a guessed number resolve to a real, wrong note (T10).
Every kind depends on Lynkeus's mint. The relay to the owner stays.

**What would make it fail.** Lynkeus not minting at landing (then the recorded double mint
recurs for every new kind); chains long enough that walking them is the normal way to read;
reviewers no longer trusting numbers in old commit messages.

**Tentative.** Handle uniqueness in Lynkeus; that display text suffices to make numbered terms
readable in prose; Obsidian resolving unique `HANDLE-slug` basenames is today's practice and the
least uncertain of the three.

### 5.10 Characteristics and goals

| C | Observation |
|---|---|
| C1 | Examples pass (a)–(c); H1 repeats the handle; (d) 4 notes. |
| C2 | References pin a note; current statement by chain walk; classes along the chain; no pin from code. |
| C3 | Regular grammar; minted; counter for every kind — not "only where cited by number"; path by glob; landed ids untouched. |
| C4 | Reword 1/1/1 + repoints, 1 id; split 2/1/1, 2 ids. |
| C5 | Homonyms by number + slug + field; `not` greppable; rename ≠ redefinition by `change`; mappings are fields. |
| C6 | No revision besides the D-062 extension the owner ruled. |
| C7 | 5 N-rules, two load-bearing (mint, staleness), one doubtful (handle uniqueness). Nothing better than today before Lynkeus. |
| C8 | 3 new kinds (requirement, invariant, domain), `term` reworked; 2 skills; agents unchanged. |
| C9 | One author per kind per profile, but the requirement author differs between profiles; relays as today; curator `consistency_checker`. |
| C10 | Fewest files touched: `SK/config` already names these homes. |
| C11 | Lynkeus mint; little else. |
| C12 | Coherent but thin: the whole continuity of reference rests on the repoint rule being carried out. |
| C13 | S1: 3 sessions; G1(d): 4 notes. |

G1 reached · G2 partly (no item; chain walk) · G3 partly (counter everywhere; lookup) · G4 reached
· G5 reached with mute ids · G6 partly (every change mints) · G7 reached with relays kept · G8
reached as a list · G9 reached, cheapest · G10 reached by reuse of `decision`.

---

## 6. The trade-off between them, and what could flip it

| Question | 1 Named revisions | 2 Item roots | 3 Numbered statements |
|---|---|---|---|
| A reference refers to | a revision; item = shared name | the item (root); a statement on purpose | a note; no item |
| Id | name + revision, expands to path | number or name, expands to path | number, glob |
| Minting | none for new kinds | Lynkeus for two kinds | Lynkeus for all |
| Small change touches dependents' bodies | yes (repoint) | no | yes (repoint) |
| S9 record | `status: in-question` + `revalidated` | `as_of` repointed | `status: in-question` + `revalidated` |
| Notes per item | 1 | 2 | 1 |
| Decisions revised | D-015 (named handle) | D-015 (handle field, aliases) | none |
| Product judgement | main session, skill | `product_manager` agent, questions as notes | TPM agent, relayed |

Tensions: T1 — 1 toward sayable (domain in id), 2 per kind, 3 toward stable mute. T2 — 1 and 2
drop dated homes for new kinds; 3 keeps a lookup. T3 — all: fields checked, body must link every
field target. T4 — all pay a note per redefinition; 2 makes a rename nearly free (tentative). T5 —
unresolved in all three: no candidate gives a reading order for a domain beyond the `DOM` note and
backlinks. T7 — 1 and 3 keep staleness loud; 2 moves loudness to `as_of`. T8 — 1 directory level,
2 mixed, 3 field. T10 — 1 sparse, 2 dense for two kinds, 3 dense. T11 — 1 direct, 2 durable relay,
3 relay. T12 — curator finds, author roles decide, in all. T13 — `term`, `also`, `not` are
free strings and may hold Russian words in all three; ids and aliases stay Latin; this hurts a
Russian-worded domain in candidate 1 and 2, where the word is also the id's mnemonic.

**What could flip a comparison (PSDA.9).** (a) If Obsidian mishandles `.`/`~` basenames,
candidates 1 and 2 need another separator and lose nothing else. (b) If Lynkeus cannot rewrite
provisional handles at landing, candidate 3 falls back to today and candidate 2 loses its
requirement numbers (it could take candidate 1's names). (c) If real requirement histories show
that rewords far outnumber meaning changes, candidate 2's dependents-untouched property weighs
more; if they are rare, its two notes per item are pure cost. (d) If the owner rules that term
labels in frontmatter are content, candidate 2's rename costs the same as the others'.

**A remark on the characteristics (I still reported against them).** C8 counts kinds, fields,
agents and skills; it does not count notes per item, which is where candidate 2 pays most. C13
catches part of it. I state it so reviewers do not read candidate 2's cost off C8 alone.

## 7. Synergies, and elements worth combining

**Inside the candidates.**
- *Basename = id* (1, 2) pays four times: path expansion, vault-unique basenames (homonyms and the
  flat graveyard), Git conflicts in place of a mint for named kinds, and a string test for
  "same item" when Lynkeus checks a repoint.
- *The `change` field* pays three times: the trace of what sort of change it was (G6), the
  outdated-equivalent / suspect split that decides whether a repoint needs a judgement (S9), and
  the narrowing of CAD-FR-32.
- *Body must link every frontmatter target* closes the drawback of woven prose (relations
  invisible to a checker) with the drawback of fields (relations invisible to a reader).
- *Questions as open-question notes* (2) pays three times: the owner channel, `blocked_by` on the
  requirement, and "never asked twice".
- *Title in `aliases`, no slug* (2) removes the lying basename and makes Obsidian produce piped
  links, which is the prose-link rule's hardest part.
- *`as_of`* (2) separates naming from reliance, so the owner's "is the third note still valid"
  becomes one frontmatter edit with no status vocabulary.
- *`spec-notes` shipped by kadmos and pinned by a devbox test* closes K1 and KP for the agent side
  without waiting for Lynkeus.

**Worth combining with other planners' candidates.**
1. Named ids for concepts with candidate 2's numbered requirements — "counter only where cited by
   number", literally.
2. `as_of` can be added to candidate 1 or 3 to record the judgement, replacing `in-question`.
3. The mapping note with a loss statement (2) fits any glossary design.
4. Main-session product judgement (1) with open-question notes as the durable record (2).
5. The generated `domain_model.md` projection and the `formerly` field, for any migration.
6. Roots only for kinds whose items are long-lived and often reworded (requirements), single
   notes for the rest — a mixed form I did not work as a whole candidate.

## 8. A.7 review of this file

1. **Acting subject.** Actions are given to the owner, a session holding a named role, Lynkeus,
   Obsidian or Git. Repaired: "the curator repoints" in candidate 1 — `consistency_checker` has no
   write tool, so it lists and author roles repoint. "kadmos checks" appears nowhere; kadmos
   declares.
2. **Distinctions used only where needed.** Role against session is used for the lean profile and
   for `product_manager` (agent on full, main session on lean). Skill against the work of writing
   is used for `spec-notes`.
3. **Description boundary.** The vault form, the agent set and a project's specification are kept
   apart; the example notes are instances of the form, not part of it.
4. **Method and work.** Migration steps and scenarios are planned orders and test situations;
   nothing was performed. The `change` class is a judgement by a role, not something Lynkeus
   establishes.
5. **Note, statement, item, concept, term, identifier, path.** Repaired: an earlier draft said
   "the term is renamed" for a new note revision; a term is a designation held in `term`, the
   concept keeps its meaning, the note is replaced or (candidate 2) its frontmatter edited.
   Candidate 3 keeps the kind name `term` for a note that carries a concept and says so. An id
   "expands to" a path in 1 and 2 and "is looked up" in 3; the two are not called the same. In
   candidate 2 the root is a note *about* the item and is not the item; "item" stays what the
   reader means.
6. **Grouping.** "The agents" is not used as an actor.

## 9. Tentative, unverified, not done

- **Not verified, all candidates:** what Lynkeus's language can express beyond what kadmos's own
  specs show; every row marked N or L. The descendant vaults (the D-007 cases for each new kind).
  Any behaviour of Obsidian: basenames with `.` and `~`, alias insertion, resolution of frontmatter
  links. No real `spec.md` or `domain_model.md` was examined, so how often items are reworded is
  unknown.
- **My inferences, not settled:** the U8 test; that frontmatter may carry a term label under the
  owner's ruling; that a need stays stable enough to carry identity; that a `domain_model.md`
  projection can be generated faithfully enough for `tla-plus`; that a partial revision of D-015
  is made by a new decision without burying D-015.
- **Not done:** no reading order for a whole domain (T5) is designed in any candidate; deliberate
  pinning from code (CAD-FR-32) is closed only in candidate 2; scenario and work-stream kinds of
  CAD-FR-19 are left out; the exact list of devbox-setup files per migration step is given by
  group, not file by file; kadmos's own `.agents/skills` were not read.

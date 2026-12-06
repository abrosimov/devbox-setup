# Consolidated candidates after synthesis (stage 2b of 4)

Stands on `00_owner_brief.md` (section 7 is binding: landed bodies stay immutable; the only
admitted change to a landed note is repointing its links to successors, and a repoint is the
occasion of a judgement — scenario S9), on `01_goals.md` (goals, tensions, scenarios and
characteristics used unchanged) and on the four planner files `02_planner_{A,B,C,D}_*.md`, read in
full. Nothing is implemented; no file but this one was written. Nothing here ranks or recommends.

**Marks.** `[F path]` fact read in a file in this session · `[P x]` claim or design element of a
planner candidate (x is one of the twelve tags below) · `[R]` finding of the research report as
relayed by the goals file or a planner · `[O]` owner statement in the brief · `[I]` my inference ·
`[U]` unverified premise. Paths without a prefix are in `/home/user/kadmos`. `AG/`, `SK/`, `CMD/`
are `roles/devbox/files/dot_ai/{agents,skills,commands}/` in devbox-setup.

**Tags of the twelve planner candidates.** A1 Named revisions · A2 Item roots and statement
revisions · A3 Numbered statements · BW Woven prose on today's rails · BA The address is the name ·
BP Passages with anchored statements · CA Entry cards · CB Controlled language · CC One statement
kind · D1 Posture and skill · D2 Product manager and desk · D3 Analyst and ontologist.

**Tags of the five consolidated candidates** (two letters, to collide with nothing in the goals
file): **KN** Kept numbers · **NE** Named editions · **IS** Items and statements · **DF** Domain
folders · **CP** Capability passages.

**Words.** As `01_goals.md` §0. Added: an **edition** is one landed note that states an item
(planner A says "revision", C "edition"); a **stem** is an identifier without its edition suffix
and names the item; a **holder** is the model session that follows a role description in one run.

**FPF patterns applied, and what each changed here** (Solution and checklist read for C.38, C.32.PAD
and A.7:14; the others applied from the planners' use of them and their headings — said plainly
in section 12).
- C.38 (4.1 steps 3–5, 4.2 parity view) — section 1 puts all twelve candidates on one set of
  decision questions before anything is merged; a prerequisite shared by every way (the repoint
  check, the mint) is kept as its own row instead of being hidden in a candidate.
- C.32 / C.32.PAD — each consolidated candidate is given as parts, what each part carries and which
  property of another part it relies on (the "holds together because" line), with its trade-off,
  accepted loss and reopen condition; no candidate is a feature list. No decision is taken (PAD's
  readiness test is what section 10 prepares, not what this file does).
- B.5.2 / B.5.2.1 — five rivals are kept that differ on the first unsupported dependency of
  `01_goals.md` §1.5; one family that four planners reached independently is *not* allowed to
  absorb the others.
- C.40 / C.39 — elements three or four planners agree on are stated once as reusable base
  (section 2); withdrawn or failed combinations are kept as findings (section 4).
- PSDA.9 — section 9 lists what could flip a comparison and the cheapest test.
- A.7 — vocabulary above; the six-check review is section 11.

---

## 1. The decision points on which the twelve candidates differ (C.38 parity view)

Each row is one independent axis; cells group the candidates by their choice.

| # | Decision point | Choices and who takes them |
|---|---|---|
| X1 | **What a reference refers to** | *One landed note, no item key*: A3, D3. *One landed note, item is a field*: BW (`lineage` = first handle), D2 (`origin` = first `note_id`). *One landed edition, item is the stem of its name*: A1, BA, CA, CB, CC, D1. *A paragraph of an edition; the kept anchor is the item*: BP. *The item itself, through a root note that outlives its statements*: A2. |
| X2 | **Is the identifier the basename and the path** | *Yes, path by rule*: A1, A2, BA, BP, CA, CB (fact types need one lookup), CC, D1, D3. *No, glob or search*: A3, BW, D2. |
| X3 | **Which kinds keep a counter** (decisions and open questions keep theirs everywhere) | *Every new kind*: A3, BW, D2. *Requirement and invariant*: A2, BA (per domain), D1 (+goal), D3 (per domain, +goal). *Rules only, per domain*: CB. *None*: A1, BP, CA, CC. Nobody keeps a counter on terms except A3, BW, D2. |
| X4 | **Where a domain lives** | *Directory level under each home and a segment of every id*: A1, BA, BP, CA, D3. *One directory holding everything (one kind)*: CC. *A domain note and a field, nothing in id or path*: A3, BW, CB (flat homes, id still starts with the domain word), D2. *Per kind — in the id for concepts, a field for requirements*: A2, D1. |
| X5 | **Unit carried by one note** | *One statement*: A1, A3, BW, BA, CA, CB, CC, D1, D2, D3. *One capability with anchored demands; invariants inside the term note*: BP. *Root plus statement pair per item*: A2. |
| X6 | **Where a typed relation lives** | *Authored frontmatter edge; body must also link the target*: A1, A2, A3, CA, CC, D2. *Both, checked equal in both directions*: BW. *Prose only, typed by target kind and section*: BA, BP, CB. *Prose authored, frontmatter derived by script from the kinds of both ends*: D1, D3. Same-kind relations (refines, broader, part-of, mappings) are stated fields in all. |
| X7 | **Kinds** | *1*: CC (`statement` with `job`). *2 + term*: BP. *3 + term*: A3, CA. *4 + term*: BW, BA, D1, D2, D3. *5*: A1. *6 + term*: CB (adds `fact-type`, `review`). *9*: A2. A goal kind: A1, A2, BW, BA, CB, D1–D3; none: A3 (a decision), CA, CC, BP (a paragraph). A mapping note: A2, CA, CB, CC; mapping fields on the term: A1, A3, B, D. |
| X8 | **Designations (preferred, admitted, forbidden)** | *Editable frontmatter — a rename is one edit, no successor*: CA, CB, CC, and A2 (marked tentative). *Part of the statement — a rename is a successor*: A1, A3, BW, BA, BP, D1, D2, D3. B refuses the first reading explicitly on the ground of brief §7. On rename the id: keeps its word (A1, CA, D1), is mute (A2 req, A3, BW, D2), or changes (BA, BP, D3). |
| X9 | **S9: record, "undecided", shortcut** | *Record on the dependent*: `status: in-question` + `revalidated` date (A1, A3); the repointed relation itself (BW); `confirmed_under` (BA, BP); `revalidated` list (CA); `as_of` repointed (A2). *Record as a note per change set*: `review` (CB); open question + answer (CC); a revalidation working record (D1–D3). *Undecided is stored*: A1, A3 (status), CC (`in_question`). *Undecided is derived from the stale link*: A2, B, CA, CB, D. *Landing gate — settle or cover by an open question in the same change set*: D only. *Pin on purpose*: `pinned_to` (B), `keeps` (CA, CC), linking a statement (A2), under an open question (D). *Reword shortcut — batch repoint without per-note judgement*: all twelve, all flag it as the owner's call. Statement kinds against record kinds: stated by B and C, implied by D's exemptions, absent in A. |
| X10 | **Holder of product judgement, and the path to the owner** | *Main session under a skill, 0 relays, both profiles*: A1, BA, CA, CC, D1. *Agent on full, main session on lean*: A2 and CB and BP (`product_manager`), A3 and BW (TPM kept). *Agent in both profiles*: D2 (+steward), D3 (merged analyst). A2 alone turns the relay into durable open-question notes. |
| X11 | **`domain_expert` and `domain_modeller`** | *Expert = independent challenger, writes no specification kind; modeller owns vocabulary and invariants*: A1, A2, A3, BA, CA, D1, D2. *Expert writes terms*: BW (modeller: invariants), CB (modeller: structure). *Expert merged away*: BP (into manager and modeller), CC (into one steward), D3 (into the analyst). |
| X12 | **Where note-writing mechanics live** | One skill in all twelve. Tie to kadmos: skill text shipped in kadmos `distribution/` and pinned by a deploy test (A); rules copied into a hook script pinned by a deploy test (B); a deploy test on names and grammar (C); the skill restates nothing and the script reads the vault's own templates and directory specs (D). Write-time guard before Lynkeus: a hook script (B, D1, D3); a landing agent (D2); none (A, C). |
| X13 | **Who curates** | `consistency_checker` with a vault scope, findings only: A1, A3, BW, CA, CB, CC. A new read-only `spec_auditor`: D1. A steward that also lands: D2. The kind's author roles only: A2, BA, BP, D3. |
| X14 | **A code anchor left on a buried note** | Declared on the buried note: `code_follows` (B), `anchors_kept` (CA–CC). Expressed by the target: anchor on a root follows, on a statement pins (A2). Not expressible; waits for kadmos's answer to CAD-FR-32: A1, A3, D. |
| X15 | **Bridge for readers of `domain_model.md`** | A generated file or view (A: projection script; D: `vocab --legacy`). Dual write by the modeller (B, C). |

Asked of Lynkeus (the remaining decision point) follows from X1–X9 and is given per consolidated
candidate.

**Facts settled where planners disagreed** (read in this session):
- D-006 bans Cyrillic in `aliases` only; "the first alias is the canonical entity ID … additional
  English aliases are admitted" `[F decisions/2026/06/D-006-cyrillic-aliases-banned.md:20-31]`. So
  a title or a Latin label *after* the identifier in `aliases` is inside the accepted rule (D1, D3
  did this; C held back for lack of the text; BA dropped the id from `aliases`, which is outside
  it). A non-Latin preferred term can live in a plain field, not in `aliases`.
- D-005 (`vocabulary/` adopted, subdirectories per bounded context) is `accepted` with an empty
  `superseded_by` `[F decisions/2026/06/D-005-vocabulary-directory-adopted.md:12-15]` — D3's doubt
  is closed.
- The root spec binds the typed-id role to `aliases` `[F .vault-spec.txtpb:32-35]`; whether
  Lynkeus tolerates further entries there stays unverified (U2).
- `open-question` already has a `blocks` field `[F open_questions/.vault-spec.txtpb:35]`.

---

## 2. Shared base (belongs to every consolidated candidate)

Everything here was reached independently by three or four planners. It is stated once; a
candidate section gives only what it adds or does differently. Disagreements in detail are marked.

### 2.1 Reading and writing

| # | Element | Who | Detail and disagreement |
|---|---|---|---|
| B1 | **A link sits on the words that name the linked thing; those words are the display text.** Strip the brackets: the sentence still reads. Delete every parenthesis: no link is lost. No section consists only of links. First mention in a section is linked, later ones are plain words. A bare link is right in frontmatter and when the sentence is about the note. | A 2.2, B 2.1 L1–L8, C 2.2(c), D 2.4 | Lands as a kadmos standard, which also answers CAD-FR-21 by decision. B measured that a readable basename does not by itself stop trailing links (7.1 % against 8.7 % in kadmos's own notes `[P B 0.2, a count by script]`), so the rule and a check are needed whatever the id scheme. |
| B2 | **One demand per unit; "how we would know" is a mandatory section; acceptance is written once**, by the requirement's author, each case ending in a block id; the planner cites the block and stops writing `AC-n`. | A 3.3 (`Fit`), B 2.1 S2 (`^ac-1`), C (`Check`), D 2.3 (`^a1`) | Sentence form (EARS capitals in B, "shall" in D, a `modality` field in C) did not converge and no evidence ranks them `[R]`; left to the standard. |
| B3 | **Statement kinds are kept current; record kinds are kept as written.** A link from a live requirement, term, invariant, domain, goal or mapping to a buried note is an unsettled dependency; a link from a decision, open question, answer, deliberation, changelog entry or revalidation record into the graveyard is a citation and is never repointed (D-064 clause 3 stays true for them). Each kind declares which it is. | B 2.2, C 2.2(e), D 2.7(2) by exemption | A did not state it; without it the repoint rule would flag every historical decision. |
| B4 | **U8.** A requirement or invariant is a standing statement a test of the product could check; a decision records a choice among options at a time; a standard binds how notes and work are done. `external-feature-requirement` and its 34 landed notes are untouched: a demand one repository files against another. Decisions and open questions keep `D-NNN`, `OQ-NNN`. | all four | — |
| B5 | **Kinds: the smallest set.** A carrier for a demand, a concept with its terms, an invariant, a domain; no scenario, persona, metric, assumption, risk or work-stream kind (an assumption that blocks is an open question). | all four | Whether a goal is a kind differs (X7) and is decided per candidate. |
| B6 | **A concept entry** carries `preferred`, `admitted`, `forbidden`, `former` and a `category` (entity, value, event, command, actor, state, aggregate, role — it replaces the modeller's Commands / Events / Actors tables `[P D 2.2]`). Relations between concepts are a closed list: `broader` and `part_of` inside a domain (acyclic edges); `same_as`, `narrower_than`, `broader_than`, `overlaps`, `distinct_from` across domains. A homonym is two entries, one per domain. | all four (field names differ) | C adds `meta_kind`; only C, so not base. |

### 2.2 Change

| # | Element | Who | Detail and disagreement |
|---|---|---|---|
| B7 | **`change` on every successor**, a closed list asserted by the author role (a judgement, not a check): `new` · `reword` · `rename` · `meaning` · `split` · `merge` · `context` (written because something it depends on changed) · `move` (only where a domain is part of the id). Retirement is a status with burial and no successor. | all four | Lists differ in two members; this is their union. C leaves `rename` out because in C a rename is not a successor (X8). |
| B8 | **The repoint rule** (a kadmos decision extending D-062 point 3, and a successor of the standard `landed-note-lifecycle`): in a landed note of a statement kind, the target of a link — in the body or in a frontmatter relation — to a superseded, buried note may be rewritten to a note reachable from it through `superseded_by`. Only the target changes; display text and every other byte stay; a link that had no display text gains one equal to what it showed (`[[old]]` → `[[new\|old]]`). | all four; the last clause is B's | D-062 today admits a target rewrite only to follow a *moved* note `[P B, C, D quoting the standard]`. |
| B9 | **The S9 procedure, common part.** (1) *Found*: every live statement-kind note with a link or relation to a buried, superseded note that it does not declare as pinned. (2) *Judge*: the role that authors the dependent's kind; one judgement per dependent even when several of its targets changed; a verdict that needs the owner reaches him through whichever holder talks to him, otherwise as an open question. (3) *Outcomes*: holds → repoint; does not hold → successor of the dependent (`change: context`), whose own dependents enter the same procedure; holds only against the old statement → declared pin; undecided → nothing is edited. (4) *After a split* the judge chooses which successor the sentence means; needing both is "does not hold". (5) *Code* is not a note: an anchor is changed by an ordinary code change by the file's owner. | all four for 1–3, 5; C and B for 4; "one judgement per dependent" is D's | Where the verdict is recorded and what "undecided" is differ (X9) — per candidate. |
| B10 | **Reword shortcut.** When every edition on the path from the old target to the live one is `reword` (or `rename` while the old word is still admitted), the role that reworded repoints all dependents in the same change set, without a per-note judgement, each still listed. | all twelve candidates | Every planner marks it as the owner's call. If he wants a judgement even then, every reword costs what a meaning change costs. |
| B11 | **Display text is never changed by a repoint**, so after a rename a sentence may say "account" under a link to an entry whose preferred term is "billing account". That gap is computable (display text against the target's labels): still admitted → valid, dated wording; now forbidden → the dependent does not hold and needs a reword successor. | B 2.3(5), C 2.2(f)5, D 2.7(6) | — |

### 2.3 Agents and tooling

| # | Element | Who | Detail and disagreement |
|---|---|---|---|
| B12 | **Ownership per kind, not per pipeline phase**: no kind has two author roles in one profile; the expert and the modeller no longer both write entities, invariants, events and constraints. The vocabulary is written *before* the first requirement that needs a word lands, by a role that is never skipped. | all four | Who owns terms differs only in BW and CB (the expert). |
| B13 | **Note-writing mechanics are described once, in a skill** loaded by every writing role and by the lean main session. Form (templates, directory specs, standards) is declared in the vault; the skill carries procedure. A deploy test ties the devbox-setup text to the kadmos distribution, which removes cause K1 rather than asking for discipline. | all four | A ships the skill text from kadmos; D has the skill restate nothing and read `{VAULT}/templates/<kind>`. Compatible: both are used (synergy Y12). |
| B14 | **A script and a write-time hook stand in for Lynkeus** on the pattern-checkable rules (id grammar, basename, links resolve, link-placement patterns, "a landed body diff touches only link targets"). It reports; the landed-body guard refuses. Neither is a pipeline hook, so both stay on a lean machine. | B 2.4, D1 4.3; A and C have the deploy test only | `[U]` Whether hooks can guard a vault that is another repository on a work machine `[P D]`. |
| B15 | **Commands pass the vault and the notes in scope** (`VAULT`, a `Spec:` line with ids) instead of `{PLANS_DIR}`; a holder opens those notes and follows links one hop, never a whole home. The rule lives in `SK/config`, which deploys on lean. | all four on `VAULT`; `Spec:` is D's | — |
| B16 | **Consistency over time is audit, not edit**: a read-only role lists contradictions, forbidden or former words in use, unsettled dependents; a successor is written by the kind's author role (T12). | all four | Which role: X13. |
| B17 | **Corrections that are not choices** (step M0): `SK/config` and `SK/tla-plus` take the D-065 anchor form, drop `anchored_by`, the never-existing `bdd-spec-writer` and the homes and ids kadmos never accepted. | all four | — |
| B18 | **Migration never starves a reader of `domain_model.md`**: writers switch before readers; meanwhile readers get the old shape; old `INV-n` ids stay joinable; consumers switch one file at a time; Codex and Antigravity follow last. | all four | Old shape generated (A, D) or dual-written by the modeller (B, C): the generated form is taken (synergy Y9). |

### 2.4 Migration skeleton used by every candidate

| Step | Change | Every consumer still has |
|---|---|---|
| M0 | B17 corrections; `SK/shared-utils` stops naming `PLANS_DIR` | everything as before |
| M1 | kadmos: decisions (kinds and their boundary with `decision`; the repoint rule; the prose-link standard; the identifier rule where a candidate has one), root and directory specs, templates, standards, `distribution/` | nothing in devbox-setup reads them yet |
| M2 | devbox-setup: the mechanics skill, `kadmos_note.py` with tests, the two hooks (`settings.json.j2` and its manifest), the deploy-test pin; commands pass `VAULT` and `Spec:` | legacy files |
| M3 | consumers read the vault first and fall back to the legacy file — the shape `AG/code_reviewer.md` already has `[P C, D]` | either source |
| M4 | the vocabulary owner writes notes; `kadmos_note.py vocab --legacy` prints the old glossary and invariant tables for unswitched readers | notes, or the generated legacy view |
| M5 | the product side changes (per candidate) ; requirement notes replace `spec.md`; the planner cites acceptance blocks | notes |
| M6 | existing artifacts are carried over one file at a time (S8) | notes with their old ids joinable |
| M7 | fallbacks removed; `se_output.schema.json` id pattern tightened (the fields are free strings today `[P B, C]`); `validate_config.py` forbids the old names | notes only |
| M8 | followers: Codex TOML adapters, `dot_agy` copy, `tests/deploy` for both | they read the legacy view until here |

Each step can be the last for a while.

### 2.5 What every candidate asks of Lynkeus

Marks as G8 asks. **T** = a clause seen in use in kadmos's own specs. **L** = in the language,
barely used there. **N** = new capability. "Stand-in" = covered by B14 until Lynkeus runs.

| # | Rule | Mark | Stand-in |
|---|---|---|---|
| LT | required fields, closed field sets, closed value lists, vault-wide uniqueness of a value, `supersedes`/`superseded_by` as inverse resolving edges, `superseded` ⇒ successor named and note buried, acyclic edges, cardinality | T | — |
| LL1 | relation fields with non-empty `target_kinds` (every `target_kinds {}` in kadmos is empty `[P A, B, C, D]`) | L | script |
| LL2 | closed, ordered `sections` per kind (used once, katoptron) | L | script |
| LN1 | a landed body's diff touches only link targets; each new target is in the `superseded_by` closure of the old; display text unchanged | N (D-062 already asks to tell a move-following rewrite from an edit) | hook refuses |
| LN2 | a live statement-kind note with a link or relation to a buried, superseded note that is not declared pinned is reported; in a record kind it is not | N | script reports |
| LN3 | `change` is present whenever `supersedes` is non-empty | N (implication on a non-empty list not seen) | script |
| LN4 | the "how we would know" section is non-empty once `status: accepted` | N | script |
| LN5 | a `forbidden` word used in a note of the same domain; display text against the target's labels (report) | N | script; in code it stays with the reviewer's C-10 |
| LN6 | mint counters at landing | N, assigned by the owner `[O]` | per candidate |

Truth of prose is on no list.

---
## 3. Synergies that worked

For each: the admitted drawback, the element from another planner that closes it, and which
consolidated candidates use it. All are `[I]` as combinations; the parts are planner elements.

| # | Combination | Closes | Used in |
|---|---|---|---|
| Y1 | **Keys per kind**: a name for kinds whose natural key is a word (concept, goal, domain), a counter only for kinds cited by number from code, plans and talk (requirement, invariant) `[P A §7.1, BA, D1, A2]`. | A3, BW, D2: mute term handles the owner called insufficient `[O]`. A1, CA: a slug-named requirement freezes a topic word and has no number to cite. | NE, IS |
| Y2 | **An edition suffix on every edition, the bare stem never a file** (A's `~1` from the first edition, against C's bare first edition). The stem then names the item unambiguously in a commit message, and its path stays unoccupied. | Ambiguity "item or first edition" in C. And a hedge `[I]`: a vault that starts with editions can later add a root note at the bare stem for a kind whose rewords prove frequent, without renaming a landed note (D-042 safe). | NE, DF, CP; IS uses the stem for the root |
| Y3 | **A relation is authored once, in prose; the script derives the frontmatter relation fields from the body links by the kinds of both ends; Lynkeus checks the fields as typed edges** `[P D1 derived relations + BA "the kind is readable in the target" + BW edges as the one mechanism Lynkeus is known to have]`. | BW, CA, CC, A: every dependency written twice. BA, BP, CB: relations in prose "cannot be checked by anything kadmos is known to have". CB: the heaviest Lynkeus demand (reading body links by section) moves into the devbox script; what is asked of Lynkeus drops from N to L (typed targets) plus one agreement check. | KN, NE, IS, DF, CP |
| Y4 | **Labels after the identifier in `aliases`** (D-006 admits it, section 1) + Obsidian's alias completion `[P BA, C §6.7, D1]` + a `[[?account\|account]]` placeholder that the *script* resolves against the domain's vocabulary `[P D2, there done by a steward]`. | Mute or long targets while writing (KN most of all): the writer types the word, the tool writes the target. The unlinked-mentions panel finds a concept by its word. | all; load-bearing in KN |
| Y5 | **Derived "in doubt" + a record per change set + a landing gate**: undecided is the stale link itself `[P B, CA, CB, D]`; the verdicts and their reasons are sentences in one record note per change set `[P CB review, D revalidation record]`; a supersession lands only with its dependents settled or covered by an open question whose existing `blocks` field names them `[P D 2.7(5), CC]`. | A1, A3: a stored `in-question` status someone must set and can forget. CA: the reason for "holds" only in Git; the joint judgement stored as two list entries. CC: accepted-but-in-doubt must be shown as `proposed`. D3: no trace at the note. | NE in full; KN, DF, CP in part (they differ on the record) |
| Y6 | **The main session holds product judgement; the challenge is a separate holder's run and a condition of acceptance; every question to the owner and his answer are an open-question note and its answer note** `[P A1, BA, CA, D1 + A2's durable channel]`. | D1, BA: "the main session judges its own framing; independence rests on the expert being started". Relay loss (K14) and "asked twice". | NE |
| Y7 | **The role's method is one skill; an agent file is a thin wrapper that adds isolation** `[P A2, BP, D §8.8]`. The same text serves a subagent holder and the main session. | A3, BW: "two descriptions of the judgement to keep in step" between profiles. Lean (K12): the requirement kind always has an author. | KN, IS, CP |
| Y8 | **`consistency_checker` with a vault scope** (exists, deployed on lean, has no write tool `[P A, C]`) instead of a new auditor or a landing steward; plus the modeller's **domain sweep** `[P D3]`. | D1: one more agent. D3, BA, BP: nobody looks across domains. D2: a run and a hand-off on every batch. | all five |
| Y9 | **One generated vocabulary view does three jobs**: the reader's input (25–35 tokens per concept against a 3–8k-token model file `[P D 2.1, an estimate]`), the reviewer's list of forbidden and former words, and — with `--legacy` — the migration bridge. Old `INV-n` numbers are kept in the new id where the grammar allows `[P BA]`, in `former_ids` otherwise `[P A, C]`. | B, C: dual write keeps the modeller writing a monolith by hand through migration. | all five |
| Y10 | **The buried note says what its code anchors mean**: `code_follows: [[successor]]` while the implementation has not moved (the anchor is work to do), or `anchors_kept: <reason>` when the anchor is true as it stands (the three daidalos tests of CAD-FR-32) `[P B 2.3(6) + CA 3.5(7)]`. An anchor on a buried note with neither is a defect. Decided in kadmos directly, as the owner asked for kadmos changes `[O]`. | A1, A3, D: "left on purpose" not expressible; D-065 keeps the anchor free of relation words, so the declaration sits on the note side. | KN, NE, DF, CP; IS expresses it by the target |
| Y11 | **Two authoring roles challenge each other's kind**: the modeller must read every demand to define its words and returns each sentence it cannot formalise as an objection `[P BP 5.6]`; the analyst validates the modeller's definitions against the domain `[P D3]`. | D3: the independent challenger is gone. CC: the one who doubts and the one who writes are merged. | DF |
| Y12 | **Two ties instead of one**: kadmos's `distribution/` ships templates and specs and a deploy test pins the skill to it `[P A, B, C]`; at run time the script reads the vault's *own* directory specs `[P D 2.6]`. | A: a descendant vault whose templates lag kadmos. D: nothing fails in devbox-setup when kadmos changes. | all five |
| Y13 | **Homonym guard as a field, positive correspondence as a note**: `distinct_from` plus the "it is not …" sentence in the entry `[P A1, B, D]`; a mapping note with Relation / Loss / Use only for `same_as`, `narrower_than`, `broader_than`, `overlaps`, the relations that have a loss to state `[P CA, A2]`. One relation is never stated in two carriers. | A1: "mappings are fields, with no body to state what is lost". CA: a note for every disjointness. | NE, IS; DF uses the mapping statement; KN and CP fields only |
| Y14 | **In the root form, the two frontmatter links that move — the root's pointer to its live statement and a statement's `as_of` — are exactly the owner's admitted change** (a link repointed to a successor), and the `as_of` repoint is the judgement `[P A2; the reading against brief §7 is mine]`. | The worry that item roots sidestep the ruling. | IS |
| Y15 | **Kind word inside a one-folder domain**: C-A's middle segment (`billing.req.…`, `billing.inv.…`) inside C-C's single directory. | CC: a definition and a demand wanting the same slug; a link target that does not say what it points at, so "uses must point at a definition" needed a new Lynkeus capability. Now the script checks it by name. | DF |
| Y16 | **Competency questions as ordinary open questions** resolved by the entry that answers them `[P CB]` — a derived "is the model done?" with no new kind. | Optional in any candidate; not load-bearing anywhere. | offered, not counted |

## 4. Combinations that do not work (findings)

| # | Combination tried | Why it fails |
|---|---|---|
| N1 | **An item-level link target without a root note** — the live edition always sits at the bare stem path and the buried one is renamed. | Burial keeps the file name `[P B, C quoting landed-note-lifecycle]`, and D-042 forbids a vacated path being reused by another `note_id`. A link that follows the item needs a note that *is* the item's carrier. This is why IS exists as a separate candidate and cannot be folded into NE. |
| N2 | **Designations in editable frontmatter as the default** (a rename costs one edit) `[P CA, CB, CC, A2]`. | Brief §7 admits link changes only; a preferred term is part of what a glossary entry states `[P B §9]`. Formally frontmatter is editable today, so it is the owner's reading that decides (question Q3). No consolidated candidate relies on it; each says what it would save. |
| N3 | **Item roots × acceptance cited by block from code.** | A test that exercises one acceptance case must anchor `…~2.md#^a2`, i.e. a statement, which goes stale on every reword. "Code follows the item" holds only for an anchor on the whole requirement. IS keeps both and says so. |
| N4 | **Section-typed relations with no frontmatter mirror** (BA, BP, CB as written). | Their one check is a capability nobody has seen in Lynkeus; with the mirror of Y3 the pure form buys nothing more. Dropped as a standalone choice. |
| N5 | **A landing steward together with script and hooks** (D2 + D1). | Redundant: the steward's uniformity is what the script gives deterministically; D2 itself notes its advantage then "shrinks to bookkeeping". It adds a run, a hand-off and two agents to the lean set. Kept only as the fallback named in section 9 (hooks cannot guard an external vault). |
| N6 | **Passages × per-demand lifecycle or item roots.** | A demand inside a passage cannot have a status, a successor or a root of its own; one unsettled demand keeps the passage `proposed`. CP carries this as its defining cost. |
| N7 | **A stored "in question" status on the dependent** (A1, A3, CC). | It is a second thing to keep in step with the links, and CC found it collides with "`accepted` forbids …". Replaced by the derived state of Y5 everywhere. |
| N8 | **Domain in the identifier of a requirement** merged into NE. | A requirement may span two domains and domains are re-cut `[P A1, D3 drawbacks; R on classification inside ids]`; a concept, by contrast, *is* identified by its domain (D-065 item 7). NE and IS resolve T1 per kind; DF and CP keep the domain in every id as their own trade. |
| N9 | **Per-domain counters** (BA, CB, D3). | An extra demand on Lynkeus beyond "counters" `[O]`; with the domain out of requirement ids (N8) one vault-wide series is enough. DF and CP avoid counters altogether. |
| N10 | **Number plus slug in one basename with editions** (`REQ-42-refund-window~2`). | The slug freezes a topic word, and two branches minting the same number with different slugs merge silently — the recorded `TASK-00080` case `[R]`. The Git-conflict property needs basename = identifier exactly. KN keeps `HANDLE-slug` and therefore keeps the silent double mint until something checks handles. |
| N11 | **One statement kind × typed edge targets.** | Every target is a `statement`; kind-level checks become field-level `[P CC]`. Y15 moves the check to the name, by script; from Lynkeus it still needs "an edge constrained by a property of its target". |
| N12 | **Embedding the live statement in the root's body** (`![[REQ-12~2]]`, target repointed on each edition) to give the human zero hops in IS. | Untested in Obsidian here; it is a line that is only a link (against B1) and a second pointer beside `stated_by`. Recorded as an untested option, not used. |

---

## 5. The consolidated candidates: frame used for all five

**The choice they span.** The first unsupported dependency of `01_goals.md` §1.5 — what a reference
refers to — has three answers that cannot be merged (N1): *one landed note* (KN), *an edition of a
named item* (NE, DF, CP at three sizes of unit and two domain carriers), *the item itself* (IS).
Around it: where the domain lives, the unit of a note, how the S9 verdict is recorded, and which
holder has product judgement.

| | KN Kept numbers | NE Named editions | IS Items and statements | DF Domain folders | CP Capability passages |
|---|---|---|---|---|---|
| A reference refers to | one landed note; item = `lineage` field | one edition; item = stem of its name | the item (root note); a statement on purpose | one edition; item = stem | a paragraph of an edition; item = kept anchor |
| Identifier | `REQ-00012`, `TERM-007`; glob | `REQ-12~2`, `billing.account~2`; path by rule | `REQ-12` / `REQ-12~2`; path by rule | `billing.req.refund-window~2`; path by rule | `billing.spec.refunds~2#^req-1`; path by rule |
| Counter on new kinds | all | requirement, invariant | requirement, invariant | none | none |
| Domain | domain note + field | per kind: in id and folder for concepts, a field elsewhere | as NE | one folder per domain, first segment of every id | folder level under each home, first segment |
| Unit | one statement | one statement | need (root) + statement | one statement, one kind | one capability |
| S9 record | on the dependent (`confirmed_under`, `pinned_to`) | one `revalidation` note per change set | `as_of` repointed | open question + answer | `confirmed_under`, class computed per anchor |
| Product judgement | TPM agent (full), main session (lean), one skill | main session, both profiles | `product_manager` agent (full), main session (lean), one skill | `product_analyst` agent, both profiles | `product_manager` agent (full), main session (lean) |
| D-015 identifier clause | untouched | extended | extended further (root and statement) | extended | extended, plus block-anchored statement ids |
| Lineage | A3, BW, D2 | A1, BA, CA, D1 | A2 | CC, D3, CA | BP |

**The agent arrangement is a second, nearly independent choice** `[I, from D §8.1 "the S9 role rule
… fits any vault form"]`. Each candidate carries the arrangement its parents argued for; the swaps
that stay coherent are named in each "holds together because" line. Three arrangements occur:
*posture* (main session under the skill, expert as challenger), *manager* (a thin agent wrapper
over the same skill on full, main session on lean), *analyst* (TPM and expert merged into one
agent, modeller as ontologist).

**Fixture for the worked examples** (same in all five). Domain *billing*; the demand "a refund
within fourteen days goes back to the account that was charged"; it rests on decision `D-012`, is
open on `OQ-007`, uses the concepts *refund* and *account*; *identity* has its own *account*.
Supersession case: the entry for *account* is **redefined** (it had exactly one payer; it
becomes the record of one contract, which may have several payers) and the entry for *refund* is **reworded**; the requirement is the third
note. The invariant "an account has exactly one payer" is a fourth, to show a "does not hold".

**Order of every candidate section:** (1) referent, U4, U8 · (2) identifiers and paths · (3) kinds
· (4) relations and link writing · (5) glossary and ontology · (6) evolution · (7) S9 · (8) kadmos
decisions · (9) Lynkeus · (10) agents, mechanics, curation · (11) migration · (12) worked notes ·
(13) S1–S9 · (14) advantages, drawbacks left, failure, unverified, lineage.

---
## 6. The five candidates

### 6.1 KN — Kept numbers (the conservative option)

*Identity stays where kadmos has it: one landed note, a counter handle per kind, `HANDLE-slug`
file names in today's homes. What is added is a field that names the item, the owner's repoint
rule carried through, and tooling that hides the mute handle from whoever writes.*
Lineage: A3 (the baseline carried to completion), BW (`lineage`, the writing rules, `pinned_to`,
`code_follows`), D2 (handles hidden from authors — but by script, not by a steward), base, Y3, Y4,
Y7–Y10, Y12.

**Holds together because** the handle is mute and changes with every successor, so (a) the item
needs its own carrier — the `lineage` field; (b) nobody may be asked to type or look up a handle —
the script mints, resolves `[[?word|word]]` and prints `show`; (c) uniqueness cannot come from Git
(N10), so the mint is the one load-bearing demand on Lynkeus. The agents are today's three,
re-pointed. Coherent swaps: the *posture* arrangement fits unchanged.

**(1) Referent, domain, U8.** A reference refers to one landed note `[P A3]`. The item is the set
of notes with the same `lineage` value — the handle of the first note of the chain `[P BW]`; the
current statement is the one live note of that lineage. A domain is a note `domains/billing.md`,
slug-named as standards are; every specification note links it in `bounded_context`, a typed edge
that replaces today's free string `[P A3, BW]`. Nothing about the domain is in a handle or a path.
U8 as B4.

**(2) Identifiers and paths.**

| Kind | Identifier | Path | Counter | From an id to the file |
|---|---|---|---|---|
| `requirement` | `REQ-00012` (prefix + fixed width, today's descriptor) | `requirements/2026/12/REQ-00012-refund-within-fourteen-days.md` | yes, Lynkeus mints at landing | `kadmos_note.py show REQ-00012`: glob `requirements/*/*/REQ-00012-*.md`, then `graveyard/*/*/…`, then the live note of the same lineage |
| `invariant` | `INV-00003` | `invariants/2026/12/INV-00003-an-account-has-one-payer.md` | yes | same |
| `term` | `TERM-007` (declared today, width 3 `[P B, C, D reading vocabulary/.vault-spec.txtpb]`) | `vocabulary/TERM-007-account-billing.md` | yes | same |
| `domain` | `billing` (basename, no handle) | `domains/billing.md` | no | direct |

A rename, a reword and a redefinition each produce a new handle; the handle of one note never
changes; burial keeps the file name. Landed `D-NNN`, `OQ-NNN`, `CAD-FR-NN` untouched. An id does
not expand to a path (T2 left as a lookup).

**(3) Kinds.** Three new (`requirement`, `invariant`, `domain`), `term` reworked; no goal kind —
what a requirement serves is a `decision` note that records the goal and its measure `[P A3]`.

| Kind | Frontmatter beyond the baseline | Body |
|---|---|---|
| `requirement` | `aliases` (handle) · `lineage` · `bounded_context` · `kind` functional/quality/constraint · `status` proposed/accepted/superseded/retired · `change` · `uses`, `rests_on`, `bound_by` (derived, Y3) · `refines` · `supersedes`, `superseded_by` · `confirmed_under`, `pinned_to`, `code_follows`, `anchors_kept` · `authorship`, `run` | `## Demand` one demand · `## Acceptance` cases with block ids, or threshold and measure · `## Why` reasons and what is open |
| `invariant` | as requirement without `kind`, `rests_on`; plus `formal` prose/formal/checked, `former_ids` | one sentence, present tense, no modal · `## Why` |
| `term` | `aliases` (handle, then Latin labels) · `lineage` · `bounded_context` · B6 fields · `status`, `change`, succession, S9 fields | definition sentence · what it is not · one example |
| `domain` | `status`, succession | what the domain covers, who uses it, its neighbours — statements, never a list |

**(4) Relations and link writing.** B1 applies; every link is piped, since `HANDLE-slug` is not a
phrase. The writer types `[[?account|the account]]`; the script resolves the word against the
vocabulary of the note's domain and writes `[[TERM-007-account-billing|the account]]`, or refuses
when the word has no entry or two (Y4). Relation fields are filled by the script from the body
links by the kinds of both ends (requirement → term = `uses`, → decision = `rests_on`,
→ invariant = `bound_by`); `refines`, concept relations and `bounded_context` are stated. An open
question names what it blocks in its own existing `blocks` field.

**(5) Glossary and ontology.** One `term` note per concept per domain; the body states the concept,
`preferred` / `admitted` / `forbidden` / `former` are its terms. The two "account" entries are
`TERM-007-account-billing` and `TERM-019-account-identity`: two handles, two domain links, the
domain repeated in the slug by convention, `distinct_from` on one and the sentence "It is not …"
in its body. Cross-domain mappings are the five fields; a loss can only be said in the entry's
own body (no mapping note). A non-English preferred term goes in `preferred`; aliases stay Latin.

**(6) Evolution.**

| Event | Files created / buried / frontmatter-edited | Minted | Trace | Dependents |
|---|---|---|---|---|
| reword | 1 / 1 / 1 | `note_id` + handle | `change: reword`, same `lineage` | body target and mirror field repointed in the same change set (B10) |
| meaning | 1 / 1 / 1 | 2 | `change: meaning` | each judged (S9) |
| rename of a term | 1 / 1 / 1 | 2 | `change: rename`, new slug, old word to `admitted` or `forbidden` | batch while the old word is admitted (B11) |
| split | 2 / 1 / 1 | 4 | both `split`; the one that keeps the subject keeps the `lineage` | judged: which successor |
| merge | 1 / 2 / 2 | 2 | `merge`, lineage of the survivor | judged |
| retire | 0 / 1 / 1 | 0 | `status: retired` | pin or successor |

**(7) S9.** *Found* by `kadmos_note.py dependents <buried note>` and by LN2, with the `change`
classes along the `superseded_by` chain. *Judge*: B9. *Holds* → body target and mirror field move
together and the successor is appended to the dependent's `confirmed_under`; the reason is one
sentence in the commit of that run (`Agent-Run … "step":"revalidate"` `[P D 2.5]`). *Does not hold*
→ successor with a new handle, same lineage, `change: context`. *Pinned* → the buried target is
listed in `pinned_to`. *Undecided* → nothing is edited: a live statement note with a link to a
buried note that is in neither list; Obsidian shows it by opening the link (the target is in
`graveyard/`, `status: superseded`); a session sees the banner `show` prints; at landing an open
question must `blocks` it. *Prose against frontmatter*: one authored thing (the prose link) and its
mirror; neither moves alone. *Lynkeus enforces*: LN1, LN2, mirror = body links, and "a target
reached across a non-reword change is in `confirmed_under`".

**(8) kadmos decisions.** *Extended:* D-062 point 3 (owner ruling). *Kept whole:* D-015 including
its identifier clause — the opening the owner gave is not used — D-042, D-043/D-056, D-054/D-064,
D-065, D-020/D-022, D-061, D-006/D-013, D-046/D-057, D-003. *New decisions:* the three kinds and
the reworked `term`; statement and record kinds; the prose-link standard (answers CAD-FR-21); the
note-side answer to CAD-FR-32 (Y10); CAD-FR-19 answered by the kinds table. D-007: `term` and
`domain` go ahead of read cases (O4 default); `requirement` and `invariant` expect the daidalos
notes named in CAD-FR-19 and CAD-FR-32 `[U3]`.

**(9) Asked of Lynkeus.** *Already seen in kadmos's own specs:* LT, the handle descriptor (prefix,
width), the dated layout. *Barely used:* LL1, LL2. *New:* LN1–LN5; **LN6 for every new kind, with a
provisional handle on the branch rewritten at landing — load-bearing, and with no stand-in across
branches** (two branches minting `REQ-00013` with different slugs merge silently); uniqueness of a
handle across live, archive and graveyard (only `note_id` uniqueness is declared `[P A3]`); at most
one live note per `lineage`; mirror fields equal body links. *Without Lynkeus:* form holds through
script and hook; the double mint is today's exposure, narrowed only by the script minting against
the default branch.

**(10) Agents, mechanics, curation.**

| Role (description) | Holder | Decides | Writes | Reads | Owner contact | Lean |
|---|---|---|---|---|---|---|
| product role — skill `product-judgement`; `technical_product_manager` becomes a thin wrapper over it (Y7) | subagent on full; main session on lean | problem, scope, wording of each demand, acceptance, the goal and its measure | `requirement`; product `decision`s; drafts open questions | owner's words quoted in the brief; vocabulary view | full: one relay per round, each question landed as an open-question note and each answer as its answer note; lean: direct | main session, same skill |
| `domain_modeller` | subagent | which word names which concept, definitions, boundaries, invariants | `term`, `invariant`, `domain` | notes in `Spec:`; vocabulary views | stop-list items through the main session | deployed |
| `domain_expert` | subagent | a verdict per assumption, nothing about content | an analysis working record | drafts named in the brief | through the main session | deployed |
| `consistency_checker`, vault scope (Y8) | subagent, no write tool | nothing; it finds | returns findings and draft open questions | a domain's live notes; `dependents`, `vocab` | through the main session | deployed |

Kind × author: requirement — product role (one role, two holders); term, invariant, domain —
modeller; open question — main session; decision — the role that chose. No empty or doubled cell.
Mechanics: skill `kadmos-notes`, `kadmos_note.py`, the two hooks (B13, B14). Curation: B16.

**(11) Migration.** The skeleton of 2.4; M5 is small — the TPM file sheds its templates to kadmos
and its judgement rules to the skill; `SK/config` already names `requirements/`, `REQ-NNNNN`,
`INV-NNNNN` `[P A3, BW]`, so its table is corrected, not replaced. Bridge: `vocab --legacy`;
`INV-3` becomes `INV-00003` with `former_ids: ["INV-3"]`.

**(12) Worked notes.**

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
aliases: ["REQ-00012"]
lineage: "REQ-00012"
bounded_context: "[[billing]]"
kind: functional
status: proposed
change: new
uses: ["[[TERM-008-refund-billing]]", "[[TERM-007-account-billing]]"]
rests_on: ["[[D-014-fewer-support-contacts-is-billings-goal]]", "[[D-012-refunds-return-to-the-paying-instrument]]"]
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
# REQ-00012: Refund within fourteen days

## Demand

When a customer asks for [[TERM-008-refund-billing|a refund]] within fourteen days of a charge on
a monthly plan, the system returns the full charge to [[TERM-007-account-billing|the account]]
that was charged, without a support agent taking part.

## Acceptance

Given a charge made on 1 March, when the customer asks for a refund on 15 March, then the full
charge is back on the charged account and its history shows a refund. ^a1

Given the same charge, when the customer asks on 16 March, then the request is refused and the
reason is shown. ^a2

## Why

Refunds are the most frequent reason to write to support, and
[[D-014-fewer-support-contacts-is-billings-goal|billing's goal is fewer such contacts]]. The money
goes back where it came from because
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
Whether annual plans get the same window
[[OQ-007-refund-window-for-annual-plans|is still open]], so this demand speaks of monthly plans
only and stays proposed.
```

`vocabulary/TERM-007-account-billing.md`

```markdown
---
note_id: "20261206094200"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
aliases: ["TERM-007", "account", "billing account"]
lineage: "TERM-007"
bounded_context: "[[billing]]"
preferred: "account"
admitted: ["billing account"]
forbidden: ["wallet", "customer"]
former: []
category: entity
distinct_from: ["[[TERM-019-account-identity]]"]
status: accepted
change: new
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/2"
---
# TERM-007: account (billing)

In [[billing]] an account is the running record of what one [[TERM-011-payer-billing|payer]] has
been charged, has paid and has been refunded. It has exactly one payer and one currency.

It is not [[TERM-019-account-identity|the account a person signs in with]]: one sign-in may pay
through several billing accounts, and a billing account outlives the sign-in that opened it. It
holds no money, which is why "wallet" is not a word for it.

A company with one sign-in and two cards has two accounts.
```

*Homonym.* `vocabulary/TERM-019-account-identity.md`, `bounded_context: "[[identity]]"`,
`preferred: "account"`. Told apart by handle, slug and domain link.

*Supersession with the S9 judgement.* The modeller lands `TERM-031-account-billing`
(`lineage: "TERM-007"`, `change: meaning`: an account is now the record kept under one contract,
which may have several payers) and `TERM-032-refund-billing` (`lineage: "TERM-008"`, `change: reword`);
`TERM-007` and `TERM-008` get `status: superseded`, `superseded_by`, `retention: buried`,
`retained_from` and move to `graveyard/2027/01/`. In the same change set the modeller repoints
`REQ-00012`'s refund link and `uses` entry to `TERM-032` (reword, B10). The account link is the
product role's to judge: the demand speaks of "the account that was charged", whichever contract
it is kept under → **holds**; body target becomes `[[TERM-031-account-billing|the account]]`,
`uses` follows, `confirmed_under: ["[[TERM-031-account-billing]]"]` is added. `INV-00003` ("An
account has exactly one payer") is the modeller's: **does not hold** → `INV-00009`
(`lineage: "INV-00003"`, `change: context`), `INV-00003` buried (a jointly signed contract has two payers). Had the product role not been
able to decide, `OQ-021` with `blocks: ["[[REQ-00012-…]]"]` would land instead and the stale link
would stay.

**(13) Scenarios.**
- **S1.** The product role lands REQ-00012 after one question round; the modeller has the two terms.
  Sessions: main + 2–3. Notes loaded for the G1(d) question: 1 + 4 (each a glob by basename).
- **S2.** Reword → `REQ-00031`; meaning → `REQ-00044`; all three share `lineage: "REQ-00012"`. A
  prose link, a mirror field and a code anchor each name one note; after a successor they name a
  buried one; `show` says "current is REQ-00044, last change `meaning`". The number people remember
  is not the number of the current note.
- **S3.** Two notes as above. Rename → `TERM-041-billing-account-billing`, `change: rename`,
  `admitted: [account]`; redefinition → `change: meaning`. They differ in `change` and in what
  dependents must do; both cost a handle.
- **S4.** `REQ-00051` (keeps the lineage) and `REQ-00052` supersede `REQ-00044`; the test's anchor
  is `stale`; `code_follows` on the buried note names the one the implementation moves to.
- **S5.** Both branches mint `REQ-00053` and `TERM-042`; slugs differ; Git merges silently. With
  LN6 the later branch is renumbered before landing; without it the duplicate waits for an audit.
- **S6.** The main session follows `product-judgement` and `kadmos-notes`; the modeller is deployed.
- **S7.** `REQ-00012` → `show`: one or two globs, then the lineage.
- **S8.** Glossary rows → term notes; `INV-n` → invariant notes with `former_ids`; the state
  machine stays a Mermaid block in the aggregate's term note `[P D1]`; `vocab --legacy` meanwhile.
- **S9.** As worked above.

**(14) Assessment material.**
*Advantages.* No accepted identifier rule changes; descendants that already keep `REQ-NNNNN` /
`INV-NNNNN` notes need no second scheme `[U3]`; the least reliance on untested Obsidian behaviour;
the fewest devbox-setup files; short ids, which models copy most reliably `[R, blog-level]`.
*Drawbacks that remain.* The owner's remark on term counters is answered only by tooling (the
writer never types the number; the number is still what a commit message holds, and it dies at the
next successor). An id needs a lookup. Dense counters let a guessed number resolve to a real,
wrong note (T10). Every change mints. Raw link text is the longest of the five. The relay to the
owner stays on full machines. No carrier says what a mapping loses. `serves` cannot be told from
`rests_on` by kind, so G10 is prose only.
*Fails if* Lynkeus does not mint at landing (the recorded double mint recurs for every new kind);
chains grow long enough that walking them is the normal way to read.
*Unverified.* LN6 with rewrite; handle uniqueness; that Lynkeus tolerates labels after the handle
in `aliases`; property links in Obsidian backlinks; the descendants' field sets.

---
### 6.2 NE — Named editions

*Every landed note is one numbered edition of a named item, and the identifier is the file name,
the link target and the path. Concepts are keyed by domain and word; requirements and invariants
by a number that survives rewording. The S9 verdicts of one change set are one record note.*
Lineage: A1 (item = shared name, edition suffix, Git conflict in place of a mint), BA (one string
as id, target and path; the kind readable in a raw link; `pinned_to`, `code_follows`), CA (D-005
subdirectories pinning the domain; mapping with Relation / Loss / Use), CB (the review note as S9
record), D1 (posture and skill; per-kind keys; flat homes; derived relations; script and hooks;
`Spec:` briefs), base, Y1–Y6, Y8–Y10, Y12, Y13. Four planners each reached a member of this family
independently `[F the four files]`.

**Holds together because** several holders write in parallel under one skill, so an identifier
must need no lookup and no central hand: basename = identifier gives the path by rule, makes a
double mint a Git conflict, lets the script classify a link by its target string (which is what
derived relations need), and lets a reader see "changed since referenced" in the reference itself
(`~1` while `~3` is live). The main session can hold product judgement because form sits in the
vault and procedure in a skill. Coherent swap: the *manager* arrangement (Y7) fits without touching
the vault side.

**(1) Referent, domain, U8.** A reference refers to one landed edition; everything before `~` is
the item. The current statement of `REQ-12` is the one live file matching `requirements/REQ-12~*.md`
— no chain to walk. Prose links, relation fields and code anchors all name an edition and are
repointed by judgement; nothing follows silently, which keeps D-065's reason for linking by path
(T7). *Domain, per kind* (N8): for a concept the domain is part of what it is — first segment of
the id and a subdirectory `vocabulary/<domain>/` (D-005, accepted), whose directory spec pins
`bounded_context` to that value `[P CA; U that a subdirectory spec may narrow a field]`. For a
requirement, invariant or goal it is a classification: `bounded_context` is a list of domain
stems, plain strings from the closed set of domain notes; a requirement may name two; changing it
is a new edition of the same item (`change: move`), not a new item. A domain itself is a note
`domains/billing~1.md`. U8 as B4.

**(2) Identifiers and paths.**

| Kind | Grammar (one regular rule) | Example → exact path | Counter | Who forms it |
|---|---|---|---|---|
| `requirement` | `^REQ-[1-9][0-9]*~[1-9][0-9]*$` | `REQ-12~2` → `requirements/REQ-12~2.md` | **yes** — cited by number in plans, commits, review findings and test names | item number: Lynkeus at landing `[O]` (stand-in: the script, against the default branch); edition: previous + 1, by the script |
| `invariant` | `^INV-[1-9][0-9]*~[1-9][0-9]*$` | `INV-3~1` → `invariants/INV-3~1.md` | **yes** — joined on by `se_output` and TLA+ properties; a legacy `INV-3` keeps its number | same |
| `term` | `^[a-z][a-z0-9-]*\.[a-z][a-z0-9-]*~[1-9][0-9]*$` | `billing.account~2` → `vocabulary/billing/billing.account~2.md` | no — its natural key is the word `[O]` | the modeller names it; the script checks it is free |
| `goal` | `^goal\.[a-z][a-z0-9-]*~[1-9][0-9]*$` | `goal.fewer-support-contacts~1` → `goals/goal.fewer-support-contacts~1.md` | no | product role |
| `domain` | `^[a-z][a-z0-9-]*~[1-9][0-9]*$` | `billing~1` → `domains/billing~1.md` | no | modeller |
| `term-mapping` | `^map\.<term stem>--<term stem>~[1-9][0-9]*$` | `map.billing.account--identity.account~1` → `mappings/…~1.md` | no | modeller |
| `revalidation` (record) | date + slug, the changelog's pattern | `2027-01-14-billing-account-per-contract` → `revalidations/2027/01/…md` | no | role that made the change |
| decision, open question, requests | unchanged | `D-012` → lookup by handle in the dated home | yes, unchanged | Lynkeus `[O]` |

The home is a function of the id's shape, so id → path is string work (S7). If the path is empty
the edition is buried: `graveyard/*/*/<id>.md` (burial keeps the file name). A domain may not be
named `goal` or `map`. No padding (width migration is a recorded pain `[R]`), no slug: the title
is the H1 and the second entry of `aliases`. *Rename*: the key of a term keeps its word while that
word stays admitted; when the old word becomes forbidden the successor takes a new stem
(`change: rename`) `[P CA]`. *Re-domain* of a term: a new item (`change: move`). *Burial*: name
unchanged.

**(3) Kinds.** New: `requirement`, `invariant`, `goal`, `domain`; `term` reworked (descriptor
`TERM` dropped — no note exists); `revalidation` (a record kind); `term-mapping` declared when the
first positive mapping is needed (D-007). Frontmatter as KN (3) with these differences: no
`lineage`; `aliases` = [identifier, title or Latin labels]; `bounded_context` as (1); requirement
adds `serves` (derived, → goal); goal has `status`, succession and a body `## Outcome` /
`## Measure` (one metric, owned by the product role); `term-mapping` has `from`, `to`, `relation`
and a body `## Relation` / `## Loss` / `## Use`; `revalidation` has `of` (the buried notes),
`covers` (the dependents judged), `run` and a body `## Change` / `## Verdicts`. Body shapes of
requirement, invariant and term as KN; the H1 is the title, never the identifier.

**(4) Relations and link writing.** B1; every link is `[[<id>|<words of the sentence>]]`. Relation
fields are derived from body links (Y3): requirement → term `uses`, → decision `rests_on`, → goal
`serves`, → invariant `bound_by`; invariant → term `uses`, → requirement `protects`. Stated and
also linked in the body: `refines`, `broader`, `part_of`, `distinct_from`. On a term note Obsidian's
alias completion writes `[[billing.account~2|account]]` when the writer types the word `[U]`.

**(5) Glossary and ontology.** A `term` note states one concept of one domain; its terms are the
B6 fields. Homonym: `billing.account~1` and `identity.account~1` — two directories, two first
segments; a session reading the raw link sees which meaning is meant without opening anything;
`distinct_from` and the "It is not …" sentence guard it (Y13). A positive correspondence across
domains is a `term-mapping` note that names the relation, **what is lost in each direction** and
what the mapping may be used for; who asserted it is `authorship` and `run`. Across vaults the
same note is the "linking note of its own" of D-065 item 7.

**(6) Evolution.**

| Event | Created / buried / frontmatter-edited | Minted | Trace | Dependents |
|---|---|---|---|---|
| reword | 1 / 1 / 1 | `note_id` | `~n+1`, `change: reword` | repointed in the change set; each diff is `~1` → `~2` |
| meaning | 1 (+1 revalidation note) / 1 / 1 | `note_id` | `change: meaning` | judged; stale is visible in raw text |
| rename of a term | 1 / 1 / 1 | `note_id` | `change: rename`; new stem only if the old word is forbidden | batch while the old word is admitted |
| split | 2 (+1) / 1 / 1 | 1 counter for a requirement, 0 for a term | the part that keeps the subject is the next edition, the other a new item; both `split` | judged: which |
| merge | 1 (+1) / 2 / 2 | 0 | next edition of the survivor, `supersedes` both | judged |
| retire | 0 / 1 / 1 | 0 | `status: retired` | pin or successor |

**(7) S9.** *Found*: a live statement-kind note that names an edition while a later edition of the
same stem is live — a pattern over file names, no chain walk `[P BA]`; `dependents` lists them
with the `change` classes. *Judge*: B9. *Record*: the role that made the change opens **one
`revalidation` note for the change set** on its branch; each judging role adds one sentence per
dependent, with the reason, before landing `[P CB]`. *Holds* → body targets and mirror fields are
repointed; the dependent itself carries no mark; its backlinks show the record. *Does not hold* →
next edition of the dependent (`change: context`), named in the verdict. *Pinned* → the buried
target in `pinned_to` and a verdict sentence saying why. *Undecided* → nothing edited; the note
names an edition that is no longer live; an open question `blocks` it (the landing gate of Y5); a
later judgement is a second record (a record is not edited). *Prose against frontmatter*: one
authored link and its mirror. *Lynkeus enforces*: LN1 (here "successor" is "a later edition of the
same stem, or a declared successor" — a string test `[P A1]`), LN2, and "every repoint across a
non-reword change is covered by a `revalidation` whose `of` names the old target and whose
`covers` names the note".

**(8) kadmos decisions.** *Extended:* D-015's identifier clause — for the kinds above the typed
identifier may be composite, unpadded, carries an edition suffix and is the file basename; it
stays the first entry of `aliases`, so the typed-id role and D-014 are unchanged; `note_id` stays
the primary key (D-042 untouched: every edition has its own path). D-062 point 3. D-005 is used.
*Kept:* D-043/D-056 (one home per kind), D-054/D-064, D-065, D-020/D-022, D-061, D-006/D-013,
D-046/D-057, D-003, D-007 (ahead of cases by O4 for `term`, `domain`, `goal`). The roadmap item
that plans dated composite directories per requirement is answered differently and must be closed
`[P D1, BP reading roadmaps/note-kinds/]`. Dated homes are not a general rule (standards are
undated).

**(9) Asked of Lynkeus.** *Seen in kadmos's own specs:* LT; a subdirectory inheriting and
narrowing its parent's spec `[P C; U]`. *Barely used:* LL1, LL2. *New:* LN1–LN5; a grammar with two
separators and an edition suffix (the descriptor declares prefix and width only); basename = first
alias and path = expansion; at most one live edition per stem, and edition *n*+1 supersedes *n*;
mirror fields equal body links; revalidation coverage. LN6 for two kinds — **not load-bearing**:
the same number is the same path, so a double mint is an add/add conflict, and `renumber` rewrites
only the later branch's unlanded notes. *Without Lynkeus:* names and editions need no minter; an
id expands by hand; an outdated reference shows in raw text.

**(10) Agents, mechanics, curation.**

| Role (description) | Holder | Decides | Writes | Reads | Owner contact | Lean |
|---|---|---|---|---|---|---|
| product role — skill `product-judgement`, command `/techne-spec` | **main session, both profiles** | problem, goal and measure, scope and no-gos, wording of each demand, acceptance, priority | `goal`, `requirement`; product `decision`s; every open question and answer note; lands the `revalidation` note | owner's words; vocabulary view; linked notes | direct, **0 relays**; each question and answer is kept as an open-question and answer note (Y6) | identical |
| `domain_modeller` | subagent | words, definitions, boundaries, invariants; in a domain sweep, duplicates and contradictions | `term`, `invariant`, `domain`, `term-mapping`; weaves term links into unlanded notes named in its brief | `Spec:` notes; vocabulary views | stop-list items through the main session | deployed |
| `domain_expert` — challenger | subagent | a verdict per assumption with its evidence | an analysis working record | the drafts and the goal | through the main session | deployed |
| `consistency_checker`, vault scope | subagent, read-only | nothing; it finds | findings, draft open questions | a domain's live notes; `dependents`, `vocab` | through the main session | deployed |
| research | read-only subagent started by `/techne-spec` | nothing | returns a record the main session writes | the web | — | available |
| `technical_product_manager` | — | — | — | — | — | **retired**: judgement rules → the skill, templates → kadmos, research → the research subagent |

`architect`, which has no write tool, returns a complete decision draft that the main session
writes `[P D1]`. *The challenge is a condition, not an option*: `/techne-spec` does not offer a
requirement for acceptance after `change: new`, `meaning`, `split` or `merge` until a challenge
run on it has returned (Y6) — a rule of the command, left to a named role, not checked by
Lynkeus. Kind × author is the same in both profiles; no empty or doubled cell. Mechanics, checks
and curation: B13–B16.

**(11) Migration.** Skeleton 2.4. M1 lands the identifier decision as well. M5: new
`SK/product-judgement`, `CMD/techne-spec.md`; `AG/domain_expert.md` narrowed;
`AG/technical_product_manager.md`, its Codex TOML and its entry in the lean exclude list removed;
`related:` lists and `tests/deploy/test_lean_ai_mode.py` adjusted — about 45 files in all
`[P D1 4.5]`. Bridge: `vocab --legacy`; `INV-3` becomes `INV-3~1`, so every old join maps by rule
(Y9).

**(12) Worked notes.**

`requirements/REQ-12~1.md`

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
aliases: ["REQ-12~1", "Refund within fourteen days"]
bounded_context: ["billing"]
kind: functional
status: proposed
change: new
uses: ["[[billing.refund~1]]", "[[billing.account~1]]"]
rests_on: ["[[D-012-refunds-return-to-the-paying-instrument]]"]
serves: ["[[goal.fewer-support-contacts~1]]"]
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
# Refund within fourteen days

## Demand

When a customer asks for [[billing.refund~1|a refund]] within fourteen days of a charge on a
monthly plan, the system returns the full charge to [[billing.account~1|the account]] that was
charged, without a support agent taking part.

## Acceptance

Given a charge made on 1 March, when the customer asks for a refund on 15 March, then the full
charge is back on the charged account and its history shows a refund. ^a1

Given the same charge, when the customer asks on 16 March, then the request is refused and the
reason is shown. ^a2

## Why

Refunds are the most frequent reason to write to support, and
[[goal.fewer-support-contacts~1|we want fewer such contacts]]. The money goes back where it came
from because
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
Whether annual plans get the same window
[[OQ-007-refund-window-for-annual-plans|is still open]], so this demand speaks of monthly plans
only and stays proposed.
```

`vocabulary/billing/billing.account~1.md`

```markdown
---
note_id: "20261206094200"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
aliases: ["billing.account~1", "account", "billing account"]
bounded_context: billing
preferred: "account"
admitted: ["billing account"]
forbidden: ["wallet", "customer"]
former: []
category: entity
distinct_from: ["[[identity.account~1]]"]
status: accepted
change: new
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/2"
---
# Account (billing)

An account is the running record of what one [[billing.payer~1|payer]] has been charged, has paid
and has been refunded. It has exactly one payer and one currency.

It is not [[identity.account~1|the account a person signs in with]]: one sign-in may pay through
several billing accounts, and a billing account outlives the sign-in that opened it. It holds no
money, which is why "wallet" is not a word for it.

A company with one sign-in and two cards has two accounts.
```

*Homonym.* `vocabulary/identity/identity.account~1.md`, title "Account (identity)",
`preferred: "account"`, `distinct_from: ["[[billing.account~1]]"]`.

*Supersession with the S9 judgement.* The modeller lands `billing.account~2` (`change: meaning`,
`supersedes: ["[[billing.account~1]]"]`) and `billing.refund~2` (`change: reword`); the two `~1`
files go to `graveyard/2027/01/` under their own names. `REQ-12~1`'s refund link is repointed in
the same change set (reword). For the account link the main session judges and the record says so:

`revalidations/2027/01/2027-01-14-billing-account-per-contract.md` (frontmatter:
`subtype: revalidation`, `of: ["[[billing.account~1]]"]`,
`covers: ["[[REQ-12~1]]", "[[INV-3~1]]"]`, `run: "contracts/4"`)

```markdown
# Account becomes the record of one contract

## Change

[[billing.account~1|The entry for account]] gave it exactly one payer;
[[billing.account~2|its successor]] makes it the record kept under one contract, which may have
several payers.

## Verdicts

[[REQ-12~1|The fourteen-day refund]] holds: it speaks of the account that was charged, however
many payers stand behind it, and is repointed. [[INV-3~1|"An account has exactly one payer"]] does
not hold for a jointly signed contract and is replaced by
[[INV-3~2|"every charge on an account names exactly one payer"]].
```

After it, `REQ-12~1` differs from its landed bytes in two link targets (`~1` → `~2`) and two
entries of `uses`; `INV-3~1` is buried with `superseded_by: ["[[INV-3~2]]"]`.

**(13) Scenarios.**
- **S1.** Main session with the owner writes `goal…~1` if missing, `REQ-12~1`, `OQ-007`; the
  modeller's vocabulary pass adds the two terms and weaves their links; the expert's challenge run
  returns before acceptance. Sessions: main + 2 subagents. G1(d): 1 note + 4 one-hop loads, each
  path computed from the link text.
- **S2.** Reword → `REQ-12~2`; meaning → `REQ-12~3`. A prose link, a mirror field and the anchor
  `ariadne-kadmou[kadmos://oikos/requirements/REQ-12~1.md#^a2]` all still say `~1`: *changed since
  referenced*, with the sort read from `change` on `~2` and `~3`; *current* once repointed;
  *deliberately pinned* when in `pinned_to` (notes) or under `anchors_kept` (code). The item is
  still called `REQ-12` by everyone.
- **S3.** Two entries as above. Rename: `billing.account~2`, `change: rename`,
  `preferred: "billing account"`, `admitted: ["account"]` — same stem. If "account" is later
  forbidden: `billing.billing-account~1` supersedes it and the script lists every sentence that
  still shows the forbidden word (B11). Redefinition: next edition, `change: meaning`, a record.
- **S4.** `REQ-12~4` keeps the eligibility part, `REQ-31~1` takes the destination part, both
  `change: split`. The test's anchor on `~3` is stale; `code_follows: "[[REQ-31~1]]"` on the buried
  `~3` marks it as work to do; the test writer moves it.
- **S5.** Different term names merge cleanly; the same name, or `REQ-13~1` minted on both
  branches, is an add/add conflict on one path; the later branch runs `renumber`. Nothing landed is
  rewritten.
- **S6.** Identical to S1: every author role has the same holder in both profiles. On a work
  machine the vault is another repository and its commit is its owner's `[P D 2.5]`.
- **S7.** `REQ-12~2` → `requirements/REQ-12~2.md`; absent → `graveyard/*/*/REQ-12~2.md`; current →
  `requirements/REQ-12~*.md`.
- **S8.** Each glossary row → `vocabulary/<domain>/<domain>.<word>~1.md`; each `INV-n` → `INV-n~1`;
  the state machine → a Mermaid block in the aggregate's entry; `vocab --legacy` until M7.
- **S9.** As worked above.

**(14) Assessment material.**
*Advantages.* One string is identifier, link target and path; item and edition are both visible in
every reference; counters only where a number is how people cite; nothing to mint for concepts and
a loud Git conflict in place of a silent double mint; each relation written once and still a
checkable edge; the verdict on the third note has a sentence and a reason of its own; no relay to
the owner and one arrangement for both profiles; the mapping can say what it loses.
*Drawbacks that remain.* Every reword is a new file, a burial and a repoint in every dependent —
mechanical, but for a term used by forty notes it is forty one-token diffs in one commit. File
names are mute for requirements in Obsidian's explorer (the title is an alias and the H1). One
note more per meaning change. The main session judges its own framing; independence rests on a
command rule. The most kinds of the five after IS. A requirement has no domain folder to browse.
*Fails if* Obsidian mishandles `~` in a basename or does not complete from aliases `[U]`; a skill
held by the main session yields weaker requirements than the agent did `[U, unmeasured]`; writers
label meaning changes as rewords.
*Unverified.* Every N row; that a subdirectory spec may pin a field; alias completion; hooks on an
external vault; the descendants' cases.

---
### 6.3 IS — Items and statements

*The item has a note of its own that outlives its statements. Prose and code point at the item;
what an item says today is a second note; frontmatter records which statements a note was written
against, and repointing that record is the S9 judgement.*
Lineage: A2 (roots, statements, `as_of`, questions as open-question notes, `product_manager` as a
thin wrapper), with NE's identifier strings and per-kind keys (Y1), D's script, hooks, vocabulary
view and gate, B's writing rules and statement/record split, base, Y3, Y4, Y7–Y9, Y12–Y14. It
exists as a separate candidate because of finding N1.

**Holds together because** a link that follows the item needs a carrier for the item; once that
carrier exists, naming (body link → root) and reliance (`as_of` → statement) separate, so a small
change touches no dependent's body and no whole-requirement code anchor, and the owner's "is the
third note still valid" is one repointed frontmatter link (Y14). The vault split mirrors the role:
the root states the *need* (product framing), the statement the *demand and its acceptance*, and
one role holds both, so there is no writer without authority over content `[P A2]`. Coherent swap:
the *posture* arrangement; NE's `revalidation` note can be added unchanged if reasons must be kept
outside Git.

**(1) Referent, domain, U8.** A reference refers to the item, through its **root note**, whose
path is permanent for the item's life. A **statement note** is one edition of what the item says.
Linking the root means "follow the item"; linking a statement means "this exact wording" — O2 is
answered with both available, from notes and from code, with nothing added to the anchor grammar.
*Same item means same need* (requirement), *same thing pointed at* (concept): a written identity
criterion; if that changes it is a new item. Domain as NE (1). U8 as B4.

**(2) Identifiers and paths.** The same strings as NE, with the bare stem now a file.

| Kind | Root: id → path | Statement: id → path | Counter |
|---|---|---|---|
| `requirement` / `requirement-statement` | `REQ-12` → `requirements/REQ-12.md` | `REQ-12~2` → `requirements/REQ-12~2.md` | yes (item number); Lynkeus `[O]`, conflict-safe as NE |
| `invariant` / `invariant-statement` | `INV-3` → `invariants/INV-3.md` | `INV-3~1` → `invariants/INV-3~1.md` | yes |
| `term` (concept root) / `concept-definition` | `billing.account` → `vocabulary/billing/billing.account.md` | `billing.account~1` → `vocabulary/billing/billing.account~1.md` | no |
| `goal`, `domain`, `term-mapping` | none — single notes with `~n`, as NE | | no |

A2 spelled these `REQ.12`, `CON.billing.account` and moved the handle to a new `handle` field with
titles in `aliases`; since D-006 admits a title after the identifier (section 1), the identifier
stays the first alias and no new field is needed — a smaller revision than A2's `[I]`. A root's
identifier never changes; a retired root is buried under its own name.

**(3) Kinds.** Eight new and `term` reworked: three root/statement pairs, `goal`, `domain`,
`term-mapping`. Two kinds share a home (D-043 is one home per kind; `deliberations/` already holds
three `[P A2]`).

| Kind | Frontmatter beyond the baseline | Body |
|---|---|---|
| `requirement` (root) | `aliases` [id, title] · `status` live/retired · `bounded_context` · `serves` (derived) · `stated_by` → live statement (inverse `states`) | the need in a few sentences: who lacks what, why it matters |
| `requirement-statement` | `states` → root · `status` proposed/accepted/superseded · `kind` · `change` · succession · `uses`, `rests_on`, `bound_by` (derived; targets are roots and decisions) · `as_of` → the statements of other items it was written against (filled by the script at writing) · `pinned_to` | `## Demand` · `## Acceptance` |
| `term` (root) | `aliases` [id, Latin labels mirrored from the live definition] · `category` · `status` · `broader`, `part_of`, `distinct_from` · `defined_by` (inverse `defines`) | what is being pointed at, by one example and one counter-example |
| `concept-definition` | `defines` · B6 designation fields · `change` · succession · `as_of` · `pinned_to` | definition sentence · what it is not |
| `invariant` root / statement | as requirement, without `serves`, `kind` | root: what must never break and for whom; statement: the sentence and its `## Why` |

Designations sit on the definition, so a rename is a new definition (`change: rename`); under
question Q3 they would move to the root and a rename would cost one frontmatter edit.

**(4) Relations and link writing.** B1. In a statement-kind body every link to an item names its
**root**: `[[billing.account|the account]]`, `[[REQ-12|the need for a refund without support]]`.
A body link to a statement is allowed only as a deliberate pin. Mirror fields are derived (Y3);
`as_of` is filled by the script with the live statement of every root the body links.

**(5) Glossary and ontology.** The concept root carries what identifies the concept (example,
counter-example, category, position among other concepts); its definition carries the meaning and
the words. Homonym: roots `billing.account` and `identity.account`, each naming the other in
`distinct_from`. A positive correspondence is a `term-mapping` note between two roots with its
loss stated (Y13). The vocabulary view prints, per root, the live definition's first sentence and
labels, which removes the second hop for a session.

**(6) Evolution.**

| Event | Created / buried / frontmatter-edited | Minted | Trace | Dependents |
|---|---|---|---|---|
| reword | 1 / 1 / 2 (old statement, root pointer) | `note_id` | `change: reword` | **no body touched**; `as_of` entries repointed in the change set |
| meaning | 1 / 1 / 2 | `note_id` | `change: meaning`; a changed *need* is a new item | one judgement per dependent, on `as_of` |
| rename of a term | 1 / 1 / 2 | `note_id` | `change: rename` on the definition; root unchanged | none in bodies (they name the root); display-text gap as B11 |
| split | 3 / 1 / 2 | 1 counter | the root keeps the part whose need stays (new statement, `split`); a new root and statement take the other | judged on `as_of`; body links to the old root stay right for the kept part |
| merge | 1 / 3 / 3 | 0 | one root survives with a new statement; the other root is retired and buried | body links to the buried root are repointed by judgement (the one place B8 is used in bodies) |
| retire | 0 / 2 / 2 | 0 | root `status: retired`; root and live statement buried | pin or successor |

**(7) S9.** *Found*: a live statement-kind note whose `as_of` names a buried statement; listed with
the `change` class. Its body links are untouched and still correct, because they name items.
*Judge*: B9. *Holds* → the `as_of` entry is repointed to the live statement; **that edit is the
record** ("read against these statements and stands"); the reason is the commit's. *Does not hold*
→ a new statement of the dependent's own item, with fresh `as_of`; the dependents of *that* item
keep their body links and get a stale `as_of` in turn. *Pinned* → the entry moves to `pinned_to`.
*Undecided* → `as_of` stays stale. No status is stored; a reader in Obsidian who follows a body
link lands on the item and its current statement and learns of the doubt only from the
dependent's properties, where the named statement lies in `graveyard/`; a session sees the banner
`show` prints; the landing gate asks for an open question that `blocks` the note. *Prose against
frontmatter*: cleanly divided — prose names the item and is not repointed; `as_of` pins what was
relied on and is the only thing repointed. *Lynkeus enforces*: `as_of` staleness with classes
(load-bearing); `as_of` covers every root the body links; body links of statement kinds target
roots or are declared pins; LN1 for the rare body repoint.
*Code.* An anchor on `…/REQ-12.md` follows the item and never goes stale; whether the statement
changed after the anchor's line was last touched is a Git comparison `[P A2, new]`. An anchor on
`…/REQ-12~2.md#^a2` pins a statement and is `stale` after the next edition — which is the normal
case for a test of one acceptance block (N3).

**(8) kadmos decisions.** *Extended:* D-015's identifier clause as NE, and further — an item may
have a root note whose identifier is the bare stem; D-062 point 3 (used rarely). *Kept:* the rest
as NE. *To be argued, not silent:* `stated_by` and `defined_by` are stored pointers to "the
current one"; planner C set a head note aside as "a hand-kept pointer (against D-020)"
`[P C §8]`; A2's answer is that the pointer is the inverse of `states`, written by the script and
checked ("exactly one live statement per live root, and the root names it"). The owner or kadmos
must accept that reading of D-020. D-007: nine kinds, three of them pairs, ahead of cases.

**(9) Asked of Lynkeus.** *Seen in kadmos's own specs:* LT, including `inverse` edge pairs.
*Barely used:* LL1, LL2. *New:* LN1–LN5; the grammar and basename rule of NE; exactly one live
statement per live root, named by the root; the three `as_of` rules of (7); the Git comparison for
item-level anchors; LN6 for two kinds (conflict-safe). *Without Lynkeus:* the script keeps the
pointer and `as_of`; staleness shows as an `as_of` target lying in `graveyard/`.

**(10) Agents, mechanics, curation.**

| Role (description) | Holder | Decides | Writes | Owner contact | Lean |
|---|---|---|---|---|---|
| product role — skill `product-judgement`; agent `product_manager` (the TPM renamed and broadened to needs, goals and measures; a thin wrapper, Y7) | subagent on full; main session on lean | the need, the goal and its measure, scope, the wording of each demand and its acceptance | requirement roots and statements, `goal`, product `decision`s; **each question to the owner as an open-question note that `blocks` the statement, then it stops** `[P A2]` | full: one relay, but durable — the main session shows the questions, the answer is written verbatim as an answer note and is never asked again; lean: direct | main session, same skill |
| `domain_modeller` | subagent | words, what each points at, definitions, invariants, mappings | concept roots and definitions, invariant roots and statements, `domain`, `term-mapping` | stop-list through the main session | deployed |
| `domain_expert` — challenger | subagent | a verdict per assumption | an analysis working record | through the main session | deployed |
| `consistency_checker`, vault scope | subagent, read-only | nothing | findings | through the main session | deployed |

Each author role works the stale-`as_of` list of its own kinds; cross-kind contradictions go to
the product role `[P A2]`. Mechanics and checks: B13, B14.

**(11) Migration.** Skeleton 2.4. M5: `AG/technical_product_manager.md` → `product_manager.md`
with its Codex adapter, lean list entry, commands and `related:` lists; new `SK/product-judgement`.
S8: each glossary row → a root and a definition; `INV-3` → root `INV-3` and statement `INV-3~1`.

**(12) Worked notes.**

`requirements/REQ-12.md` (root)

```markdown
---
note_id: "20261206101400"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
aliases: ["REQ-12", "Refund without support"]
status: live
bounded_context: ["billing"]
serves: ["[[goal.fewer-support-contacts~1]]"]
stated_by: "[[REQ-12~1]]"
authorship: agent
run: "refunds/1"
---
A customer who was charged by mistake, or changed their mind soon after paying, wants the money
back without writing to anyone. Today every such case is a support contact, and
[[goal.fewer-support-contacts~1|we want fewer of those]].
```

`requirements/REQ-12~1.md` (statement)

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: requirement-statement
gov_self_evolvement: false
retention: active
language: en
aliases: ["REQ-12~1", "Refund without support, statement 1"]
states: "[[REQ-12]]"
kind: functional
status: proposed
change: new
uses: ["[[billing.refund]]", "[[billing.account]]"]
rests_on: ["[[D-012-refunds-return-to-the-paying-instrument]]"]
as_of: ["[[billing.refund~1]]", "[[billing.account~1]]"]
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
## Demand

To meet [[REQ-12|the need for a refund without support]], when a customer asks for
[[billing.refund|a refund]] within fourteen days of a charge on a monthly plan, the system returns
the full charge to [[billing.account|the account]] that was charged, since
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
Whether annual plans get the same window
[[OQ-007-refund-window-for-annual-plans|is still open]], so the statement stays proposed.

## Acceptance

Given a charge made on 1 March, when the customer asks for a refund on 15 March, then the full
charge is back on the charged account and its history shows a refund. ^a1

Given the same charge, when the customer asks on 16 March, then the request is refused and the
reason is shown. ^a2
```

`vocabulary/billing/billing.account.md` (concept root)

```markdown
---
note_id: "20261206094100"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
aliases: ["billing.account", "account", "billing account"]
bounded_context: billing
category: entity
status: live
distinct_from: ["[[identity.account]]"]
defined_by: "[[billing.account~1]]"
authorship: agent
run: "refunds/2"
---
What billing means when it says a payer "has an account": the thing a charge is put on and a
refund comes back to. A company with one sign-in and two cards has two of them. It is not
[[identity.account|the account a person signs in with]].
```

`vocabulary/billing/billing.account~1.md` (definition; frontmatter: `subtype: concept-definition`,
`defines: "[[billing.account]]"`, `preferred: "account"`, `admitted: ["billing account"]`,
`forbidden: ["wallet", "customer"]`, `change: new`, `as_of: ["[[billing.payer~1]]"]`)

```markdown
An account is the running record of what one [[billing.payer|payer]] has been charged, has paid
and has been refunded. It has exactly one payer and one currency. It holds no money, which is why
"wallet" is not a word for it.
```

*Homonym.* Root `vocabulary/identity/identity.account.md` with its own definition; the two roots
name each other in `distinct_from`.

*Supersession with the S9 judgement.* `billing.account~2` (`change: meaning`) and
`billing.refund~2` (`change: reword`) land; the two `~1` definitions are buried; each root's
`defined_by` moves. **No byte of `REQ-12~1`'s body changes.** Its `as_of` now names two buried
definitions. The refund entry is repointed with the reword (B10). For the account entry the
product role judges that the demand stands and repoints it: `as_of: ["[[billing.refund~2]]",
"[[billing.account~2]]"]`. `INV-3~1` ("An account has exactly one payer") does not hold: the
modeller lands `INV-3~2` under the same root `INV-3`; nothing that links `INV-3` is touched, and
any statement with `INV-3~1` in its `as_of` is now the next to be judged.

**(13) Scenarios.**
- **S1.** The product role writes root `REQ-12`, statement `REQ-12~1` and `OQ-007`; the modeller
  has the two concept roots and definitions. Sessions: main + 2–3 on full, main + 1–2 on lean.
  G1(d): statement, its root, two concept roots, two definitions, the decision, the question —
  up to 8 files and two hops to a definition for a human; one `show` call for a session.
- **S2.** Reword → `REQ-12~2`; meaning → `REQ-12~3`. A prose link `[[REQ-12|…]]` in another note
  and an anchor on `requirements/REQ-12.md` keep resolving to the item: *current*, always. Another
  statement's `as_of: ["[[REQ-12~1]]"]` is *changed since referenced*, class reword, then meaning.
  A link or anchor on `REQ-12~1` is *deliberately pinned*.
- **S3.** Two roots. Rename: `billing.account~2`, `change: rename`,
  `preferred: "billing account"`; no dependent body changes. Redefinition: `~3`, `change: meaning`,
  judgements on `as_of`. The two differ in `change` and in whether anybody must judge.
- **S4.** `REQ-12` keeps the eligibility part (`REQ-12~4`, `split`); `REQ-31` with `REQ-31~1`
  takes the destination part. A test anchored on the root still resolves and is reported "statement
  changed (split) after this line"; a test anchored on `REQ-12~3#^a2` is `stale` (N3).
- **S5.** As NE: names merge or conflict on the path; a number minted twice conflicts on the path.
- **S6.** The main session follows the same skill and writes root and statement; nothing else
  differs.
- **S7.** `REQ-12` → `requirements/REQ-12.md` → `stated_by`. `REQ-12~2` → its path, else
  `graveyard/*/*/REQ-12~2.md`.
- **S8.** As (11).
- **S9.** As worked above.

**(14) Assessment material.**
*Advantages.* A small change touches no dependent body and no item-level code anchor; "follow" and
"pin" are both expressible, from notes and from code; the S9 judgement has a natural record and
needs neither a status nor a body edit; the edits that do happen are exactly the owner's admitted
ones; a requirement can change domain without changing identity; the need — what the requirement
serves — has a home (G10).
*Drawbacks that remain.* Two notes and two kinds per item: the most files and kinds of the five,
and two hops to a definition for a human. For a concept the root says little beyond its
definition. The doubt on a dependent is quiet: nothing in the prose a reader follows shows it
(T7 moved to `as_of`). Tests of one acceptance block still pin a statement (N3). `as_of` is one
more list to keep, and the reason for a "holds" is in Git only unless the record note is added.
*Fails if* writers link statements where they meant items; roots are written as empty stubs; the
owner reads the stored pointer as a breach of D-020; an "intent" proves too unstable to carry
identity — no real requirement history was examined (U7).
*Unverified.* All N rows; the Git comparison for anchors; that a need stays stable; alias
completion onto roots.

---
### 6.4 DF — Domain folders

*A domain is one folder that holds everything said about it. Definitions, invariants, demands and
mappings are one kind with one lifecycle, keyed by names only; the question "does this still
hold?" is an ordinary open question; two agents, each the author of some statements and the
challenger of the other's.*
Lineage: CC (one `statement` kind, `spec/<domain>/`, S9 on open questions, the fewest new things),
D3 (domain first; analyst and ontologist; identifiers that show the current word; domain sweep),
CA (the kind word as middle segment, Y15), BP (the modeller as challenger, Y11), base, Y2–Y4,
Y8–Y12.

**Holds together because** one kind means one home, which is the only way a domain can be a
folder of *everything* without breaking D-043 (T8); one lifecycle lets S9 reuse a kind, a template
and a state machine that already exist; the folder is the unit the ontologist sweeps and the
analyst reads before writing; names in the folder listing must be current words, so a rename takes
a new stem. With no curator between, the landing gate carries continuity. Coherent swap: the
*posture* arrangement with a merged steward, as CC had it.

**(1) Referent, domain, U8.** One landed edition; the stem is the item (as NE). A domain is the
directory `spec/<domain>/` and the first segment of every identifier in it; the directory's spec
pins `bounded_context` `[P CC; U]`. Moving a statement to another domain is restating it under
another vocabulary: a new item (`change: move`) — the opposite choice from NE and IS, and from the
practice the research cites for classification inside ids `[R]`. There is no domain note: opening
a domain is a decision note and a directory `[P CA]`. U8 as B4; a definition, an invariant and a
demand differ by `job`, not by kind.

**(2) Identifiers and paths.** One rule: `<id>` → `spec/<first segment>/<id>.md`.

| `job` | Grammar | Example → exact path |
|---|---|---|
| `definition` | `<domain>.<word>~n` | `billing.account~1` → `spec/billing/billing.account~1.md` |
| `demand` | `<domain>.req.<name>~n` | `billing.req.refund-window~1` → `spec/billing/billing.req.refund-window~1.md` |
| `invariant` | `<domain>.inv.<name>~n` | `billing.inv.account-has-one-payer~1` → `spec/billing/billing.inv.account-has-one-payer~1.md` |
| `mapping` | `<domain>.map.<word>--<other stem>~n`, kept in the folder of the domain that does the translating | `billing.map.account--identity.account~1` → `spec/billing/…~1.md` |

No counter on any new note; nothing is minted but `note_id`. `job` must equal the middle segment
(none = definition), so a raw link says what it points at (Y15). A legacy `INV-3` lives in
`former_ids`. *Rename of a term*: a new stem (`billing.ledger-account~1` supersedes
`billing.account~2`, `change: rename`), so identifier and folder listing always show the current
word `[P D3]`; a new meaning under the same word is the next edition. A demand's name is a topic
mnemonic, not a claim: it may lag behind the title without lying `[P A on FPF's own ids]`.

**(3) Kinds.** One new kind, `statement`. The declared `term` kind stays as it is, unused. A goal
is a `decision` (as KN). Fields: `aliases` [id, title or labels] · `bounded_context` · `job` ·
`status` · `change` · succession · derived `uses` (→ statements), `rests_on` (→ decisions) · stated
`refines`, `broader`, `part_of`, `distinct_from`; `from`, `to`, `relation` for a mapping; B6
designation fields for a definition · `keeps` (pins) · `former_ids`. Which fields are required
follows from `job` by implication. Body by `job`: definition — `## Statement`, `## Limits`;
invariant — `## Statement`, `## Why`; demand — `## Statement`, `## Acceptance`, `## Why`;
mapping — `## Statement`, `## Loss`, `## Use`.

**(4) Relations and link writing.** B1 and Y3; because every target is a `statement`, the script
tells `uses` from `refines` and checks "a demand's `uses` point at definitions" by the target's
middle segment.

**(5) Glossary and ontology.** The glossary of a domain is its statements with `job: definition` —
a filter over one folder, derived, never written. Homonym: `spec/billing/billing.account~1.md`
and `spec/identity/identity.account~1.md`. A mapping is a statement with relation, loss and use,
in the translating domain's folder, with a `to` edge into the other folder.

**(6) Evolution.** Counts as NE (6) with no counter anywhere; a rename of a term changes the stem
and is batch-repointed while the old word is admitted; every `meaning`, `split` or `merge` that
has dependents adds one open question and its answer (2 notes, 1 `OQ` number).

**(7) S9.** *Found* as NE (an edition named while a later one, or a declared successor, is live).
*Record*: the role that makes the change files **one open question** — "do the statements on
`billing.account` still hold?" — whose existing `blocks` field names every dependent; each judging
role's verdict and reason is a sentence of the **answer note** (the existing template); if all are
judged in the change set, question and answer land together, resolved. *Holds* → repoint. *Does
not hold* → next edition of the dependent, named in the answer. *Pinned* → `keeps`. *Undecided* →
the dependent stays in the `blocks` of the still-open question and keeps its stale link: visible
in Obsidian from the dependent's backlinks, in a session from the `show` banner. Nothing is stored
on the dependent, so an accepted statement in doubt still reads `accepted` (N7 repaired). *Prose
against frontmatter*: one authored link and its mirror. *Lynkeus enforces*: LN1, LN2, and "a stale
dependent is in `keeps` or in the `blocks` of an open question; a repoint across a non-reword
change is named in the `blocks` of a resolved one". *Code*: Y10.

**(8) kadmos decisions.** *Extended:* D-015's identifier clause (names with an edition suffix as
typed identifiers; basename = identifier); D-062 point 3. *Kept:* D-043/D-056 by having one kind;
D-005 neither changed nor used; the rest as NE. *Strained:* **D-007** — one general kind over four
sorts of statement is itself the abstraction D-007 warns about `[P CC]`; it goes ahead by O4 and
is the first thing to re-check against the descendants. The roadmap item that plans "a directory
that is the specification" `[P BP reading roadmaps/note-kinds/specification-subtype.md]` may be
fulfilled by `spec/<domain>/`; CC did not read it and neither did I.

**(9) Asked of Lynkeus.** *Seen in kadmos's own specs:* LT; fields required by an implication keyed
on a property value (`job`); a subdirectory pinning a field `[U]`. *Barely used:* LL1 is of no use
here (every target is one kind). *New:* LN1–LN5; the grammar; `job` = middle segment; **an edge
constrained by a property of its target** (N11; stand-in by name in the script); sections that
depend on `job`; one definition per word per folder; open-question coverage; LN6 only for the `OQ`
counter, which S9 now uses more (today's hand-minted, dense series — K7's exposure until Lynkeus
mints). *Without Lynkeus:* one folder per domain, Git conflicts on equal names, the script.

**(10) Agents, mechanics, curation.**

| Role (description) | Holder | Decides | Writes | Owner contact | Lean |
|---|---|---|---|---|---|
| **`product_analyst`** — `technical_product_manager` and `domain_expert` merged `[P D3]` | subagent, both profiles | problem, goal and measure, scope, wording of demands and acceptance; a verdict with evidence on each of its own assumptions; **challenges every definition against the domain** (Y11) | `demand` statements; product `decision`s; one analysis record per run | one consolidated report — each question with context, consequence and a recommended answer; the main session resolves what it can and relays the rest: one relay per round, normally one round | deployed (it takes the expert's slot) |
| `domain_modeller` — ontologist | subagent | words, definitions, invariants, mappings; in a sweep of the folder, duplicates and contradictions; **returns every sentence of a demand it cannot formalise as an objection** (Y11) | `definition`, `invariant`, `mapping` statements | stop-list through the main session | deployed |
| `statement_checker` | started by `/techne-spec` when the analysis record lists unvalidated assumptions `[P D3]` | nothing | findings | — | deployed |
| `consistency_checker`, vault scope | read-only | nothing | findings across folders (the gap D3 left open) | through the main session | deployed |

Open questions are landed by the main session. One kind has two author roles, divided by `job`:
G7's "one author role per kind" is met per `job` only, and Lynkeus cannot tell a job's author
`[P CC]`. Mechanics and checks: B13, B14 — with one kind the skill is the shortest of the five.

**(11) Migration.** Skeleton 2.4. M1 is the smallest (one kind, one directory spec, one template
with four bodies). M5 is the widest: new `AG/product_analyst.md`; `AG/technical_product_manager.md`
and `AG/domain_expert.md` removed with their Codex adapters; routes in `/techne-think`,
`/techne-options`, `/techne-domain-analysis`; `related:` lists — about 50 files `[P D3 6.5]`, and
it comes after the consumers have switched. Consumers that read "invariants" filter the folder by
the name pattern `*.inv.*`.

**(12) Worked notes.**

`spec/billing/billing.req.refund-window~1.md`

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: statement
gov_self_evolvement: false
retention: active
language: en
aliases: ["billing.req.refund-window~1", "Refund within fourteen days"]
bounded_context: billing
job: demand
status: proposed
change: new
uses: ["[[billing.refund~1]]", "[[billing.account~1]]"]
rests_on: ["[[D-014-fewer-support-contacts-is-billings-goal]]", "[[D-012-refunds-return-to-the-paying-instrument]]"]
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
# Refund within fourteen days

## Statement

When a customer asks for [[billing.refund~1|a refund]] within fourteen days of a charge on a
monthly plan, the system returns the full charge to [[billing.account~1|the account]] that was
charged, without a support agent taking part.

## Acceptance

Given a charge made on 1 March, when the customer asks for a refund on 15 March, then the full
charge is back on the charged account and its history shows a refund. ^a1

Given the same charge, when the customer asks on 16 March, then the request is refused and the
reason is shown. ^a2

## Why

Refunds are the most frequent reason to write to support, and
[[D-014-fewer-support-contacts-is-billings-goal|billing's goal is fewer such contacts]]. The money
goes back where it came from because
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
Whether annual plans get the same window
[[OQ-007-refund-window-for-annual-plans|is still open]], so this demand speaks of monthly plans
only and stays proposed.
```

`spec/billing/billing.account~1.md`

```markdown
---
note_id: "20261206094200"
created: 2026-12-06
type: note
subtype: statement
gov_self_evolvement: false
retention: active
language: en
aliases: ["billing.account~1", "account", "billing account"]
bounded_context: billing
job: definition
preferred: "account"
admitted: ["billing account"]
forbidden: ["wallet", "customer"]
former: []
category: entity
uses: ["[[billing.payer~1]]"]
distinct_from: ["[[identity.account~1]]"]
status: accepted
change: new
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/2"
---
# Account (billing)

## Statement

The running record of what one [[billing.payer~1|payer]] has been charged, has paid and has been
refunded. It has exactly one payer and one currency.

## Limits

A company with one sign-in and two cards has two of them. The sign-in itself is not one: that is
[[identity.account~1|the account of the identity domain]].
```

*Homonym.* `spec/identity/identity.account~1.md`, `job: definition`: another folder, another first
segment.

*Supersession with the S9 judgement.* The modeller lands `billing.account~2` (`change: meaning`)
and `billing.refund~2` (`change: reword`), buries the two `~1` files, repoints the refund link of
`billing.req.refund-window~1` with the reword, and files
`open_questions/2027/01/OQ-021-do-the-statements-on-billing-account-hold-per-contract.md` with
`blocks: ["[[billing.req.refund-window~1]]", "[[billing.inv.account-has-one-payer~1]]"]`. The
analyst's verdict on the demand (holds — it speaks of the account that was charged) and the
modeller's on the invariant (does not hold; replaced by
`billing.inv.charge-names-one-payer~1`, `change: context`, a new stem because the claim in the
name changed) are two sentences of the answer note; the demand's account link and `uses` entry are
repointed; `OQ-021` is resolved by the answer and archived by the existing implication.

**(13) Scenarios.**
- **S1.** The analyst returns one report; after the owner's answers it writes the demand and the
  goal decision; the modeller writes the two definitions and returns its objections to the demand.
  Sessions: main + 2. G1(d): 1 note + 4 loads, all in or next to one folder, paths by one rule.
- **S2.** Reword → `…refund-window~2`; meaning → `~3` and an open question if anything depends on
  it. References name an edition: changed-since is visible as `~1` while `~3` is live.
- **S3.** Two folders. Rename → `billing.ledger-account~1` supersedes `billing.account~2`
  (`change: rename`); after the batch repoint a raw link reads
  `[[billing.ledger-account~1|account]]`, so the dated wording is visible without a tool `[P D3]`.
  Redefinition → next edition, `change: meaning`, an open question.
- **S4.** `billing.req.refund-eligibility~1` and `billing.req.refund-destination~1` supersede
  `…refund-window~3` (two new stems, `change: split`); the test's anchor is `stale`; the answer
  note says which half the test exercises; `code_follows` marks the work.
- **S5.** Different names merge; equal names conflict on the path. Two branches that both file an
  S9 question take the same `OQ` number — this candidate adds traffic to that counter `[P CC]`.
- **S6.** The same trace; the relay stays (one round).
- **S7.** `billing.req.refund-window~2` → `spec/billing/billing.req.refund-window~2.md`, else the
  graveyard glob; the live edition is `spec/billing/billing.req.refund-window~*.md`.
- **S8.** Glossary rows → definitions; `INV-n` → invariants with `former_ids`; `FR-001` items →
  demands, each given a name by the analyst (a judgement, not a transcription).
- **S9.** As worked above.

**(14) Assessment material.**
*Advantages.* The fewest new things in kadmos: one kind, one home, one path rule, no counter, no
minting; a domain is something a reader, the ontologist and a session can open as a folder; S9
runs on a kind, a template and a lifecycle that exist today, with the reasons recorded; full and
lean profiles are the same; one question round instead of two agents each pausing.
*Drawbacks that remain.* Kind-level checks become name- and field-level checks that Lynkeus is not
seen to do. A requirement has no number to cite, and its name freezes a topic word. A re-cut of
domains re-identifies every statement that moves. One role per `job`, not per kind. The analyst
validates its own framing; the cross-challenge is by a role whose strength is formalising, not
product sense. The relay to the owner stays. Two notes and an `OQ` number per meaning change.
*Fails if* the descendants already keep invariants and glossaries as distinct kinds (U3) — then
this merges what they separate, against "extend, never redefine" in spirit; domains are re-cut
often in a young product; Lynkeus cannot constrain an edge by its target's property.
*Unverified.* The implication-by-`job` reading; sections by `job`; the roadmap items; that the
merged analyst and the cross-challenge keep the quality of an independent expert.

---

### 6.5 CP — Capability passages

*The unit of meaning is one capability of one domain, told as connected prose; each demand is an
addressed paragraph in it. The same block anchor in the successor means the same statement.*
Lineage: BP, with NE's edition suffix and term stems, base, Y2–Y4, Y7–Y10, Y12. It is kept because
it is the only candidate that resolves atomic-note-against-readable-whole (T5) in the other
direction; the owner's "short notes" `[O]` is the statement it strains.

**Holds together because** anchor continuity is at once the identity of a statement, the computed
trace of a change, and what limits S9 judgements to statements that actually changed; the passage
gives the reader the whole and makes batching several changes cost one successor. Its cost — every
edition makes every link into the passage stale — is tolerable only with a tool that repoints in
bulk and compares paragraphs. Coherent swap: the *posture* arrangement.

**(1) Referent, domain, U8.** A reference refers to a paragraph of an edition:
`billing.spec.refunds~1#^req-1`. The item is `billing.spec.refunds#^req-1`, "the same requirement"
for as long as successive editions of the passage carry that key. Domain: a level under each home
and the first segment of every id (as BP, A1, CA). U8 as B4; a passage is not a decision (no
options, no date of choice) and not a standard (it is about the product).

**(2) Identifiers and paths.** BP wrote `.rN` and `<dom>.term.<name>`; spelled here as in NE.

| Kind | Grammar | Example → exact path | Counter |
|---|---|---|---|
| `passage` | `<domain>.spec.<name>~n` | `billing.spec.refunds~1` → `specification/billing/billing.spec.refunds~1.md` | none |
| a statement in a passage | `<passage id>#^(req\|ac)-<k>` | `billing.spec.refunds~1#^req-1` | `k` local to the passage item, next unused, by the writer |
| `term`, with its invariants | `<domain>.<word>~n`, `#^inv-<k>` | `billing.account~1#^inv-1` → `vocabulary/billing/billing.account~1.md` | none |
| `domain`, with its goals | `<domain>~n`, `#^goal-<k>` | `billing~1#^goal-1` → `domains/billing~1.md` | none |

*Anchor rules* `[P BP]`: a key names one statement for the life of the item; a reword keeps the
key; a change of meaning retires it and takes the next unused number; a retired key is never used
again; a split or merge is declared in the successor as `replaced: ["req-1 > req-4", …]`.

**(3) Kinds.** Two new (`passage`, `domain`), `term` reworked. No requirement, invariant or goal
kind. Fields: `aliases`, `bounded_context`, `status`, `change` (the coarsest sort in this
edition), `replaced`, succession, derived `uses` and `rests_on`, `confirmed_under`, `pinned_to`,
`code_follows`, `anchors_kept`. Passage body: one opening paragraph saying what the capability is
for; the demands, one anchored paragraph each; `## Met when`; `## Why`; `## Open`. Bound: at most
seven demands and about eighty lines, otherwise it is two capabilities.

**(4) Relations and link writing.** B1 and Y3 at passage level; "refines" between demands is a
block link in the sentence; a plan cites `…#^req-1` and `…#^ac-1`.

**(5) Glossary and ontology.** As NE (5) without the mapping note (fields and the "It is not"
sentence only); the invariants of a concept live in its own entry under `## Always true`, so a
redefinition shows in one diff which invariants survived.

**(6) Evolution.**

| Event | Created / buried / edited | Minted | Trace | Dependents |
|---|---|---|---|---|
| reword of one demand | 1 / 1 / 1 | `note_id` | same key, different bytes | **every** link and code anchor into the passage, to any key, is stale; all repointed mechanically because every cited key still exists |
| meaning of one demand | 1 / 1 / 1 | `note_id`, next local key | old key gone; `replaced` | links to surviving keys repointed mechanically; links to the retired key judged |
| several changes to one capability | 1 / 1 / 1 | as above | computed per paragraph | batching is free |
| split of a passage | 2 / 1 / 1 | — | both supersede; keys keep their numbers | repointed after judgement of which passage |
| rename of a term, retire | as NE | | | as NE |

**(7) S9.** *Found*: the stale report split by a computed class — links whose key survives
unchanged or reworded, and links whose key is gone or whose term changed meaning. *Judge*: B9.
*Holds* → targets repointed and the new targets appended to `confirmed_under`. *Does not hold* →
next edition of the citing passage. *Pinned* → `pinned_to`. *Undecided* → derived; because the
unit is a passage, one undecided link marks the whole passage, though one demand depends on it —
the report names the paragraph. *Lynkeus enforces*: LN1, LN2, `confirmed_under`, and the
comparison of a paragraph under one key across two editions (load-bearing; the script can compare
bytes, not meaning).

**(8) kadmos decisions.** *Extended:* D-015's identifier clause as NE, and further: a statement's
identifier includes a block anchor; D-062 point 3, with "a repoint to the same key needs no
recorded judgement". *Kept and used:* D-064 clause 1 (a successor restates a buried predecessor in
full). The roadmap items `specification-subtype` and `requirement-and-adr-subtypes` are answered
differently: there is no requirement kind `[P BP]`. D-007: two kinds exposed.

**(9) Asked of Lynkeus.** *Seen:* LT. *Barely used:* LL1, LL2. *New:* LN1–LN5; grammar and
basename; one live edition per stem; a link to a key absent from its target fails; paragraph
comparison across editions; fragment resolution of `#^key` from `kadmos://` links (the standard
says so `[P BP reading standards/kadmos-links.md]`; the implementation was not read). No minting.

**(10) Agents.** The *manager* arrangement: skill `product-judgement`; `product_manager` (thin
wrapper) writes passages and domain notes on full, the main session on lean; one relay on full.
`domain_expert` is merged away: its analysis duties go to the product role, its challenge to the
modeller, which must read every passage to define its terms and state its invariants `[P BP]` —
three agents become two. `domain_modeller` writes term notes with invariants.
`consistency_checker` with a vault scope. Mechanics: B13, B14, plus `kadmos_note.py` doing the
bulk repoint.

**(11) Migration.** Skeleton 2.4; in M5 the old `FR-n` list must be regrouped by capability —
judgement, not transcription; `vocab --legacy` prints one temporary column mapping `INV-3` to
`billing.account#^inv-1`.

**(12) Worked notes.**

`specification/billing/billing.spec.refunds~1.md`

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: passage
gov_self_evolvement: false
retention: active
language: en
aliases: ["billing.spec.refunds~1", "Refunds"]
bounded_context: billing
status: proposed
change: new
uses: ["[[billing.refund~1]]", "[[billing.account~1]]"]
rests_on: ["[[D-012-refunds-return-to-the-paying-instrument]]"]
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
# Refunds

A customer who was charged by mistake, or changed their mind soon after paying, gets the money
back without writing to anyone. This passage says when a [[billing.refund~1|refund]] is due and
where it goes; how a charge is made is told in [[billing.spec.charging~1|charging]].

When a customer asks for a refund within fourteen days of a charge on a monthly plan, the system
SHALL return the full charge without a support agent taking part. ^req-1

A refund SHALL go to the [[billing.account~1|account]] that was charged, never to a destination
the customer picks. ^req-2

## Met when

Given a charge made on 1 March, when the customer asks for a refund on 15 March, then the full
charge is returned; asked on 16 March, the request is refused and the reason is shown. ^ac-1

Given a refund for a charge on account A, then the amount appears in A's history as a refund and
nowhere else. ^ac-2

## Why

The destination is fixed because
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
The window exists for the goal of [[billing~1#^goal-1|fewer support contacts]].

## Open

Whether annual plans get the same window
[[OQ-007-refund-window-for-annual-plans|is still open]]; until it is, the first demand covers
monthly plans and the passage stays proposed.
```

`vocabulary/billing/billing.account~1.md` — frontmatter as NE (12); body as there, followed by

```markdown
## Always true

An account has exactly one payer. ^inv-1

An account has exactly one currency, fixed when it is created. ^inv-2
```

*Homonym.* As NE. *Supersession with the S9 judgement.* `billing.account~2` lands with
`change: meaning`, `replaced: ["inv-1 > inv-3"]` ("every charge on an account names exactly one
payer" as `^inv-3`), `^inv-2` kept; `billing.refund~2` with `change: reword`. In
`billing.spec.refunds~1` the refund link is repointed mechanically; the account link stands in
`^req-2`, whose term changed meaning — the product role judges it holds, repoints it and adds
`confirmed_under: ["[[billing.account~2]]"]`. A second passage, `billing.spec.statements~1`,
cites `[[billing.account~1#^inv-1|the one payer of the account]]`: the key is gone, the sentence
does not hold, and `billing.spec.statements~2` restates the passage with that demand retired and
a new key in its place.

**(13) Scenarios.**
- **S1.** The product role lands the passage (or a successor that adds `^req-1`); the modeller the
  two terms. G1(d): "what must it do, why, what is open" from one load; "what does account mean"
  one hop.
- **S2.** Reword of `^req-1` → `~2`, key kept; say 12 links in 8 notes and 3 code anchors: 15
  one-token edits, none judged `[P BP]`. Meaning → `~3`, `^req-1` retired, `^req-3` new,
  `replaced: ["req-1 > req-3"]`; an anchor on `…~1.md#^req-1` is reported "meaning changed since
  referenced", one on `#^req-2` "unchanged, repoint".
- **S3.** As NE for terms; the concept's invariants travel with it.
- **S4.** `^req-1` split into `^req-3` and `^req-4`; the test's anchor is reported with two
  candidates; `code_follows` marks the work.
- **S5.** Two branches adding a demand to one passage both create `…~2.md`: a Git conflict,
  resolved by hand into one edition; different passages or terms merge cleanly.
- **S6.** The lean main session writes the passage under the same skill.
- **S7.** `billing.spec.refunds~1#^req-1` → the path, then the paragraph; if not live, list
  `…refunds~*`, look for the key, else read `replaced`.
- **S8.** Glossary rows and `INV-n` go into term notes; an invariant over two concepts goes to the
  entry of the concept whose state it constrains.
- **S9.** As worked above.

**(14) Assessment material.**
*Advantages.* A capability is read as connected prose with its reasons and open points in one
load; the fewest kinds after DF and the fewest notes; no counter and no minting; judgement is
asked only where a statement actually changed, by computation; several changes to one capability
cost one successor.
*Drawbacks that remain.* Any change to a passage makes every link and code anchor into it stale,
and code must be edited for each. A one-word reword re-lands eighty lines. A demand cannot have a
status of its own (N6). `^req-3` is mute outside its passage. Anchor discipline rests on the
author until paragraphs are compared. A passage is not a short note. One relay on full.
*Fails if* there is no bulk repoint tool; passages grow past the bound into the monolith this
study set out to replace; the descendants already keep one invariant per note (U3).
*Unverified.* Paragraph comparison; `#^key` resolution from `kadmos://`; block-anchor keys with a
hyphen; that sessions answer better from one passage than from five short notes — no study exists
`[R]`.

---
## 7. Comparison against the characteristics

Observations, each traceable to the candidate's section; no grade, no order of merit. C6 is a
gate: none of the five breaks a decision silently — each row says what is revised. "k" is the
number of live notes that link the changed note.

| | KN | NE | IS | DF | CP |
|---|---|---|---|---|---|
| **C1 Reading coherence** | A note is whole on its own; raw link is `[[TERM-007-account-billing\|account]]`, the longest target of the five; writer needs the placeholder of Y4 | Whole on its own; raw link `[[billing.account~1\|account]]` says domain, word and edition | Meaning is split: the need on the root, the wording in the statement; a body link `[[billing.account\|account]]` is the shortest and never dated | Whole on its own; raw link says domain, job, word, edition; a demand's name may lag its title | The capability reads as one text with reasons and open points; a single demand has no page of its own |
| **C2 Continuity of reference** | Old handle resolves by glob to `graveyard/`; item = `lineage` field, read from frontmatter; changed-or-not from the chain | Old id shows item and edition in the text; changed-since = a later edition is live; path by rule | A body reference never breaks and always shows the current statement; what was relied on is in `as_of` only | As NE; a renamed term is a different stem, joined by `supersedes` only | Key survives a reword and dies with the meaning; `replaced` carries splits; outside the passage the key means nothing |
| **C3 Identifier fitness** | Existing descriptor form; all minted by counter; path needs a glob; domain repeated in term slugs by convention | Grammar new; counters on two kinds, names elsewhere; path by rule; re-domain of a concept = new item, of a requirement = field change | As NE plus bare stems for roots; two notes answer to one stem family | Grammar new; nothing minted; path by one rule; re-domain re-identifies every kind; a name must be invented for every demand | Grammar new plus anchors; local keys handed out by the writer; path by rule, then a paragraph |
| **C4 Cost and trace of change** (reword of a note with k dependents) | 1 new, 1 buried, 2 ids minted; k body targets + k mirror entries change, each to an unrelated handle | 1 new, 1 buried, `note_id` only; k one-token diffs `~1`→`~2` | 1 new, 1 buried, root pointer edited; **0 bodies**, k `as_of` entries | as NE | 1 new, 1 buried; **every** link and code anchor into the passage, whichever demand it cites |
| — meaning change adds | k judgements; `confirmed_under` on each dependent; reasons in commits | k judgements; +1 `revalidation` note holding all reasons | k judgements; the `as_of` edit is the record; reasons in commits | k judgements; +1 open question, +1 answer, 1 `OQ` number | judgements only for links to keys that changed, by computation; `confirmed_under` |
| **C5 Vocabulary power** | One entry per concept per domain; homonyms told apart by handle and slug convention; mapping = fields, loss only in prose of the entry | Homonyms told apart in the raw link; mapping note with loss per direction; rename ≠ redefinition by `change` and by stem rule | Concept root is the word's stable target; a rename touches no dependent body; mapping note | Glossary = filter of one folder; id always shows the current word; mapping is a statement in the translating folder | As NE without the mapping note; invariants travel inside the concept's entry |
| **C6 Conformance** (revised, named) | D-062 point 3 only; D-015 whole | D-015 identifier clause; D-062 point 3; one roadmap item answered differently | as NE, further (root notes); a reading of D-020 for `stated_by` must be accepted | D-015 clause; D-062 point 3; D-007 strained by a general kind | D-015 clause incl. block-anchored ids; D-062 point 3; two roadmap items answered differently |
| **C7 Demand on Lynkeus** | LN1–LN6; **LN6 with rewrite is load-bearing** on every new kind; grammar is the existing one | LN1–LN5, new grammar, LN6 on two kinds, record coverage; nothing unverified is load-bearing before adoption (script stands in) | NE's plus pointer/`as_of` rules and a Git comparison; `as_of` staleness load-bearing | LN1–LN5, grammar, edge constrained by target property, sections by `job`; LL1 useless; no minting except more `OQ` | LN1–LN5, grammar, **paragraph comparison load-bearing**, fragment resolution; no minting |
| **C8 Economy** (new kinds) | 3 + `term` reworked; 1 skill; agents unchanged in number | 4 + `term` reworked + 1 record kind (+1 mapping kind on first need); 1 skill; TPM agent removed | 8 + `term` reworked; 1 skill; agents unchanged in number | 1; 1 skill; three agents become two plus a checker | 2 + `term` reworked; 1 skill; three agents become two |
| **C9 Ownership and lean** | One author role per kind; product judgement: TPM wrapper (full), main session (lean); 1 relay full, 0 lean; consistency: checker + modeller sweep | Same roles; product judgement in the main session in both profiles; 0 relays | As KN with `product_manager`; the relay is durable (question and answer notes) | One role per `job`, not per kind; analyst is an agent in both profiles; 1 relay; the analyst checks its own framing | As KN; the expert's challenge moves to the modeller |
| **C10 Migration** | Smallest change of form (descriptors exist); `INV-n` renumbered to padded handles, `former_ids` | New grammar and homes; `INV-3` → `INV-3~1` keeps its number | Most notes to create (root + statement for each item) | Smallest vault setup, widest agent change (~50 files); every `FR-n` needs a name | `FR-n` regrouped by capability and `INV-n` re-homed into terms — two judgement steps |
| **C11 Assumption load** | Minting with rewrite; Obsidian placeholder flow; label tolerance after the handle | `~` and `.` in basenames; alias completion; subdirectory pinning a field; hooks on an external vault; skill-held posture | NE's plus: writers choosing item vs statement correctly; need stays stable; D-020 reading | Implication and sections by `job`; descendants not separating kinds; merged analyst keeps quality | Paragraph comparison; `#^key` from `kadmos://`; bound holds; one passage answers better than five notes |
| **C12 Coherence** | Opaque handle ⇒ needs glob, placeholder and `lineage`; all three present | Edition in the name ⇒ staleness by pattern, item by stem, one record per change set | Root ⇒ stable links ⇒ pin must live elsewhere (`as_of`) ⇒ a stored pointer; holds only with both notes kept in step | One kind ⇒ one home ⇒ folder = domain ⇒ current word in the name ⇒ rename = new stem | Anchor continuity carries identity, trace and S9 scope; fails together if anchors drift |
| **C13 Running cost** (S1; G1(d)) | main + 2–3; 1 note + 4 loads, each by glob | main + 2; 1 + 4, paths by rule | main + 2–3; up to 8 files in two hops, or one `show` | main + 2; 1 + 4, one folder | main + 2; 1 passage + 1 term |
| **Notes per item** (live) | 1 | 1 | 2 | 1 | fewer than 1 (up to seven demands per note; invariants inside terms) |
| **Repoint / revalidation effort per change** | every change repoints k bodies; meaning adds k frontmatter marks | reword k one-token edits; meaning adds one record note | bodies never (except merge); k `as_of` edits either way | as NE; a term rename is also a k-link batch | all links into the passage on any change; judged subset computed |

---

## 8. What each candidate buys and pays relative to KN

KN is the reference because it changes least in kadmos. The rows are trades, not merits.

| Candidate | Buys | Pays | Tension moved (`01_goals.md`) |
|---|---|---|---|
| NE | no mint on a reword; item and edition legible in every raw link; path without a search; reasons for verdicts in the vault; no relay to the owner | reopens D-015's identifier clause; a new grammar Lynkeus must learn; unverified characters in basenames; product judgement depends on a skill being followed by the main session | stable id vs readable id — toward readable; curation vs relays — toward none |
| IS | prose that is never repointed; one address per requirement for the whole life of the product; owner questions that outlast a session | twice the notes; two link targets to choose between; a stored pointer; acceptance anchors from code go stale anyway (N3) | immutability vs cost of change — the cost moved from bodies to `as_of`; atomic note vs whole — toward more, smaller notes |
| DF | the fewest new things; a domain one can open; S9 with no new kind; same agents in both profiles | kind-level checking; requirement numbers; independence of the domain challenge; `OQ` counter traffic; identity tied to the domain cut | one-home-per-kind vs domain grouping — resolved by having one kind; economy vs typed checks — toward economy |
| CP | a readable whole per capability; fewest notes; judgement only where a statement changed | mass staleness on every edition; per-demand status; the short-note norm; a comparison tool that does not exist | atomic note vs readable whole — toward the whole |

Two parts are independent of the five and can be moved between them: the agent arrangement
(section 5), and where the S9 reason is kept (on the dependent / a record note / an open question)
— except in IS, where the `as_of` edit is the record by construction.

---

## 9. What could flip a comparison, and what is unknown

| # | Condition or unknown | Candidates affected | Cheapest test |
|---|---|---|---|
| F1 | Lynkeus cannot mint a counter at landing and rewrite the links that used the provisional id | KN on every kind (the recorded double mint recurs); NE, IS on two kinds; DF only through `OQ`; CP not | ask the Lynkeus author for the landing-time contract; until then count hand-mint collisions in kadmos's Git history |
| F2 | Lynkeus cannot check "a body diff touches link targets only" (LN1) | all; the hook stands in, so it is a loss of enforcement, not of function | a 30-line script over one `git diff` of a repointed note |
| F3 | Obsidian mishandles `~` or `.` in a basename (link completion, rename, graph), or does not complete from `aliases` | NE, IS, DF, CP (ids are basenames); KN only for alias completion | a scratch vault with six files; ten minutes by hand |
| F4 | Links held in frontmatter properties do not appear in backlinks, or links into `graveyard/` do not show as such | all (mirror fields); IS most (`as_of` is the only sign of doubt) | same scratch vault |
| F5 | Hooks cannot guard a vault that lies outside the session's project, or are not deployed on the lean profile | all (B13, B14); NE and DF most, having no curator between writer and vault | one session on the work profile writing into an external vault. **Fallback if it fails:** the landing steward of D2 (one agent that alone writes into the vault), at the cost N5 names |
| F6 | Rewords are much more frequent than meaning changes — or the reverse | frequent rewords favour IS (no body touched) and hurt CP and KN; frequent meaning changes make IS's second note pure overhead and NE's record note frequent | count both in the history of an existing `spec.md` / `domain_model.md` pair of one project |
| F7 | The descendant vaults (not readable here) already keep requirements or invariants under their own kinds or ids | DF (would merge what they separate); CP (no invariant note); NE, IS (second grammar beside theirs); KN least | the owner lists the kinds and one id per kind from each descendant |
| F8 | The main session does not hold the product posture from a skill as well as a dedicated agent does | NE (both profiles); every candidate's lean profile | one S1 run each way on the same owner input, findings compared by `statement_checker` |
| F9 | A merged analyst loses what an independent expert finds | DF; CP in part (expert merged away) | the same S1 input through both arrangements; count unvalidated assumptions that survive |
| F10 | Domains are re-cut often while the product is young | DF and CP (identity of every note), NE and IS for concepts only, KN not | ask the owner how often contexts moved in past projects |
| F11 | Writers (models) pick the wrong target when two exist — item or statement | IS | twenty generated notes, links classified by hand |
| F12 | Paragraphs under one key cannot be compared better than by bytes | CP (a reword and a meaning change look alike to the tool) | none cheap; the author's `change` declaration is the only signal |
| F13 | kadmos does not accept `stated_by` as derived state under D-020 | IS (falls back to deriving the live statement by listing — then a root is only a name, and the candidate approaches NE) | question Q8 |
| F14 | The owner reads brief §7 as forbidding edits to designation fields | none relies on it (N2); if allowed, every candidate's term rename drops to one edit and DF's "rename = new stem" loses its reason | question Q3 |

Unknown and not testable here: what Lynkeus will actually do with any N row; whether a session
answers better from one long note or several short ones `[R: no study]`.

---

## 10. Questions for the owner

Each separates candidates; answers the brief already gives are not asked again.

| # | Question | Separates |
|---|---|---|
| Q1 | When a note says "the refund requirement", should the link keep pointing at the wording that was read (and go stale when it changes), or follow the requirement to whatever it says now, with the pin kept in a field? | stay on the edition: KN, NE, DF, CP · follow the item: IS |
| Q2 | Is D-015's identifier clause to be reopened — and do requirements and invariants need a number at all? | no reopening: KN · numbers kept, clause extended: NE, IS · names only: DF, CP |
| Q3 | May the designation fields of a glossary entry (preferred, admitted, forbidden words) be edited in place, so that a rename is one edit — or is a preferred term part of the landed statement? | changes the rename cost in all five; removes DF's reason for a new stem |
| Q4 | After a declared reword, may dependents be repointed without a recorded judgement (B10), or is a sentence wanted every time? | "every time" raises the cost of KN, NE, DF, CP by one record per reword; IS and CP's computed class are least affected |
| Q5 | Who asks you the product questions: the main session itself, or an agent whose questions are relayed — and may the product manager and the domain expert be one agent? | main session: NE · agent on full: KN, IS, CP · merged agent: DF |
| Q6 | Is the domain an address — a folder and the first part of every identifier — or a property a note can change without becoming another note? | address for everything: DF, CP · address for concepts only: NE, IS · property: KN |
| Q7 | Is "one demand, one short note" a requirement of yours, or is a capability told as one bounded text acceptable? | short notes: KN, NE, IS, DF · passage: CP |
| Q8 | Is a pointer written by a script and checked for agreement ("the current statement of this item") acceptable under D-020? | IS |
| Q9 | Where should the reason for an S9 verdict be readable: in the vault (a record note, or an open question with its answer) or in the commit? | vault: NE, DF · commit: KN, IS, CP — movable between candidates except IS |

---

## 11. A.7 review of this file

| Check (A.7:14) | Result |
|---|---|
| Acting subject | Roles are named apart from holders in every agents table (role description / holder / what it decides / what it writes). "The script", "the hook" and "Lynkeus" are named as mechanisms that check; none is said to judge. One slip corrected in reading: where the text says "Obsidian shows", it means a reader using Obsidian sees. |
| Current distinctions | *Item*, *edition*, *stem*, *statement*, *root*, *passage*, *key* are each defined once (header, 6.3, 6.5) and used in one sense. Planner words are mapped (A "revision" = edition; BP `.rN` = `~N`; CC "statement" kind kept as DF's kind name, which collides with "statement" as U8 uses it — in 6.4 the kind is always written `statement` in code type). |
| Description boundary | Every candidate describes notes and rules that do not exist; nothing here was run. Identifier strings, paths and frontmatter in the worked notes are specimens, not validated against any vault spec. Counts in section 7 are read off the specimens. |
| Method and work | What a role is to do (the rule) is kept apart from what a run did (the trace in `run`, commits, record notes). "Judged" always names a role's act in a run; "computed" and "derived" always name a script's output. |
| Episteme and carrier | A requirement (what is demanded) is distinguished from the note that states it in sections 5 and 6 (1) of each candidate; this is exactly the axis on which KN/NE/DF/CP and IS differ. A glossary entry is a concept in a domain; its words are designations (B6). |
| Grouping | "Domain" is used as bounded context throughout, never as a team or a code package; "kind" is a kadmos note kind, and DF's `job` is deliberately not called a kind. "Lean" and "full" are deployment profiles of devbox-setup, not candidate variants. |

One page, by me, on my own text; an independent review is the next stage's.

---

## 12. Tentative, unverified, not done

**Tentative.**
- The five are my composition. Where parents disagreed I chose one spelling so that candidates can
  be compared (`~n` for every edition suffix; `product-judgement` for the skill; `change` values);
  a parent's author might not recognise every detail. DF's kind segment (`.req.`, `.inv.`,
  `.map.`) and its open-question-with-`blocks` record are my combination of CC, CA and D3. CP's
  `~N` replaces BP's `.rN`.
- The agent arrangement attached to each candidate is the parents' choice, not a necessity
  (section 8, last paragraph).
- Section 7's counts come from one fixture.

**Unverified.** Every row marked N or `[U]`; all of section 9. Planner claims marked `[P …]` were
taken as reported and not re-derived, except the three facts about D-006, D-005 and the root spec's
`typed_id`, which I read in kadmos.

**Not done.**
- FPF: Solution and checklist were read for C.38, C.32.PAD and A.7:14 only. C.32, B.5.2, B.5.2.1,
  C.40, C.39 and PSDA were applied from their headings and from the planners' use of them.
- The research report behind `[R]` marks was not opened; `[R]` repeats what the goals file or a
  planner relays.
- No Lynkeus, Obsidian or hook behaviour was tested; no descendant vault was read; the roadmap
  items under `roadmaps/note-kinds/` were not read by me.
- No worked note was checked against `.vault-spec.txtpb` field by field (baseline fields are
  copied from the planners' specimens).
- No ranking and no recommendation, by instruction.

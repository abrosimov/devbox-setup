# Revised candidates for the specification in a kadmos vault (stage 3b: one revision after review)

Kind: reviser's candidate specification — proposals put to the owner; nothing here is decided,
implemented or run. Section 8.2 is the reviser's judgement; the verdicts are
`06_acceptance.md § 1`. Use: whoever implements a chosen option (sections 2–5), or checks why a
form stands where it does (sections 6, 8, 9, 11).

Specifies: the shared base (2), the agent arrangements (3), the reference row K0 (4), what is
specific to each form (5), what could flip a comparison (9.2), the disposition of every review
finding (11). Depends on: `00_owner_brief.md § 2, § 7` (the owner's words; S9) · `01_goals.md`
(K § 2.1; G and S1–S8 § 3; T § 5; C § 6) · `04_review_1_distinctions_and_facts.md § 1` (facts
`E1`–`E18`) · `04_review_2_strategy_and_quality.md § 0.2` (the rate assumption) ·
`06_acceptance.md § 2–§ 6` (the three options with their worked notes, their comparison, the
order of commitment, the owner's questions, the unverified list) · `02_planner_detail.md`
(planner detail absent here) · `03_design_space.md` (axes, lineage, what no later file carries).

"Version 1" is the text this file revised:
`git show 6800482:"research_notes/Kadmos spec design/03_consolidated_candidates.md"`.

**Marks.** `[E n]` a fact review 1 established by reading the repository (its section 1 gives the
path) · `[R1-…]`, `[R2-…]` a review finding (section 11) · `[O]` owner statement in the brief · `[G]` goals file
· `[P x]` a planner's claim, not re-derived · `[I]` my inference · `[U]` could not be verified here
· `[A]` a number that follows from review 2's rate assumption
(`04_review_2_strategy_and_quality.md § 0.2`), not a measurement.
`DS/` = `/home/user/devbox-setup/roles/devbox/`; paths without prefix are in `/home/user/kadmos`.

**Words.** As `01_goals.md` §0. An **item** is the requirement, concept or invariant that persists
through change; an **edition** is one landed note that states it; a **stem** is an identifier
without its edition suffix; a **holder** is the model session that follows a role description in
one run; **landed** means present on the default branch of the vault's own repository `[R2-F3]` — which
presupposes that the vault is a Git repository; on the work profile that is the owner's question
В6 (`06_acceptance.md § 1.3`, `06 § 5`);
a **dependent** of note X is a live note with a link to X in a dependency position (2.4).

---

## 1. Facts this revision is rebuilt on

→ `04_review_1_distinctions_and_facts.md § 1` (E1–E18, with repository paths);
`04_review_2_strategy_and_quality.md § 0.1` (the tooling boundary, the global Git hooks directory,
the `OQ` counts).

---
## 2. Shared base (every candidate and K0, unless a line says otherwise)
### 2.1 The owner ruling, read once

The ruling's words: "Неизменяемость остаётся, меняться могут только ссылки на другие заметки для
актуализации и принятия решения о том, а валидна ли заметка в новом контексте" `[O]`.

**Body — strict reading, taken as the default.** In a landed body exactly one thing may change:
the target of a link, to a note reachable from the old target through `superseded_by`. Display
text and every other byte stay. The change is admissible only when the sentence around the link
still says what it said — D-062's own overturn sentence `[E3]`, which is the S9 verdict "holds".
Version 1's clause that a bare link gains display text is dropped `[R1-F9]`: a bare body link is
right only when the sentence is about the note, and then repointing changes what it says.

**Frontmatter — what kadmos allows today is everything `[E1]`; what each candidate actually
writes after landing is listed in four classes `[R2-F5]`:**

| Class | Fields | Why admissible | Who uses it |
|---|---|---|---|
| L lifecycle | `status`, `superseded_by`, `retention`, `retained_from` | kadmos already edits them; D-064 requires them at burial | all |
| R link repointed to a successor | stated relation fields (2.3); in IS also `stated_by`, `as_of` | `[E2]`; it is also literally what the ruling admits | all; IS most |
| A link added | none by default | — | none (version 1's `confirmed_under`, `pinned_to`, `code_follows` are removed) |
| T text added or changed | none by default | — | none (version 1's `anchors_kept: <reason>`, label aliases, in-place designation edits are removed) |

So every candidate stays inside the strictest reading that still lets a successor be recorded:
classes L and R only. Fields that state content — the preferred, admitted and forbidden words of a
glossary entry, `category`, `kind` — change by successor. What remains uncertain is put to the
owner as one question with three levels (**Q-A**, section 9.3): (a) L and R only, as assumed here;
(b) also A and T for bookkeeping, which would allow a verdict mark on the dependent and a late
"anchors kept" declaration; (c) also content fields, which would make a rename one edit in every
candidate. Nothing below depends on (b) or (c).

### 2.2 The repoint decision, stated in kadmos's own idiom

One decision that **takes precedence over D-062 point 3** ("a link is not … pointed at a different
note this way") for the single case where the new target is in the `superseded_by` closure of the
old one and the sentence around the link still says what it said; and **over D-064 clause 3**
("references to the buried predecessor stay valid and are expected") for dependency links of
kept-current kinds, which stay resolving but are expected to be settled. D-062 and D-064 remain
the authority for everything else `[E17, R1-F2]`. It needs successors of two standards:
`landed-note-lifecycle` (§ What may change in a landed note) and `kadmos-links` (§ Resolution:
"A link in a landed body is not edited to follow its target"). Frontmatter repoints need no new
rule `[E2]`.

**Uniform permission, per-kind obligation `[R1-F5]`.** The *permission* names no kinds: in any
landed body a link target may move along the closure and nothing else may change — Lynkeus checks
it by bytes and closure, with no per-kind table (D-064's rationale kept). The *obligation* is per
kind and is a rule for roles, reported by the audit: in a **kept-current** kind (requirement,
concept entry, invariant, domain, goal, mapping) a link to a note that is no longer current is an
unsettled dependency that the kind's author role must settle; in a **record** kind (decision,
open question, deliberation, changelog entry, revalidation record) it is a citation nobody is
asked to touch.

### 2.3 Identifiers and D-006 `[R1-F1, E7, E8]`

- A kind that keeps today's handle (`REQ-00012-refund-window`) keeps exactly one alias, the
  handle, as today. No label is added to `aliases` by any candidate `[R1-F10]`.
- A kind whose identifier is not a handle carries it in a **declared field `spec_id` with a
  `pattern`**, as `requirement_id` does on `external-feature-requirement`; the file basename
  equals `spec_id`; the note has **no `aliases`** (optional in the baseline). This takes
  precedence over D-015's identifier clause for those kinds — the clause the owner opened `[O]`.
  **No candidate needs D-006 opened.** The price: no Obsidian completion from aliases; a note is
  found by typing part of its file name `[U for Obsidian's matching]`. If the owner wants word
  completion on notes whose file name is a number, D-006's first-alias clause would have to be
  opened — not assumed anywhere below.
- Composite identifiers are written here with `_` between parts and `-` inside a part, the last
  part being the edition number: `billing_account_2`, `REQ-12_2`. A stem part must contain a
  letter, so the edition is always the last part. This spelling is the reviser's choice `[I]`, not
  a consequence of D-006: D-006 limits `aliases`, and the identifier is in `spec_id` `[E7]`. The
  spellings the owner chooses among, and what each asks of Lynkeus and Obsidian (`[R1-F18]` for a
  dot): `06_acceptance.md § 2.0`, «Три написания составного идентификатора».
- Succession, staleness and the admissibility of a repoint are defined on the `superseded_by`
  closure only; a name pattern is at most a fast pre-filter `[R1-NE-1]`. A stem once used is never
  issued again: the mint and the name check look at live homes and at `graveyard/` and `archive/`.
  A stem is therefore a mnemonic key chosen at minting, not "the current word".
- `bounded_context` is everywhere a list of plain strings (`["billing"]`), each the `key` of a
  live domain note; a script, later Lynkeus, checks membership (a new capability). A domain note
  can then be superseded without touching the notes of its domain `[R1-KN-1, R1-NE-3]`.
- **A domain whose words are Russian (T13) `[R1-F19]`.** `preferred`, `admitted`, `forbidden` are
  declared fields, not aliases, and may hold Cyrillic. The identifier's word is then a Latin key
  chosen by the modeller — a transliteration or a gloss, a designation of its own that is not the
  preferred term. File-name completion and any "the name shows the word" property work on that key
  only. This holds for every candidate, KN's slug included.

### 2.4 Writing rules (to land as one kadmos standard; answers CAD-FR-21 by decision)

1. A link sits on the words that name the linked thing, or state its claim; those words are the
   display text. Strip the brackets and the sentence still reads; delete every parenthesis and no
   link is lost; no section consists only of links; within one anchored paragraph each concept is
   linked at its first mention.
2. Which words `[R2-F10]`: a concept — the words that name it (`[[…|the account]]`); a decision —
   its claim in one clause, or its subject; an open question — the subject of the question, never
   a predicate such as "is still open".
3. **A body does not assert the status of another note, or its own** `[R1-F7]`. Scope is written
   time-free ("covers monthly plans; annual plans are the subject of `[[OQ-007-…|the question of
   their window]]`"). Whether the question is open is read from the question's own `status`; that
   it bears on this note is the question's `blocks` entry. The rule holds for kept-current kinds
   (2.2); a record note is dated and says what happened (`06_acceptance.md § 1.3`).
4. Display text of at most one clause is citation, not a restatement of the linked note; anything
   longer is the paraphrase D-064 clause 1 forbids for a live target `[R1-F12]`. kadmos must say
   this sentence in the standard; it is the one item of CAD-FR-21 version 1 left unanswered.
5. One demand per unit; "how we would know" is a mandatory section; acceptance is written once,
   by the requirement's author, each case ending in a block id that plans and tests cite.

**Dependency positions** `[R1-F6]`: body links, and the stated relation fields `refines`,
`broader`, `part_of`, `distinct_from`, and a mapping's `from` / `to`. **Record
positions**, never scanned and never repointed: `supersedes`, `superseded_by`, `former_ids`, and
every field of a record kind. Cross-kind relations (requirement → concept, → decision, →
invariant, → goal) are **not** stored in frontmatter: they are the body links, classified on demand by
the kind of the target `[R2-F9]`. No reader of a stored mirror was named; one can be added later
on new editions if Lynkeus is found to check typed targets and something reads them.

Rules a planner proposed beyond these five: `02_planner_detail.md § 1`.

### 2.5 Kinds, change, and what a decision is

- A requirement or invariant is a standing statement a test of the product could check; a decision
  records a choice among options at a time; a standard binds how notes and work are done.
  `external-feature-requirement` and its landed notes are untouched. Decisions and open questions
  keep `D-NNN`, `OQ-NNN`.
- Smallest set of kinds: a carrier for a demand, a concept with its terms, an invariant, a domain.
  kadmos ships no scenario, persona, metric, assumption or risk kind; a descendant's own
  `scenario` kind (`SC-NNNNN`, `[E11]`) is untouched, and where it exists an acceptance case may
  be a link to a scenario note instead of a block.
- **The kind that states a concept is called `term` in kadmos** (D-005, `kadmos-links` § Terms
  across vaults, the `vocabulary/` spec). No `term` note exists in kadmos, so the name can still
  change and is frozen by the first note `[R1-F20]`. It is a decision of migration step M1; this
  file writes `term` and means "concept entry".
- A concept entry carries `preferred`, `admitted`, `forbidden`, `former`, `category`; relations
  inside a domain `broader`, `part_of`; across domains `distinct_from` (a field) or a mapping
  with relation, loss and use. A homonym is two entries, one per domain.
- **`change`** on every successor, asserted by the author role: `new` · `reword` · `rename` ·
  `meaning` · `correction` (the predecessor was wrong; for code this means what was built on it
  may be a defect) · `split` · `merge` · `context` (restated because something it depends on
  changed) · `move` `[R1-F13]`. Retirement is a status with burial and no successor. Version 1's
  `formal: checked` is dropped (an evidence claim with no link to the check); `formal` is
  `prose` or `formal`.
- A successor also declares **`anchors: carry | move`** before it lands: `carry` — a code anchor
  on the predecessor is still true (default for `reword`; also the "left on purpose" case of
  CAD-FR-32, with the reason in the successor's `## Why`); `move` — the anchor is work to do. It
  is written before landing, so no landed frontmatter is touched `[I; replaces version 1's
  `code_follows` / `anchors_kept`]`.

### 2.6 S9: the owner's case

**Found** `[R1-F6]`. A live note of a kept-current kind with a link in a dependency position to a
note that is: (i) *superseded* — it has a successor chain; (ii) *retired* — buried, no successor;
(iii) *a resolved open question* — archived with its answering decision `[E10]`; for these the
dependents are the question's own `blocks`. Since wikilinks are basename links `[E4]`, the
dependents of X are every live note containing `[[<basename of X>` — a text search suffices.

**Who judges, and who starts the run** `[R1-F15, E18]`. The judge is the role that authors the
dependent's kind; one judgement per dependent even when several of its targets changed. Every
judging run is started by the **main session**: the role that made the change returns a list of
dependents it may not judge; the main session judges those whose role it holds and starts one run
of each other author role with its list. No subagent starts another.

**The test** is D-062's sentence: does the sentence around the link still say what it said, read
against the successor?

| Verdict | What is done | Trace |
|---|---|---|
| holds | the body link target (and any relation field naming the same note) is repointed | the diff, plus the candidate's record (sections 4–5) |
| does not hold | a successor of the dependent is written (`change: context`), and its own dependents enter the procedure | succession fields |
| holds only against the old meaning | **a successor of the dependent that states the relied-on meaning in its own words** — D-064 clause 1 lets a note restate a buried one. There is no pin: a live note never rests on buried text `[R1-F4, E15]` | succession fields |
| target retired | the dependent is restated without it, or retired | succession fields or status |
| target is a resolved question | the dependent is re-read against the answering decision; unchanged, or a successor | none, or succession |
| after a split | the judge chooses which successor the sentence means; needing both is "does not hold" | as above |
| undecided | nothing is edited. The dependent keeps its link to the no-longer-current note; a **new** open question is filed whose `blocks` names it. Nothing is stored on the dependent | the question; derived "in doubt" |

What differs per form is where the reason of a verdict is recorded: "S9 record" in sections 4
and 5.1–5.5. The steps with their performer per profile, as the owner reads them:
`06_acceptance.md § 2.0`, «S9 — общая процедура».

**Who is told.** A "does not hold" on an accepted requirement or goal always reaches the owner (it
changes what was agreed). A "holds" on an accepted requirement after a `meaning` or `correction`
change of something it uses is shown to him in one batch per change set. Nothing else is `[R2-F8]`.

**Reword shortcut, and who certifies the label** `[R2-F7]`. When every edition on the path from
the old target to the live one is `reword` (or `rename` while the old word is still admitted), the
role that reworded repoints all dependents in the same change set, each listed, without a
per-note judgement. Because the role that benefits chose the label, every `reword` successor that
had dependents is listed in the next audit with the byte difference of the two editions, and the
author role of any dependent may reject the label, which turns that repoint into an ordinary
judgement. Whether the owner wants a judgement even after a declared reword is question Q-H.

**After a rename** the display text is never changed, so a sentence may say "account" under a link
to an entry whose preferred term is now "billing account": still admitted → valid, dated wording;
now forbidden → the dependent does not hold.

**Code** `[R2-F4, E5]`. An anchor is not a note and is changed by an ordinary code change of the
file's owner. An anchor on a buried edition still resolves, outcome `stale`. Three reported
states, none stored: **current by succession** — every successor on the path to the live edition
declares `anchors: carry`; no code change is needed, and the report says why the anchor names an
old edition · **to move** — some successor declares `anchors: move` · **dead** — the target was
retired. Only the second and third cost a code edit.

**Landing and the gate, per profile** `[R2-F3]`.

| | Personal profile (vault in the project's repository) | Work profile (lean; vault outside the repository) |
|---|---|---|
| Who writes | the role holders of the chosen arrangement, on a branch | the main session and the two deployed subagents, in the vault's working tree |
| Who lands | whoever merges the branch into the default branch | the owner of the vault's repository commits there; the session does not commit in it unless told to |
| Guard (a landed body's diff touches only link targets within the closure) and gate (every unsettled dependent is named in the `blocks` of an open question) | a Git `pre-commit` and `pre-merge-commit` hook in the hooks directory the playbook already deploys for every repository; it runs for a session of any engine, for changes made through a shell, and for an edit made in Obsidian `[I — first form to test; a fast-forward merge runs no hook]` | the same Git hook in the vault's repository, if the vault is one; the session runs the same check before it says "ready to commit". An external vault is itself not defined in kadmos (CAD-FR-20 `proposed`), and a code anchor's `oikos` cannot address it under today's standard `[E13]` — a gap for every candidate |
| Backstop | the health report (2.7) at the start of the next specification session | the same |

*S9 on the work profile, worked once.* The main session starts a `domain_modeller` run; it writes
the successors of *account* (`meaning`) and *refund* (`reword`), sets the lifecycle fields of the
two predecessors and moves them to `graveyard/2027/01/`, repoints the refund links (reword), judges
the invariant itself (does not hold → successor) and returns "the refund requirement links
*account* and is not mine". The main session, holding the product role on lean, reads the
requirement against the new entry, finds that it holds, changes one link target and writes the
record the candidate asks for. It runs the gate, shows the owner the verdict, and says the vault
is ready to commit. The owner commits; the Git hook repeats guard and gate. If the hook cannot be
installed there (flip condition F5), the only checks are the one the session ran and the next
health report. *S5 with a supersession:* branch A buries X; branch B adds a note linking X; the
merge is clean; the `pre-merge-commit` hook reports B's note as an unsettled dependent, and
whoever merges settles it or files a question.

### 2.7 Tooling, charged to every candidate `[R2-F2, R2-F6]`

kadmos assigns vault automation to Lynkeus. A devbox-setup script (`kadmos_note.py`) is therefore
a second implementation of part of Lynkeus's job, and is carried as a cost with a retirement rule:

| Function class | Functions | Fate |
|---|---|---|
| Reading (needed whatever Lynkeus does) | `show <id>` (the note, where it lies, its succession, the derived doubt); `dependents <id>`; `vocab <domain>` (generated view: preferred, admitted, forbidden, former, one line per concept — the reader's input and the reviewer's word list); `health` | stays |
| Bridging | `vocab --legacy` (the old glossary and invariant tables for unswitched readers) | deleted at M7 |
| Standing in for a Lynkeus rule | `check` (grammar, basename = id, links resolve, the writing-rule patterns); `guard`; `gate`; `mint` | each function names the Lynkeus rule that retires it; **Lynkeus wins** where both run, and the stand-in never refuses what Lynkeus admits; a deploy test fails when the kadmos distribution pinned by devbox-setup declares that rule while the function is still enabled |
| Candidate-specific | KN `resolve`; IS pointer and `as_of` fill; CP key issue, bulk repoint, paragraph comparison | per candidate |

Size `[I]`: four reading and four stand-in functions with tests are the largest single piece of
new work in every candidate except K0.

**The health report** is derived from the vault, stores nothing (D-020 safe), and is shown by the
session that opens specification work, before anything else: live kept-current notes with an
unsettled dependency (count, oldest age) · open questions with a non-empty `blocks` (count, age) ·
share of successors labelled `reword`, and rejected labels · links failing the writing rules in
notes landed this month · forbidden or former words in live notes · identifiers in bodies that
resolve to nothing · accepted requirements landed with no challenge record. Each candidate
attaches one number to its "fails if" line at which the form is reconsidered (sections 4–5); all
thresholds are proposals `[I]`.

**Vault audit.** A new role description, `vault_auditor` (tools Read, Grep, Glob; no shell, no
write; deployed on lean; loads only the mechanics skill), started by the main session at the end
of a specification run. It is not `consistency_checker`, whose definition is the agent-library
audit `[E18, R1-F15]`. A successor is always written by the kind's author role.

**Mechanics** are described once, in a skill loaded by every writing role and by the lean main
session; form is declared in the vault (templates, directory specs); a deploy test pins the skill
to the kadmos distribution, and at run time the script reads the vault's own directory specs.
Commands pass `VAULT` and the notes in scope; a holder opens those notes and follows links one
hop. A working record of a run (the expert's analysis, a judging run's notes) has no kind of
its own until kadmos answers CAD-FR-34 `[R1-F14]`; until then it has a temporary home in the
vault (`06_acceptance.md § 1.3`). What each consumer loads, and the `show` banner:
`02_planner_detail.md § 7`.

### 2.8 What is asked of Lynkeus by every candidate

| # | Rule | Seen in kadmos's specs? | Until then |
|---|---|---|---|
| LT | required fields, closed field sets and value lists, vault-wide uniqueness, `supersedes`/`superseded_by` as inverse edges, `superseded` ⇒ successor named and buried, acyclic edges, implications keyed on a property value | yes | — |
| LL | relation fields with non-empty `target_kinds` (for the stated relations of 2.4 only); closed ordered `sections` | in the language, barely used | `check` |
| LN1 | a landed body's diff touches only link targets, each new target in the `superseded_by` closure of the old — uniform across kinds | new (D-062 already asks to tell a move-following rewrite from an edit) | `guard` |
| LN2 | report: a live note of a kept-current kind with a dependency link to a superseded, retired or resolved note; never a record position | new | `gate`, `health` |
| LN3 | `change` present when `supersedes` is non-empty; `anchors` present with it | new | `check` |
| LN4 | the acceptance section is non-empty once `status: accepted` | new | `check` |
| LN5 | a `forbidden` word in a note of the same domain; `bounded_context` ∈ keys of live domain notes | new | `check` |
| LN6 | mint at landing | new, assigned by the owner `[O]` | `mint`; per candidate |

Truth of prose, whether a `reword` is one, and whether a sentence "still says what it said" are
on no list: they are left to named roles.

### 2.9 The descendants' landed identifiers `[E11, R1-F16]`

Observed: daidalos keeps invariants and scenarios as notes of their own with five-digit handles,
and a successor takes a **new number** (`INV-00017` → `INV-00035`). Nothing else is known about
any descendant: kadmos's vectors are illustrations, and none of them is an observation of nomos's
terms or specifications (`04_review_1_distinctions_and_facts.md § 1` E11; `06_acceptance.md § 1.3`).
Landed files can never be renamed (D-042), and a descendant "extends, never redefines". So for
every kind a candidate ships from kadmos, one of three things is true and each candidate says
which: **same shape** — the descendants' notes are already valid notes of the kind; **two
shapes** — the kind's spec must admit the landed handle form beside the new form, in the vaults
that have such notes; **different kind** — the descendants keep a local kind and the kadmos kind
is for vaults that start empty. Question Q-B asks the owner which of these he accepts. One point
stays open even for "same shape": whether the descendants' homes are dated, as `SK/config` has
them (not observed in a descendant).
### 2.10 Migration skeleton

| Step | Change | Every consumer still has |
|---|---|---|
| M0 | corrections that are not choices: `SK/config` and `SK/tla-plus` take the D-065 anchor form, drop `anchored_by`, the never-existing `bdd-spec-writer`, and homes kadmos never accepted; `domain_expert` and `domain_modeller` stop naming the lean-excluded skill `agent-communication` | everything as before |
| M1 | kadmos: the repoint decision (2.2) with the two standards; the writing standard (2.4); the kinds, their names and their boundary with `decision`; the identifier rule where a candidate has one; specs, templates, `distribution/` | nothing in devbox-setup reads them yet |
| M2 | devbox-setup: the mechanics skill; `kadmos_note.py` with tests; the Git hook; the deploy-test pin; `vault_auditor`; commands pass `VAULT`; **the skip rule at `/techne-domain-analysis:105` changes** — the vocabulary owner is not skipped when a requirement needs a word that has no entry | legacy files |
| M3 | consumers read the vault first and fall back to the legacy file (the shape `code_reviewer` already has) | either source |
| M4 | the vocabulary owner writes notes; `vocab --legacy` feeds unswitched readers of `domain_model.md` | notes, or the generated legacy view |
| M5 | the product side changes per arrangement (section 3); requirement notes replace `spec.md`; the planner cites acceptance blocks | notes |
| M6 | existing artifacts are carried over one file at a time; old `INV-n` / `FR-n` stay joinable through `former_ids` | notes with old ids joinable |
| M7 | fallbacks and `--legacy` removed; `se_output.schema.json` id pattern tightened; `validate_config.py` forbids the old names | notes only |
| M8 | followers: Codex TOML adapters, the `dot_agy` copy, their deploy tests | the legacy view until here |

Each step can be the last for a while. G9's check — "after every step each consumer still finds
its glossary, invariants and requirement ids" — is met by M3 (fallback), M4 (`--legacy`) and M6
(`former_ids`) in every candidate; what differs per candidate is only what M6 must *judge*
(sections 4–5, "migration").

The files each step changes, in order: `02_planner_detail.md § 11`.

### 2.11 Which cause each base element removes `[R2-F1]`

"Recorded" = an artifact showing the failure exists; "structural" = the structure permits it and
no instance was examined `[G §2]`.

| Element | Cause removed | Status of the cause |
|---|---|---|
| M0 corrections; deploy-test pin | K1 (devbox texts drift from kadmos form) | recorded (stale `SK/config`, `SK/tla-plus`) |
| Kinds for requirement, invariant, concept, domain | K5 (nowhere to put a specification) | recorded (zero notes, no kinds) |
| Commands pass `VAULT` | K13 | recorded (read in the commands) |
| Repoint decision + S9 | K6 (references left on buried notes; on purpose and forgotten look alike) | recorded (CAD-FR-32, the daidalos tests) |
| `anchors: carry / move` | K6, code side | recorded (same) |
| Writing standard | K9 (trailing links, no display text) | recorded (10 piped links in kadmos) |
| No stored mirrors; body links are the relation | K10 (prose and fields disagree) | structural |
| One author role per kind; modeller not skipped | K3, K4, K12 | K4 recorded (three id styles); K3, K12 structural |
| Mint by tool or by name | K7 (double mint, invented ids) | recorded (`TASK-00080`) |
| Word-keyed identifiers (NE, IS, DF, CP only) | K8 (mute counters) | owner statement `[O]` |
| Notes with succession instead of monoliths | K2, K16 | K2 structural; K16 cost read, avoidance inferred |
| Domain notes, `bounded_context` checked, mappings | K15 | recorded as absence |
| Vault audit, health report | K11 (nobody owns consistency over time) | structural |
| Arrangement (section 3) | K14 (relays) | structural, loss never measured |

Three of the heavier mechanisms — the audit, the stored-relation question and the arrangement —
answer structural possibilities, not recorded failures. K0 shows the design without them.

---

## 3. Agent arrangements (independent of the vault form)

The arrangement is reversible at any time (text in devbox-setup) and can be chosen and changed
apart from the vault form `[R2 §3.1b, R2-F26]`. On the lean profile `technical_product_manager`
is excluded by a deliberate setting, so in A1 and A2 the product role is held there by the main
session: **the posture is what lean has in two of the three options**, and whether a skill-held
posture is good enough (flip condition F8) bears on both.

| | **A1 Posture** | **A2 Manager** | **A3 Analyst** |
|---|---|---|---|
| Product judgement (problem, goal and measure, scope, wording of demands and acceptance) | the main session under skill `product-judgement`, both profiles | agent `product_manager` (a thin wrapper over the same skill) on full; the main session on lean | agent `product_analyst` (TPM and `domain_expert` merged), both profiles |
| Independent challenge | a `domain_expert` run started by the main session; the acceptance step shows the owner the challenge record or the words "no challenge run", and `health` counts accepted requirements without one `[R2-F14]` | the same | the `domain_modeller` returns every sentence it cannot formalise; the analyst checks definitions against the domain |
| Vocabulary, invariants, domains, mappings | `domain_modeller`, never skipped when a word is missing | the same | the same, plus the challenge |
| Owner contact | direct, no relay | full: one relay per round through the main session; lean: direct | one relay per round, both profiles |
| Who starts S9 judging runs | the main session judges requirements and goals itself and starts one modeller run | the main session starts one `product_manager` run and one modeller run (lean: as A1) | the main session starts one analyst run and one modeller run |
| Claims on the **main session** (one context) `[R2-F8]` | 9 in both profiles: orchestrates; relays the modeller's stop-list, the expert's verdicts, the auditor's findings; lands questions and answering decisions; starts S9 runs; runs the gate; **holds product judgement; writes requirements and goals; judges S9 for them** | 6 on full (the first six); 9 on lean | 6 in both profiles |
| Claims on `domain_modeller` (a fresh run, no memory) | 5: authors its kinds; weaves term links into other roles' unlanded notes; judges S9 for its kinds; sweeps a domain (from the `vocab` view, not from whole homes); carries M4 and M6 | 5 | 6 (also the challenger) |
| Held by the main session in S1 / in S9 after a change to an ordinary term (k = 8 `[A]`; a hub term has k = 40, `04_review_2_strategy_and_quality.md § 0.2`) | S1: the owner dialogue, 1–2 drafts, 3 relays · S9: 8 judgements | full — S1: 3 relays; S9: 0 judgements, 2 relays · lean: as A1 | S1: 3 relays; S9: 0 judgements, 2 relays |
| Lean profile | identical to full | the wrapper is not deployed; A1 | needs a product agent deployed on lean, against the setting that excludes `technical_product_manager` there `[R2-F26]` — the owner would have to change that setting |
| Files changed | skill; one new command (called `/techne-spec` here — it does not exist today `[E18]`); TPM agent removed with its adapters | skill; TPM renamed and thinned; the new command | about 50: new agent, two removed with Codex adapters, routes in three commands, `related:` lists `[P D3]` |
| Named drawbacks | product judgement loads the main context instead of an isolated one `[P D1, dropped in version 1]`; the holder that must wait for the challenge is the one that wants to proceed | two holders of one judgement between profiles (one text, two contexts); the relay (K14) stays on full | the analyst checks its own framing; the challenger's strength is formalising, not product sense; widest migration |

**Fit with the vault forms.** Every form works with every arrangement; the real ties are few
`[R2 §3.1b]`: in **KN** no writer may type a handle, so `resolve` sits in every writer's path
whatever the arrangement; in **NE** one record note per change set has one author — the main
session writes it from the verdicts the judging runs return `[R1-NE-4]`; in **IS** the root and
the statements of one item need one author role; in **DF** one kind has two author roles divided
by `job`, so the S9 judge is chosen by `job`; in **CP** the modeller must read every passage that
uses its concepts. A3 does not fit the work profile without the owner's change of the lean
setting. The acceptance sets A2 as the default for the three options (`06_acceptance.md § 2.0`);
choosing another changes only the rows above. Authors per kind and hand-offs as planner D tabled
them: `02_planner_detail.md § 10`; the lean-profile walks: `02_planner_detail.md § 13`.

The owner also needs to know what is asked of **him** in every arrangement: product answers;
the S9 verdicts of 2.6 "who is told"; the commit in the vault's repository on a work machine;
and, once, the answer to Q-H.

---
## 4. K0 — the reference row: the smallest thing that could work `[R2-F1]`

Not a sixth candidate: a floor, so that the owner sees what each candidate buys over it.

**What it is.** Section 2.1–2.6 and M0, done by hand, with today's handle rule:
- four kinds: `requirement` (`REQ-NNNNN-<slug>`, home `requirements/`), `invariant`
  (`INV-NNNNN-<slug>`, `invariants/`), `domain` (`DOM-NNN-<slug>`, `domains/`), and the declared
  `term` kind reworked (status, succession, designation fields; `TERM` handle as the
  `vocabulary/` spec declares it; home `vocabulary/<context>/`, which is D-005's own consequence).
  What a requirement serves is a `decision` that records the goal and its measure;
- fields: the handle as the only alias; `bounded_context`; `status`; `change`; `anchors`;
  succession; the stated relations of 2.4; designation fields on a term;
- the writing standard, the repoint decision, the S9 procedure of 2.6.

**What it does not have.** No script, no hook, no auditor, no health report, no record kind, no
derived field. Handles are minted by the writer as "largest + 1" over live homes and retention
roots, as today. Dependents are found by a text search for the basename `[E4]`. The guard is
whoever reviews the commit reading the diff; there is no gate — the skill tells the session to
list unsettled dependents before it says it is done. The reason for a verdict is a line in the
commit message. Arrangement: any; the nearest to today is A2.

**Overrides.** The repoint decision of 2.2; a decision that takes precedence over D-005's
description of the `term` note's fields (D-005 remains the authority for the kind, its home and
its `vocabulary/<context>/` layout). D-015 whole, D-006 untouched. **Lynkeus:** LT only; nothing
unverified is load-bearing. **Descendants:** same shape — daidalos's `INV-00017`, `INV-00035` are
already notes of this form; dated or undated homes is the one point to confirm (2.9).

**What stays exposed, by cause.** K7 — the recorded double mint recurs for every new kind (10
handles a week by hand `[A]`). K8 — a term handle is a number; the word is in the slug only, and
the owner called such counters insufficient `[O]`. K11 and `[R2-F6]` — nobody is told when
unsettled dependents accumulate. `[R2-F7]` — nobody certifies a `reword` label. On the work
profile nothing checks anything. A goal kept as a decision is a standing statement in a record
kind: it changes only by a superseding decision `[R1-KN-3]`.

K0's worked notes are those of `06_acceptance.md § 2`, Вариант 1; its S9 is section 2.6 done
by hand.

---

## 5. The candidates

### 5.1 KN — Kept numbers (K0 made operable)

Lineage: `03_design_space.md § 2`. KN is K0 plus the tooling of 2.7, a tool-held mint, and a
placeholder so that no writer types a handle.

**Referent.** One landed note. The item is the `supersedes` chain; `show` prints "first stated as
`REQ-00012`" and, for a chain ended by a merge, "merged into …" — derived, not stored.

**Identifiers.** As K0. `REQ-00012-refund-window` → `requirements/2026/12/REQ-00012-refund-window.md`
(dated as `SK/config` has it; see 2.9); a link needs only the basename `[E4]`; from an id alone the
file is `**/REQ-00012-*.md`. Every successor is a new handle and a new slug. The domain has a
handle (`DOM-001-billing`) and can be superseded, because notes name it by string `[R1-KN-1]`.

**Writing a link without a handle `[R2-F12]`.** The writer types `[[?account|the account]]`: the
word after `?` is matched exactly against `preferred` and `admitted` of the live entries of the
note's `bounded_context` (no inflection — the writer puts the base word after `?`, any wording
after `|`). `kadmos_note.py resolve <file>` is run by the writing session before it commits; the
Git hook refuses a commit that still contains `[[?`. No entry or two entries → refused; the writer
asks for the entry (a modeller run) instead of guessing; refusals are counted in `health`. A human
in Obsidian types the word and picks the file whose slug carries it `[U]`.

**Cost of a change.** Reword or meaning: 1 note created, 1 buried, a `note_id` and a handle
minted; each dependent's link changes to an unrelated handle, so a repoint cannot be reviewed by
eye — its correctness rests on `guard` `[R2-F13]`.

**S9 record.** As proposed here: the commit that repoints carries one trailer per judged
dependent, `Revalidated: REQ-00012 against TERM-031: holds — <reason>`, and the hook refuses a
body repoint across a non-`reword` edge in a commit without such a trailer. The reason is then
not readable in Obsidian (question Q-J). The acceptance makes a record note in the vault, as
NE's (5.2), a condition of this form: `06_acceptance.md § 1.1`, row KN.

**Overrides.** As K0. Also departs from roadmap item `requirement-and-adr-subtypes` (one
requirement kind with a `kind` field instead of separate FR / NFR subtypes) — a plan to close, not
a decision `[R1-F17]`.

**Lynkeus beyond 2.8.** LN6 with rewrite of a provisional handle at landing is **load-bearing**
and is the one means the owner said comes later `[R2-F11]`. Until then `mint` looks at the default
branch and both retention roots, and the `pre-merge-commit` hook catches two notes with one handle
before the second lands (the unlanded one is renumbered); a fast-forward merge is not covered.

**Descendants.** Same shape; nothing happens to their notes.

**Migration.** `FR-n` → `REQ-NNNNN` with `former_ids`; `INV-n` → `INV-NNNNN` with `former_ids`
(transcription; the slug is the only thing invented).

**Worked notes.** The requirement `requirements/2026/12/REQ-00012-refund-window.md`:
`06_acceptance.md § 2`, Вариант 1. `OQ-007` carries `blocks: ["[[REQ-00012-refund-window]]"]`,
written when the question was filed. The concept entry `vocabulary/billing/TERM-007-account.md`
is the term note of `06 § 2`, Вариант 2, with these differences: `aliases: ["TERM-007"]` in place
of `spec_id`; `distinct_from: ["[[TERM-019-account]]"]`; H1 `# TERM-007: account (billing)`; the
first sentence opens "In billing an account is"; the body links are `[[TERM-011-payer|payer]]`
and `[[TERM-019-account|the account a person signs in with]]`.

*Supersession with the S9 judgement:* `06_acceptance.md § 2`, Вариант 1, «S9 по шагам». Not shown
there: `TERM-031-account` declares `anchors: move` and `TERM-032-refund` `anchors: carry`; the
modeller run also judges `TERM-019`'s `distinct_from`, which holds and is repointed (class R);
`INV-00009-charge-names-one-payer` is a `change: context` successor; had the product role not
been reachable, `REQ-00012` would keep its link to `TERM-007` and a new `OQ-021` would name it in
`blocks`.
**Drawbacks that remain.** The term handle is mute and the owner's remark is answered by tooling
and a slug only. Every change mints. A repoint is unreadable in a diff. An id in a commit message
dies at the next successor. The mint is load-bearing on something that does not exist yet. A goal
is a decision. The reason for a verdict is outside the vault, as
proposed here.
**Reconsider when** `[I]`: one double-minted handle reaches the default branch in a quarter; or
`resolve` refuses more than one link in ten; or `show` is asked for a buried id more often than
for a live one (chains are being walked to read).

### 5.2 NE — Named editions

Lineage: `03_design_space.md § 2`. Split in two scopes because of what the descendants already
hold (2.9).

**Referent.** One edition; the stem is the item. `billing_account_2` is the second edition of the
item `billing_account`. That a later edition is live is learned by one lookup — a listing of
`billing_account_*` — not from the reference itself `[R2-F15]`; the gain over KN is that the
lookup is a file-name pattern and that item and edition are legible in every raw link.

**Identifiers, carrier, paths.** `spec_id` field with a pattern; basename = `spec_id`; no
`aliases`.

| Kind | Grammar | Example → path of the live edition |
|---|---|---|
| `term` (concept entry) | `<domain>_<key>_<n>` | `billing_account_1` → `vocabulary/billing/billing_account_1.md` |
| `domain` | `domain_<key>_<n>` | `domain_billing_1` → `domains/domain_billing_1.md` |
| `goal` | `goal_<key>_<n>` | `goal_fewer-support-contacts_1` → `goals/goal_fewer-support-contacts_1.md` |
| `term-mapping` (declared at first need) | `map_<stem>_<stem>_<n>` | `map_billing_account_identity_account_1` → `mappings/…` |
| `revalidation` (record) | `<date>-<slug>` | `2027-01-14-billing-account-per-contract` → `revalidations/2027/01/…` |
| **NE-n only:** `requirement`, `invariant` | `REQ-<k>_<n>`, `INV-<k>_<n>`; `k` a vault-wide counter per kind, minted once per item | `REQ-12_1` → `requirements/REQ-12_1.md` |
| **NE-w:** `requirement`, `invariant` | as K0 | `REQ-00012-refund-window` |

A buried edition is `graveyard/<yyyy>/<mm>/<same name>` `[E5]`. `<key>` is a mnemonic chosen at
minting and never reissued: if "account" is later forbidden in billing and a different concept
wants the word, it takes another key (`billing_ledger-account`). A rename keeps the stem while the
old word stays admitted, and takes a new stem (a `rename` successor) only when the old word
becomes forbidden. That `vocabulary/billing/` holds only notes whose `bounded_context` is
`billing` is checked by `check`; no per-folder spec file is needed or assumed `[E9; the planner-C
drawback "a spec per domain" is avoided this way]`. Re-domain of a concept is a new item
(`change: move`); of a requirement, a field of the next edition.

**Two scopes, because of 2.9.**
- **NE-w** (word-keyed kinds only): concepts, domains, goals and mappings take names with
  editions; requirements and invariants stay exactly as K0 — the shape daidalos already has.
- **NE-n** (numbered editions too): requirements and invariants become `REQ-12_2`, `INV-3_2`: the
  number is minted once per item, a reword mints nothing, two branches that both write the next
  edition collide on the path. For invariants this is **two shapes or a different kind** in a
  descendant that holds `INV-00017`: version 1's condition "fails if the descendants already
  number these kinds" is observed for invariants `[E11]`.

**Kinds.** `requirement`, `invariant`, `goal`, `domain`, `term` reworked (its `TERM` descriptor
dropped — no note exists in kadmos), `revalidation`; `term-mapping` when first needed. A goal has
`status`, succession, and a body `## Outcome` / `## Measure`.

**Cost of a change.** Reword: 1 created, 1 buried, a `note_id`; no counter (NE-n) or one handle
(NE-w, requirement or invariant only); each dependent changes by one token (`_1` → `_2`), which a
reviewer can check by eye. Relations between items (`distinct_from`, `broader`) name editions, so
a reword of *identity*'s entry repoints *billing*'s `distinct_from` too (class R) — the cost of
having no item-level target `[R1-NE-3]`.

**S9 record.** One `revalidation` note per change set that contains a non-reword change, written
by the main session from the verdicts the judging runs return; body `## Verdicts`, one sentence
per dependent with its reason. `of` and `covers` are record positions. Its completeness is
audited, not asked of Lynkeus yet `[R2-F16]`. About one record per item per year `[A]`. The
status rule of 2.4 (rule 3) does not bind this kind.

**Overrides.** The decision takes precedence over **D-015's identifier clause** for the kinds in
the table (typed identifier in a declared field with a pattern; no alias; basename = identifier);
D-015 remains the authority for every other kind. D-006: untouched (no aliases). D-005: as K0,
plus its handle for `term` is replaced. Roadmap items `requirement-and-adr-subtypes` and
`specification-subtype` are answered differently.

**Lynkeus beyond 2.8.** A pattern whose words may contain `-` `[U]`; basename = `spec_id`; a stem
never reissued across retention roots; a kind without a descriptor (the precedent exists `[E8]`,
that the typed-id role tolerates it for a new kind is `[U]` — planner B's "Lynkeus refusing kinds
whose aliases are not handles", dropped in version 1, is this point). LN6: in NE-n once per
item, a path collision in Git standing in before Lynkeus; in NE-w for every edition of a
requirement or invariant, as K0 (6 handles a week `[A]`).

**Descendants.** NE-w: requirements and invariants same shape; about the descendants' terms
nothing is known (2.9). NE-n: two shapes or a different kind for invariants — observed.

**Migration.** `INV-3` keeps its number in NE-n (`INV-3_1`), goes to `former_ids` in NE-w. Each
concept needs a key — the modeller's choice.

**Worked notes.** NE-w: `06_acceptance.md § 2`, Вариант 2 (the term note
`vocabulary/billing/billing_account_1.md` in full; the requirement as a difference from
Вариант 1). NE-n: the requirement note of `06 § 2`, Вариант 3, which is shown there with dots; in
the spelling of 2.3 it is `requirements/REQ-12_1.md` with `spec_id: "REQ-12_1"` and the links
`[[billing_refund_1|a refund]]`, `[[billing_account_1|the account]]`,
`[[goal_fewer-support-contacts_1|the goal of fewer such contacts]]`.

*Supersession with the S9 judgement:* `06_acceptance.md § 2`, Вариант 2 and Вариант 3, «S9 по
шагам». Not shown there: `billing_account_2` declares `anchors: move` and `billing_refund_2`
`anchors: carry`; the modeller run repoints `identity_account_1`'s `distinct_from` after judging
it; in NE-n the invariant's successor keeps its number (`INV-3_1` → `INV-3_2`,
`change: context`). The record note, in NE-n:

`revalidations/2027/01/2027-01-14-billing-account-per-contract.md`

```markdown
---
note_id: "20270114093000"
created: 2027-01-14
type: note
subtype: revalidation
gov_self_evolvement: false
retention: active
language: en
of: ["[[billing_account_1]]"]
covers: ["[[REQ-12_1]]", "[[INV-3_1]]", "[[identity_account_1]]"]
authorship: agent
run: "contracts/4"
---
```

Its body is the one shown in `06 § 2`, Вариант 2, with the links naming `REQ-12_1`, `INV-3_1` and
`INV-3_2`, and a third sentence for the third entry of `covers`: "The guard between
[[identity_account_1|the sign-in account]] and the billing one holds unchanged."
**Drawbacks that remain.** Every reword edits every dependent, by one token. A numbered file name
is mute in the explorer and has no word completion. A concept's identity is tied to its domain. A
key is not the word (and cannot be, for a Russian term). The record kind grows by about one note
per item per year `[A]`. In NE-n a second identifier shape stands beside the descendants'.
**Reconsider when** `[I]`: more than one `reword` label in five is rejected by a dependent's
author; or the stem lookup is needed for most reads (editions change faster than references are
repointed: more than ten unsettled dependents older than thirty days).

### 5.3 IS — Items and statements (reduced form)

Lineage: `03_design_space.md § 2`. As written it did not survive review
(`04_review_1_distinctions_and_facts.md § 3.3`, `04_review_2_strategy_and_quality.md § 1.4`;
section 11). What can still be offered is this reduced form, **IS′**.

**Referent.** The item, through a root note that makes no claim. A body link names the root
(`[[billing_account|the account]]`) and is never repointed; what was relied on is pinned in the
statement's `as_of` list.

**Identifiers, carrier, homes (one home per kind, `[E14]`).**

| Kind | `spec_id` | Path |
|---|---|---|
| `requirement` (root) | `REQ-12` | `requirements/REQ-12.md` |
| `requirement-statement` | `REQ-12_2` | `requirement_statements/REQ-12_2.md` |
| `term` (concept root) | `billing_account` | `vocabulary/billing/billing_account.md` |
| `concept-definition` | `billing_account_2` | `concept_definitions/billing/billing_account_2.md` |
| `invariant` / `invariant-statement` | `INV-3` / `INV-3_2` | `invariants/…` / `invariant_statements/…` |
| `goal`, `domain`, `term-mapping`, `revalidation` | as NE, single notes with editions | as NE |

**The root.** Title and frontmatter only: `spec_id`, `status: live | retired`, `bounded_context`,
and `stated_by` — a link to the live statement, repointed by the script at each edition (class
R). It holds no sentence, so there is nothing in it to reword. This is the "empty stub" version 1
listed as a failure, and in D-020's words its only live purpose is "to name the latest" — the
analogy with a hot pointer is exact `[R1-IS-5]`. Fallback if the owner refuses the pointer (Q-I):
no `stated_by`; the live statement is the one statement of the stem that is not buried, found by
listing or through the root's backlinks.

**The statement** carries the whole meaning — need, demand, acceptance, reasons — so the unit of
meaning is not divided `[R2-F22]`; but a reader who follows a link lands on a title and needs a
second hop for every link (intrinsic).

**Cost of a change.** Reword: 1 statement created, 1 buried, the root's pointer repointed; **no
dependent is edited** — an `as_of` entry that reaches the live statement through `reword`-only
successors is reported current and left alone `[R2-F20]`. Meaning: one judgement per dependent;
"holds" = the `as_of` entry is repointed. Links to kinds without roots (decisions, goals, domains)
are repointed in bodies exactly as in NE.

**S9 record.** The `as_of` repoint is the trace; the reason goes into a `revalidation` note as in
NE (version 1 left it in the commit). **The doubt is quiet** `[R2-F19]`: from the moment a new
definition lands, every dependent's prose shows the new meaning under a sentence nobody has
re-read; the only signs are `as_of`, `show` and `health`.

**Overrides.** D-015's identifier clause as NE, further (a root's identifier is a bare stem).
**D-020** — the owner must accept `stated_by` as a derived, checked projection, or take the
fallback. **D-065's rationale** ("a handle would resolve silently") — answered by a rule: code
anchors and cross-vault links target statements, never roots, so they keep their drift signal
`[R1-IS-4]`; version 1's Git comparison for root anchors is dropped `[R2-F21]`.

**Lynkeus beyond 2.8.** NE's, plus: exactly one live statement per live root, named by it;
`as_of` covers every root the body links; `as_of` staleness with `change` classes (load-bearing);
body links of statement kinds target roots; links from other vaults do not. The script fills
`as_of` and the pointer until then.

**Descendants.** Two shapes or a different kind for invariants (observed), as NE-n — and every
descendant note would need a root added to enter the form.

**Migration.** Two notes per item: 440 live notes for the product of the rate assumption `[A]`.

**Worked notes.**

`requirements/REQ-12.md`

```markdown
---
note_id: "20261206101400"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
spec_id: "REQ-12"
bounded_context: ["billing"]
status: live
stated_by: "[[REQ-12_1]]"
authorship: agent
run: "refunds/1"
---
# Refund without support
```

`requirement_statements/REQ-12_1.md` — frontmatter `subtype: requirement-statement`,
`spec_id: "REQ-12_1"`, `states: "[[REQ-12]]"`, `kind: functional`, `status: proposed`,
`change: new`, `as_of: ["[[billing_refund_1]]", "[[billing_account_1]]"]`, the succession fields;
H1 `# Refund without support, as first stated`. The body is the requirement note of
`06_acceptance.md § 2`, Вариант 3, with three differences: the two concept links name roots
(`[[billing_refund|a refund]]`, `[[billing_account|the account]]`); `## Why` has no goal
sentence; and a first section carries the need:

```markdown
## Need

A customer who was charged by mistake, or changed their mind soon after paying, wants the money
back without writing to anyone; this serves
[[goal_fewer-support-contacts_1|the goal of fewer support contacts]].
```
`vocabulary/billing/billing_account.md` — frontmatter `subtype: term`, `spec_id: "billing_account"`,
`bounded_context: ["billing"]`, `status: live`, `defined_by: "[[billing_account_1]]"`; body
`# Account (billing)` and nothing else.

`concept_definitions/billing/billing_account_1.md` — frontmatter `subtype: concept-definition`,
`spec_id: "billing_account_1"`, `defines: "[[billing_account]]"`, the designation fields and
`category` as in NE, `distinct_from: ["[[identity_account]]"]` (a root: never stale),
`as_of: ["[[billing_payer_1]]"]`, `change: new`; H1 `# Account (billing), first definition`;
the body is that of the term note of `06 § 2`, Вариант 2, as one paragraph, its links naming
roots (`[[billing_payer|payer]]`, `[[identity_account|the account a person signs in with]]`).

Body links of statements go to roots, except the goal (no root; an edition link, repointed as in
NE), the decision and the question; `as_of` lists one statement per linked root. *Homonym:* two roots,
`billing_account` and `identity_account`, naming each other in `distinct_from` on their
definitions. *Supersession with the S9 judgement:* `billing_account_2` (`meaning`) and
`billing_refund_2` (`reword`) land; each root's pointer moves. No body changes. `REQ-12_1`'s
`as_of` entry for refund is reported current (reword) and left; its entry for account is stale
with class `meaning`; the product role judges "holds" and the entry becomes
`[[billing_account_2]]`. `INV-3_1` does not hold; `INV-3_2` lands with fresh `as_of`. Between the
landing of `billing_account_2` and the judgement, `[[billing_account|the account]]` in the
requirement already leads to the new definition.

**Drawbacks that remain.** Two notes per item. An extra hop on every link. The quiet doubt. A
stored pointer, or nameless roots. The writer must choose root or statement for each link
(statements for `as_of`, code and other vaults; roots in prose). Reaching back from this form is
the costliest: every body link in the vault names a root.
**Reconsider when** `[I]`: `health` shows more than five `as_of` entries stale by `meaning` for
over thirty days (the quiet doubt is real); or more than one link in twenty targets a statement
where the writer meant the item.

### 5.4 DF — Domain folders (reduced form)

Lineage: `03_design_space.md § 2`. Repaired where repair was possible (section 11): **DF′**. Two
findings have no repair inside the candidate (below).

**Referent.** One edition; the stem is the item (as NE).

**Identifiers and paths.** One kind `spec-statement` with a field `job`; one rule: `spec_id` →
`spec/<first part>/<spec_id>.md`.

| `job` | Grammar | Example |
|---|---|---|
| `definition` | `<domain>_<key>_<n>` | `billing_account_1` → `spec/billing/billing_account_1.md` |
| `demand` | `<domain>_req_<key>_<n>` | `billing_req_refund-window_1` |
| `invariant` | `<domain>_inv_<key>_<n>` | `billing_inv_account-payer_1` |
| `mapping` | `<domain>_map_<key>_<n>`, in the translating domain's folder | `billing_map_account-identity_1` |

`req`, `inv`, `map` are reserved keys. Nothing is minted but `note_id`. There is no domain note
(opening a domain is a decision and a directory); moving a statement to another domain is a new
item. A term's rename takes a new stem only when the old word becomes forbidden (as NE) — version
1's "the identifier always shows the current word" is withdrawn: a key is a mnemonic, and for a
Russian term it never was the word `[R1-F19]`.

**Kinds.** `spec-statement`, and `revalidation` as in NE — two new kinds, not one. Required
fields follow `job` by implication (a seen form `[E8]`); body sections by `job` are not seen.

**Cost of a change.** As NE without any counter.

**S9 record.** NE's.

**Overrides — and the two findings without repair.**
- D-015's identifier clause, as NE.
- **D-043** `[R1-DF-1]`: one broad kind whose fields, sections, author role, link targets and
  grammar all follow `job` is the shape D-043 calls debt (it accepts "a larger number of narrower
  subtypes" and names the broad `rule` subtype as the case to split). Separate kinds mean separate
  homes, so "one folder per domain" cannot be kept with them. The owner did not open D-043; DF
  needs it opened.
- **D-007**: a general kind ahead of cases — and against the one case that is known: daidalos
  keeps invariants and scenarios as kinds of their own `[E11, R1-DF-4]`. DF's own version-1
  failure condition is observed.
- It closes more later moves than any other form `[R2-F25]`: once notes land under
  `subtype: spec-statement` in `spec/<domain>/`, the kind cannot be split into typed homes
  (D-042), and a re-cut of domains re-identifies every note that moves.

**Lynkeus beyond 2.8.** NE's pattern points; `job` equals the middle part; an edge constrained by
a property of its target (new; by name in `check` until then); sections by `job`; one definition
per key per folder.

**Descendants.** Different kind: a descendant's `invariant` notes are not `spec-statement` notes
and cannot become them.

**Migration.** Smallest vault setup, but every `FR-n` and `INV-n` needs a key — a judgement.

**Worked notes.** `spec/billing/billing_req_refund-window_1.md` is the requirement note of
`06_acceptance.md § 2`, Вариант 1, with these differences: `subtype: spec-statement`;
`spec_id: "billing_req_refund-window_1"` in place of `aliases`; `job: demand` in place of `kind`;
`former_ids: []`; H1 `# Refund within fourteen days`; the first section is `## Statement`; the
concept links are `[[billing_refund_1|a refund]]` and `[[billing_account_1|the account]]`.
`spec/billing/billing_account_1.md` — frontmatter as NE's term note with `subtype: spec-statement`,
`job: definition`; body as there under `## Statement` and `## Limits`. *Homonym:*
`spec/identity/identity_account_1.md`. *Supersession with the S9 judgement:* as NE, with
`billing_inv_account-payer_1` replaced by `billing_inv_account-payer_2` (same stem; the name is a
topic) and the same record note.

**Drawbacks that remain.** The three under "overrides". Kind-level checks become name and field
checks. A requirement has no number. `term` and `vocabulary/` (D-005) stay declared and unused.
**Reconsider when:** already — its failure condition is observed (`06_acceptance.md § 1.1`).

### 5.5 CP — Capability passages (reduced form)

Lineage: `03_design_space.md § 2`; the passage form as planner B wrote it:
`git show 6800482:"research_notes/Kadmos spec design/02_planner_B_prose_first.md"` lines 939–1142.
After the repairs (section 11) what is left of CP, **CP′**, is **a different unit for
requirements only**; concepts, goals, domains and the record are NE-w's, invariants K0's.

**Referent.** A paragraph of an edition: `billing_spec_refunds_1#^req-1`. The item is the key for
as long as successive editions of the passage carry it.

**Identifiers and paths.** `passage`: `<domain>_spec_<key>_<n>` → `specification/<domain>/…md`.
A demand: `#^req-<k>`; its acceptance cases: `#^ac-<k>-<m>`. `k` is issued by
`kadmos_note.py key` from the union of every edition of the passage, live and buried; a reword
keeps the key; a change of meaning retires it and takes the next; a retired key is never reissued;
a split or merge is declared in the successor as `replaced: ["req-1 > req-4"]`. Bound: seven
demands and about eighty lines.

**Cost of a change.** Any edition of a passage makes every link into it name a no-longer-live
note. The script compares the paragraph under each cited key in both editions, byte for byte:
*identical* → repointed mechanically (notes) or reported current (code); *different* → reword or
meaning by the author's label, certified as in 2.6; *absent* → judged. Bytes, not meaning — the
comparison cannot tell a reword from a change `[R2-F7]`.

**S9 record.** NE's record note. One undecided link marks the whole passage in every report.

**Overrides.** D-015's identifier clause as NE, and further: a statement's identifier includes a
block anchor. Roadmap items answered differently (there is no requirement kind).

**The blocking finding `[R2-F27]`.** A passage is not a short note; a demand in it has no status
of its own (in the worked note the settled `^req-2` reads `proposed` because `^req-1` waits on a
question); G4 asks that "a reader of one requirement note sees one checkable demand". The owner
asked for specifications "в формате коротких заметок" `[O]`. Only he can lift this (Q-E).

**Lynkeus beyond 2.8.** NE-w's points; a link to a key absent from its target fails; paragraph
comparison across editions (load-bearing; the script does it meanwhile); `#^key` resolution from
`kadmos://` links (in the standard and the vectors `[E5, E6]`; implementation unread).

**Descendants.** Nothing is known. kadmos's vectors show the same idea in the handle shape —
`SPEC-00003-store.md#^put-is-idempotent`, under the illustrative vault `oikos`, which is not a
descendant (`04_review_1_distinctions_and_facts.md § 1` E11).

**Migration.** The `FR-n` list is regrouped by capability — a judgement, not a transcription.

**Worked note.**

`specification/billing/billing_spec_refunds_1.md`

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: passage
gov_self_evolvement: false
retention: active
language: en
spec_id: "billing_spec_refunds_1"
bounded_context: ["billing"]
status: proposed
change: new
replaced: []
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
# Refunds

A customer who was charged by mistake, or changed their mind soon after paying, gets the money
back without writing to anyone. This passage says when a refund is due and where it goes; how a
charge is made is told in [[billing_spec_charging_1|the passage on charging]].

When a customer asks for [[billing_refund_1|a refund]] within fourteen days of a charge on a
monthly plan, the system SHALL return the full charge without a support agent taking part. ^req-1

[[billing_refund_1|A refund]] SHALL go to [[billing_account_1|the account]] that was charged,
never to a destination the customer picks. ^req-2

## Met when

Given a charge made on 1 March, when the customer asks for a refund on 15 March, then the full
charge is returned. ^ac-1-1

Given the same charge, when the customer asks on 16 March, then the request is refused and the
reason is shown. ^ac-1-2

Given a refund for a charge on account A, then the amount appears in A's history as a refund and
nowhere else. ^ac-2-1

## Why

The destination is fixed because
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
The window serves [[goal_fewer-support-contacts_1|the goal of fewer support contacts]]. The first
demand covers monthly plans; annual plans are the subject of
[[OQ-007-refund-window-for-annual-plans|the question of their window]].
```

The term note is NE-w's `vocabulary/billing/billing_account_1.md` (`06_acceptance.md § 2`,
Вариант 2); the invariant is K0's
`INV-00003-account-has-one-payer`. Each anchored paragraph links its own terms; `^ac-1-*` belong to
`^req-1`. *Supersession
with the S9 judgement:* `billing_account_2` (`meaning`) and `billing_refund_2` (`reword`) land. In
the passage the three term links are stale; the two refund links are repointed (reword); the
account link stands in `^req-2`, the product role judges that it holds, repoints it, and the
record note says so. Had `^req-1` itself changed meaning, `billing_spec_refunds_2` would carry
`^req-3` with `replaced: ["req-1 > req-3"]`; a test anchored on `…_1.md#^ac-1-1` would be reported
"to move", one on `#^ac-2-1` "current".

**Drawbacks that remain.** The blocking finding. Every edition touches every inbound note link.
A passage is one file for up to seven demands, so parallel work on a capability always conflicts.
`^req-3` means nothing outside its passage. A one-word reword re-lands eighty lines.
**Reconsider when** `[I]`: a passage exceeds seven demands; or a second edition of one passage
lands in the same week more than once a month (contention).

---
## 6. The scenarios, walked

Fixture: the notes of `06_acceptance.md § 2` — domain *billing*; the refund demand rests on
`D-012`, has `OQ-007` on its scope, uses *refund* and *account*; *identity* has its own *account*.
"k" = live notes linking the changed note; "= X" in a cell: as column X. Sessions are counted for
the arrangement the planners carried with each form — A2 for K0, KN, IS′, CP′; A1 for NE, DF′; the
acceptance default is A2 for every form (`06 § 2.0`), under which the S1 and S6 cells of NE and
DF′ read as KN's. S9 is walked once, in 2.6.

| | K0 | KN | NE | IS′ | DF′ | CP′ |
|---|---|---|---|---|---|---|
| **S1** new demand, new words | The product role drafts; a modeller run writes two term notes with hand-minted handles; the product role writes the requirement with those handles copied from a listing; a `D` for the goal; `OQ-007` filed with `blocks`. Main + 2–3 runs. To answer "what must it do, why, what is open, what do the words mean": 1 note + 4 loads, each found by basename | = K0, but the writer types `[[?account\|the account]]` and `resolve` writes the handle; `mint` issues handles; the hook refuses leftovers | The main session (A1) drafts with the owner; a modeller run writes `billing_refund_1`, `billing_account_1`; an expert run challenges; the acceptance step shows its record. Main + 2. 1 note + 4 loads, paths by rule | Root and statement for the requirement, root and definition for each concept, a goal, the question: 8 notes. 1 statement + up to 7 loads in two hops, or one `show` | = NE with one kind and one folder; the modeller returns the sentences it cannot formalise. Main + 2 | One passage holds both demands; two term notes. 1 passage + 2 loads. `^req-2` reads `proposed` with `^req-1` |
| **S2** reword, then meaning | Reword: new handle, the 2 dependents `[A]` repointed by hand, reason "reword" in the commit. Meaning: new handle, 2 judgements, commit lines. A reader of an old link reaches the buried note and walks `superseded_by` | Same, with `guard`, `gate` and trailers (as proposed; the acceptance condition is a record note, `06 § 1.1`); `show REQ-00012` prints the chain | `REQ-12_2` (`reword`): 2 one-token repoints. `REQ-12_3` (`meaning`): 2 judgements, one record note. NE-w: as KN for this note | `REQ-12_2`, `_3`: the root pointer moves; no dependent body changes; `as_of` entries of dependents: left on reword, judged on meaning | = NE (`billing_req_refund-window_2`, `_3`) | `…refunds_2`, key kept; all inbound links to the passage repointed mechanically. Meaning: `^req-1` retired, `^req-3`, `replaced`; links to `^req-1` judged |
| **S3** homonym; rename; redefinition | Two handles in two folders. Rename and redefinition are both a new handle, told apart by `change`; display-text gap handled by reading | Same; `vocab` shows both entries; `check` reports a forbidden word | Two stems. Rename keeps the stem while the old word is admitted; forbidden → new stem `billing_ledger-account_1`; the old key is never reissued. Redefinition → `_2`, `meaning`, record note | Two roots; a rename or redefinition is a new definition; no dependent body changes; the root's title is frozen with the old word (it can only be retired) | = NE, in two folders | = NE |
| **S4** split while a test points at the original | Two new handles (`split`, each with `anchors: move`); the test's anchor resolves `stale`; a developer reads the two successors to choose | Same; the report lists the anchor as "to move" with both candidates | `REQ-12_4` keeps the subject, a new `REQ-13_1` takes the rest; anchor "to move", two candidates | The root keeps the part whose need stays; a new root for the other; the anchor names a statement and is "to move" | Two new stems; "to move" | `^req-1` → `^req-3`, `^req-4` with `replaced`; anchor "to move", two candidates |
| **S5** two branches, a demand and a term each | Both mint `REQ-00013` and `TERM-033` with different slugs: the merge is clean and the duplicate handles are found only if someone looks (the recorded defect) | The `pre-merge-commit` hook finds two notes with one handle; the unlanded pair is renumbered before landing; a fast-forward is not covered | Terms: different keys merge, equal keys collide on the path (a Git conflict). Requirements: NE-n collides on `REQ-13_1.md`; NE-w as KN | = NE-n; a root and its statement collide together | Names: merge or collide on the path; nothing is minted | Two branches editing one passage both create `…_2.md`: conflict; the script reissues one branch's keys before landing |
| **S6** S1 on a lean machine | The main session holds the product role by the skill; modeller and expert runs as on full; the owner commits in the vault's repository; nothing checks | Same, with `resolve`, `check`, and the Git hook in the vault's repository if it can be installed (F5) | Identical to full (A1) | = KN (A2 on lean is A1) | = NE | = KN |
| **S7** an id from a commit message | `REQ-00012` → `**/REQ-00012-*.md`; if it lies under `graveyard/`, follow `superseded_by` | `show REQ-00012` | `REQ-12_1` → `requirements/REQ-12_1.md`, else `graveyard/*/*/REQ-12_1.md`; live edition: `requirements/REQ-12_*.md` | `REQ-12` → the root, then its pointer; `REQ-12_1` as NE | = NE, one folder | `…refunds_1#^req-1` → the file, then the paragraph; if not live, list `…refunds_*`, look for the key, else read `replaced` |
| **S8** carry over one `domain_model.md` | Glossary rows → term notes; `INV-n` → `INV-NNNNN` with `former_ids`; the state machine stays where it is (no kind). Consumers: fallback at M3, no generated view — unswitched readers keep the old file, which is now a second source until M7 | Same, with `vocab --legacy` generated from the notes, so the old file is retired at M4 | Each concept gets a key (the modeller's choice); `INV-3` → `INV-3_1` (NE-n) or handle + `former_ids` (NE-w); `--legacy` | = NE, plus a root per item | Every row and every `INV-n` gets a key; `--legacy` filters the folder by `job` | Glossary as NE; `INV-n` as K0; `FR-n` regrouped into passages by judgement |

---

## 7. What stands after repair

→ `06_acceptance.md § 1.1` (the verdicts, with their conditions).

---
## 8. Comparison

Observations; no grade. Columns KN, NE-w and NE-n of 8.1 and 8.3: `06_acceptance.md § 3`,
columns 1–3; "NE" in a cell below refers to them. Every column includes the base of section 2
except where K0 says "by hand".

### 8.1 Against the characteristics
|  | K0 | IS′ | DF′ | CP′ |

| --- | --- | --- | --- | --- |
| **C1 Reading coherence** | A note is whole; a raw link shows a number and a slug | The statement is whole; every link lands on a title and needs a second hop | As NE; the name also shows the `job` | The capability reads as one text; a demand has no page |
| **C2 Continuity of reference** | Old handle resolves to the buried note `[E4]`; item and "changed since" by walking the chain by hand | A body reference always shows the current statement; "what was relied on" only in `as_of`; code and other vaults target statements | As NE; a split or re-domain ends the stem | The key survives a reword and ends with the meaning; nothing outside the passage |
| **C3 Identifier fitness** | Existing form; hand mint; counters on all kinds, terms included | As NE-n, plus bare stems for roots | Keys only; no number for requirement or invariant, which the owner said may be justified `[O]` | Keys for passages; local keys issued by script |
| **C4 Cost and trace of a change** (reword, k dependents) | 1 + 1, a handle; k repoints to an unrelated handle; trace `change` | 1 + 1 + pointer; **0 dependent edits** | As NE-n | 1 + 1; every inbound note link, mechanical for unchanged keys |
| — a meaning change adds | k judgements, commit lines | k judgements, `as_of` repoints, one record note | = NE | judgements for links to changed keys only; one record note |
| **C5 Vocabulary power** | Homonyms by folder and handle; mapping as fields; loss only in prose | Concept root is a stable target; a rename touches no dependent | Glossary is a filter of one folder; no note for the domain itself | As NE |
| **C6 Conformance** — clauses overridden | D-062 point 3 and D-064 clause 3 (2.2); D-005's field description | NE's, plus a reading of D-020 the owner must accept | NE's, plus **D-043, not opened by the owner**, and D-007 against a known case | NE-w's, plus block-anchored identifiers |
| **C7 Demand on Lynkeus** | LT only; the rest by hand | NE's plus three `as_of` rules and the pointer rule, load-bearing | NE's plus an edge constrained by a target's property | NE-w's plus paragraph comparison, load-bearing |
| **C8 Economy** | 3 new kinds + `term` reworked; no script, no agent | 7 new kinds + `term` + record; script with pointer and `as_of` fill | 2 new kinds; script; hook; auditor | 3 new kinds + `term` + record (invariant as K0); script with key issue, bulk repoint, comparison |
| **C9 Ownership and lean** | By arrangement (section 3); no owner of consistency | By arrangement; root and statement one author | One role per `job`, not per kind | By arrangement; the modeller reads every passage |
| **C10 Migration** | Transcription; no generated legacy view, so the old file lives until M7 | Two notes per item | A key per item | Regrouping `FR-n` by capability is a judgement |
| **C11 Assumption load** | None beyond the descendants' dated-or-undated homes | NE's, plus writers choosing root or statement, and D-020 | NE's, plus sections by `job`; the descendants (refuted for invariants) | NE's, plus the bound holding and one passage reading better than several notes |
| **C12 Coherence** | Each part works alone; nothing connects them | Stable link ⇒ reliance moves to `as_of` ⇒ pointer ⇒ quiet doubt | One kind ⇒ one home ⇒ folder = domain ⇒ kind-level checks by name | Key continuity carries identity, trace and S9 scope; fails together if keys drift |
| **C13 Running cost** (S1 with the default arrangement) | main + 2–3 runs; 1 + 4 loads | main + 2–3; 1 + up to 7 | main + 2; 1 + 4 | main + 2–3; 1 + 2 |
| **Notes per live item** | 1 | 2 | 1 | under 1 for requirements |

### 8.2 Against the goals (reached / partly / traded)

The reviser's judgement of each form against `01_goals.md § 3`; not a verdict.
| Goal | K0 | KN | NE | IS′ | DF′ | CP′ |

|---|---|---|---|---|---|---|
| G1 short notes, woven links | reached; kept only by the reviewer | reached | reached | partly — a link lands on a title | reached | **traded** — not short |
| G2 one referent through change | partly — chain walked by hand | reached through `show` | reached — stem and one listing | partly — current statement always; "changed since" only in `as_of`, quietly | reached, except across a split or re-domain | reached per key, by script |
| G3 identifiers fitted to the kind | partly — hand mint; counters on terms | partly — counters on terms | reached for word-keyed kinds; n: reached; w: as KN for numbered kinds | reached | partly — no number where the owner allowed one | partly — writer-facing local keys |
| G4 the requirement note | reached; links verified only as resolving | reached | reached | reached, in two notes | reached | **traded** — several demands, one status |
| G5 glossary and ontology | partly — mapping loss has no carrier | partly — same | reached | reached | partly — no carrier for the domain itself | reached |
| G6 evolution | partly — trace yes, cost highest per change | reached at that cost | reached | reached; cheapest reword | reached | partly — every edition repoints all inbound links |
| G7 agents | partly — no owner of consistency | reached (by arrangement) | reached | reached | partly — per `job` | reached |
| G8 what Lynkeus validates | partly — until Lynkeus runs, every rule rests on the reviewer | reached; one unverified load-bearing rule | reached | reached; most new rules | partly — one rule Lynkeus is not seen to have | partly — the comparison is of bytes |
| G9 migration | reached with a second source until M7 | reached | reached | reached | reached | reached, with one judgement step |
| G10 what requirements serve | partly — a goal is a decision | partly — same | reached — goal kind | reached | partly — a goal is a decision | reached |

### 8.3 Cost per week under review 2's rate assumption `[A]`

Assumption: `04_review_2_strategy_and_quality.md § 0.2`.
| Per week `[A]` | K0 | IS′ | DF′ | CP′ |

| --- | --- | --- | --- | --- |
| Notes created / buried | 10 / 10 | 10 / 10 (+10 pointer repoints) | 10 / 10 | about 8 / 8 after batching |
| Identifiers minted beyond `note_id` | 10 handles, by hand | under 1 counter | 0 | 1 handle; local keys |
| Edits in landed dependents | 44 link targets, to unrelated handles | 0 in bodies; up to 14 `as_of` entries | 44 one-token | about 80 link targets (every inbound link of each new passage, plus the term links) |
| Judgements | 14 | 14 | 14 | 14, located by key |
| Where the reason is | commit message | up to 4 | up to 4 | up to 4 |
| Code edits in the product repository | 5; the other 6 anchors are true and stay, which a developer learns by reading the successor's `anchors` | 5; 6 reported | 5; 6 reported | 5; the rest reported |
| Decisions minted for answered owner questions | one `D` per answered question that blocks a note `[E10]` — the same in every candidate (K0, IS′, DF′, CP′ and the three options alike) |  |  |  |
| Live notes for this product | 220 | 440 | 220 | about 125 |

What holds under any rate: `06_acceptance.md § 3`, the note under the table. Beyond it `[I]`:
IS′ is the one form that edits no landed dependent per reword; code pays the same in every form
once a reword is reported as current instead of edited; and with ten burials a week `[A]` the
graveyard passes the live set in about five months in every form.

---
## 9. Order of commitment, what could flip, and what to ask

### 9.1 Order of commitment (review 2's proposal, corrected)

→ `06_acceptance.md § 4`.
### 9.2 What could flip a comparison, and the cheapest test

| # | Condition | Affects | Cheapest test |
|---|---|---|---|
| F1 | Lynkeus cannot mint at landing and rewrite the provisional handle | KN (every kind); NE-w (requirement, invariant) | ask for the landing contract; meanwhile count duplicate handles in Git history |
| F2 | Lynkeus cannot check "a body diff touches link targets only, within the closure" | all — a loss of enforcement, the hook remains | a short script over one repointed note's diff |
| F3 | Obsidian does not offer a note when a word inside its file name is typed; or, for the spelling with dots (`06_acceptance.md § 2.0`), does not resolve a link to a file name with dots `[R1-F18]` | NE, IS′, DF′, CP′ (no aliases); KN (slug); the dot: spelling Б only | a scratch vault with six files (`06 § 4`, step 1) |
| F4 | Links in frontmatter properties do not show in backlinks; a link to a note under `graveyard/` is not visibly different | all (`blocks`, `distinct_from`); IS′ most (`as_of`, the pointer) | the same vault |
| F5 | A Git hook cannot be relied on in the vault's repository on the work profile (not a repository, hooks path overridden, fast-forward merges) | all but K0; fallback: a single landing role that alone writes into the vault, at the cost of a run and a hand-off per batch | one commit and one merge on a work machine |
| F6 | Rewords are far more frequent than meaning changes, or the reverse | frequent rewords: IS′ pays nothing per dependent, the others k edits; frequent meaning changes: IS′'s second note buys nothing | count both in one project's `spec.md` / `domain_model.md` history |
| F7 | The descendants must share kadmos's kinds and identifier shape (Q-B) — known for daidalos's invariants and scenarios only `[E11]` | NE-n, IS′, DF′ (invariants); NE-w only if a descendant is found to hold term notes — nothing is known (`06 § 1.3`); KN and K0 not | the owner confirms one id per kind per descendant and answers Q-B |
| F8 | The main session under a skill writes weaker requirements than a dedicated agent | A1; the lean profile under A2 | one S1 each way on the same owner input |
| F9 | A merged analyst loses what an independent expert finds | A3 | the same input through A1 and A3 |
| F10 | Domains are re-cut often | DF′, CP′ (every note); NE, IS′ (concepts) | ask the owner |
| F11 | Writers pick the statement where they meant the item | IS′ | twenty generated notes, links classified by hand |
| F12 | Authors label meaning changes as rewords | all (2.6 certification is the only defence); CP′ most | the rejected-label share in `health` after the trial |
| F13 | The owner answers Q-A with level (c) | every candidate's rename drops to one edit; nothing falls | Q-A |
| F14 | kadmos decides CAD-FR-20 against external vaults | the work-profile path of every candidate | kadmos's own decision |

Unknown and not testable here: what Lynkeus does with any rule marked new; whether a session
answers better from one long note or several short ones.

Flip conditions of the planners and of the synthesis that this table does not carry:
`03_design_space.md § 8`.

### 9.3 Questions for the owner (those that still separate what stands)

The questions put to the owner are В1–В6 in `06_acceptance.md § 5`. This table keeps the ids
cited elsewhere: in full where `06 § 5` does not ask the question itself, as a pointer where it
does.

| # | Question | What the answer decides |
|---|---|---|
| **Q-A** | Under your ruling, which frontmatter of a landed specification note may change after landing: (a) only the lifecycle fields and link targets — assumed here; (b) also added links and text that keep books, such as a verdict mark or a late "anchors kept" note; (c) also fields that state content, such as the preferred and forbidden words of a glossary entry? | (a): nothing changes. (b): the verdict could sit on the dependent in KN. (c): a rename costs one edit everywhere |
| **Q-B** | → В2, `06_acceptance.md § 5` | |
| **Q-C** | → В1, `06_acceptance.md § 5` | |
| **Q-D** | Should a link to "the refund requirement" stay on the wording that was read and become visibly outdated when it changes, or follow the requirement to whatever it says now, with what was relied on kept in a field? | "follow": IS′ is wanted (then Q-I). "stay": IS′ is not |
| **Q-E** | Is "one demand, one short note" a requirement of yours, or is a capability told as one bounded text of up to seven demands acceptable? | lifts or keeps the block on CP′ |
| **Q-F** | May D-043 be opened so that one kind holds definitions, demands and invariants in one folder per domain? | DF′ is possible only if yes |
| **Q-G** | → В3, `06_acceptance.md § 5` | |
| **Q-H** | → В5, `06_acceptance.md § 5` | |
| **Q-I** | (only if Q-D is "follow") Is a link "the current statement of this item", written by a script and checked, acceptable under D-020? | IS′ with a pointer, or with nameless roots |
| **Q-J** | → В4, `06_acceptance.md § 5` (its second consequence: where the reason of a verdict lives in KN) | |

---

## 11. Disposition of every review finding

**R** accepted and repaired · **D** accepted, not repairable inside the candidate: stays as a
named drawback · **P** accepted in part · **X** rejected, with reason. "Where": the place in this
file (or in `06_acceptance.md`) that carries the repaired text or the drawback. A finding marked
`*` still binds and keeps its own text in the review file; the text of the others is in history
(the command is in each review file's header).

### 11.1 Review 1

| Finding | Disp. | Where |
|---|---|---|
| R1-F1* D-006 characters | R | 2.3: a declared field with a pattern, no `aliases`; KN labels dropped. The separators `_` and `-` are the reviser's choice, not D-006's: `06 § 2.0` |
| R1-F2 "extends" D-062 | R | 2.2 |
| R1-F3 two readings of § 7 | R | 2.1; Q-A |
| R1-F4 pin on buried text | R | 2.6, verdict table |
| R1-F5 per-kind permission | R | 2.2 |
| R1-F6 "found" rule | R | 2.4 positions; 2.6 "Found" |
| R1-F7 status sentence in a body | R | 2.4 rule 3 |
| R1-F8 "answer note" | R | 5.4 "S9 record"; 2.6 "undecided"; 8.3 row "Decisions minted" |
| R1-F9 display text added by repoint | R | 2.1 |
| R1-F10* label aliases | R; D for KN | 2.3; 5.1 "Drawbacks that remain" |
| R1-F11 mirrors and D-020 | R | 2.4; Q-I |
| R1-F12* display text vs restating | P | 2.4 rule 4 proposes the sentence; the sentence itself is kadmos's to decide |
| R1-F13 `correction`; `checked` | R | 2.5 |
| R1-F14* working record; external vault | R; D | 2.6, 2.7, F14: the external vault awaits CAD-FR-20; the working record has a temporary home (`06 § 1.3`) and awaits CAD-FR-34 for its kind |
| R1-F15 roles and runs | R | (a) 2.7 "Vault audit"; (b) 2.6, section 3; (c) 2.10 M2; (d) 5.4 kind name |
| R1-F16* descendants partly known | R | 2.9; "Descendants" in sections 4–5 |
| R1-F17 unsupported statements | R | 2.8 column "Seen"; "Overrides" in sections 4 and 5.1; 5.2 "Identifiers, carrier, paths" |
| R1-F18* `~` and `.` | R for `~`; re-opened for `.` | 2.3: `~` is not used. The dot returned with spelling Б: `06 § 2.0`; F3 |
| R1-F19 Russian terms | R | 2.3; 5.4 "Identifiers and paths" |
| R1-F20* kind named `term` | P | 2.5: named as a decision frozen by the first note; not decided here, since D-005 and `kadmos-links` use the name. `06 § 4`, step 4 |
| R1-KN-1 domain note | R | 2.3 `bounded_context`; 5.1 "Identifiers" |
| R1-KN-2 `lineage` | R | 5.1 "Referent" |
| R1-KN-3 goal as decision | D | section 4 "What stays exposed"; 5.1 "Drawbacks that remain"; 8.2 row G10 |
| R1-NE-1 stem reuse | R | 2.3 |
| R1-NE-2 | R | as R1-F1; 5.2 "Lynkeus beyond 2.8" |
| R1-NE-3 item relations on editions | P | `bounded_context` is uniform and checked (2.3); edition-named relations stay as a counted cost (5.2 "Cost of a change") |
| R1-NE-4 record note | R | section 3 "Fit"; 5.2 "S9 record" |
| R1-IS-1 shared homes | R | 5.3 table |
| R1-IS-2* root as statement | D | 5.3 "The root" |
| R1-IS-3 "no body touched" | R | 5.3 "Cost of a change" |
| R1-IS-4 silent target | R | 5.3 "Overrides" |
| R1-IS-5* pointer and D-020 | D | 5.3 "The root"; Q-I |
| R1-IS-6 root aliases | R | 5.3 "The root" |
| R1-DF-1* broad kind, D-043 | D | 5.4 "Overrides"; Q-F |
| R1-DF-2 open question as record | R | 5.4 "S9 record" |
| R1-DF-3 names as claims | R | 5.4 "Identifiers and paths" |
| R1-DF-4* failure condition observed | D | 5.4 "Overrides" |
| R1-DF-5* no carrier for a domain | D | 8.2 row G5 |
| R1-CP-1 term links always judged | R | 5.5: invariants are K0's notes; a term note is its definition |
| R1-CP-2 failure condition observed | R | the same |
| R1-CP-3 acceptance untied | R | 5.5 "Identifiers and paths" |
| R1-CP-4 goals in the domain note | R | 5.5: goals are NE-w's notes |
| R1 § 4 item 3: kind × author, working record | R | section 3; 2.7 |
| R1 § 4 item 6: S8 per candidate; S6 external vault | R | section 6 row S8; 2.6 |
| R1 § 4 item 7: a row per goal | R | 8.2 |
| R1 § 5: four drawbacks lost in synthesis | R | T13 → 2.3; Lynkeus refusing non-handle aliases → 5.2 "Lynkeus beyond 2.8"; product judgement loads the main context → section 3, A1; a spec per domain → 5.2 "Identifiers, carrier, paths" (a script check, no nested spec) |

### 11.2 Review 2

| Finding | Disp. | Where |
|---|---|---|
| R2-F1 no smaller alternative | R | section 4; 2.11; the K0 columns of sections 6 and 8 |
| R2-F2* the script | R | 2.7 |
| R2-F3* landing and the gate | R; P | "Words"; 2.6 "Landing and the gate". The Git hook is the first form to test, not an established fact (F5) |
| R2-F4 anchor after a reword | R; X for one premise | 2.5 `anchors`; 2.6 "Code". Rejected: "the anchor's path has simply stopped existing" — a `kadmos://` address has no retention root and resolves `stale` after burial `[E5]` |
| R2-F5 frontmatter premise | R | 2.1; Q-A |
| R2-F6 no signal | R | 2.7 "The health report"; "Reconsider when" in 5.1–5.5 |
| R2-F7 self-certified reword | R | 2.6 "Reword shortcut"; Q-H |
| R2-F8* holders promised several times | R | section 3; 2.6 "Who is told" |
| R2-F9 mirror fields | R | 2.4 |
| R2-F10 three display forms | R | 2.4 rule 2 |
| R2-F11* KN's mint | D | 5.1 "Lynkeus beyond 2.8"; F1 |
| R2-F12 placeholder | R | 5.1 "Writing a link without a handle" |
| R2-F13* unreadable repoint | D | 5.1 "Cost of a change" |
| R2-F14* challenge enforced by the challenged | R; D | section 3, row "Independent challenge": the fact is shown and counted; that one holder enforces it stays |
| R2-F15 the lookup | R | 5.2 "Referent" |
| R2-F16 record coverage rule | R | 5.2 "S9 record" |
| R2-F17* grammar as a one-way door | R here; a condition of NE-w | the spelling of 2.3 uses neither `~` nor `.`; spelling Б does: `06 § 1.1` row NE-w, `06 § 4` step 1 |
| R2-F18* root prose | D | as R1-IS-2 |
| R2-F19* quiet default | D | 5.3 "S9 record", "Reconsider when" |
| R2-F20 reword cost in IS | R | 5.3 "Cost of a change"; F6 |
| R2-F21 Git comparison | R | 5.3 "Overrides" |
| R2-F22 divided unit of meaning | R; D | 5.3 "The statement": it carries the whole meaning; the extra hop stays; Q-D |
| R2-F23 open question as verdict record | R | 5.4 "S9 record", "Kinds" |
| R2-F24 invariant names | R | 5.4 "Identifiers and paths" |
| R2-F25* doors closed by DF | D | 5.4 "Overrides" |
| R2-F26* arrangement attached to DF | R | section 3, with its row "Lean profile" |
| R2-F27* CP against short notes and G4 | D | 5.5 "The blocking finding"; Q-E. The suggested generated capability view is not adopted: it is a mechanism for other candidates, untried |
| R2-F28* code work per edition | R; D | 5.5 "Cost of a change": the code half is removed by the reported states; note links are intrinsic |
| R2-F29* writer-kept keys | R; D | 5.5 "Identifiers and paths": script-issued keys; contention is intrinsic |
| R2-F30 paragraph without links | R | 5.5 worked note |
| R2 § 3.1(b) arrangement belongs to no form | R | section 3 |
| R2 § 3.2 "CP is dominated on cost of change wherever code anchors exist" | X in part | After R2-F4's own repair, code edits are equal across forms (8.3); CP′ remains costlier on note links and contention. The block on CP is R2-F27, not cost |
| R2 § 3.2 IS dominated in option value by NE | P | Accepted with the caveat review 2 itself gives: that a root can be added later at a reserved stem is unverified (section 12). `06 § 1.3` |
| R2 § 4 order of commitment | P | corrected here and again at acceptance; the current order is `06 § 4` |

---

## 12. Unverified, tentative, not done

**Unverified.** → `06_acceptance.md § 6`. Not in that list: that a root can be added later at a
stem NE leaves unused (`03_design_space.md § 3`), unverified against kadmos's reading of D-042 and
against Obsidian's link resolution.

**Tentative.** The separators `_` and `-` and the field name `spec_id` are my choice of spelling
and carrier; the precedent for the carrier is real `[E8]`, the spelling is not tested, and D-006
does not require it (`06_acceptance.md § 2.0`). `anchors: carry | move` on the successor is my
replacement for two removed fields. The reduced forms IS′, DF′ and CP′ are my reductions after
review; their planners might cut differently. NE-w / NE-n is my split. The "reconsider when"
numbers are proposals. Baseline frontmatter fields in the worked notes are copied from the
planners' specimens and were not checked field by field against `.vault-spec.txtpb`; the notes
were checked against this file's own rules and against D-006.

**Not done.** I did not re-read the repositories behind `E1`–`E18`, except three points: the
`requirement_id` pattern in `requests/.vault-spec.txtpb`, the typed-id role in the root spec, and
D-006's contract. No trial, no measurement. I did not re-read the text of E.23 and A.7 for this
revision. No ranking and no recommendation, by instruction; "reached / partly / traded" in 8.2 is
my judgement.

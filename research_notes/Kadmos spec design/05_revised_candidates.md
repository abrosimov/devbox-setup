# Revised candidates for the specification in a kadmos vault (stage 3b: one revision after review)

Revises `03_consolidated_candidates.md` (kept untouched as the record) against
`04_review_1_distinctions_and_facts.md` (findings `R1-…`, facts `E1`–`E18`) and
`04_review_2_strategy_and_quality.md` (findings `R2-…`). Stands on `00_owner_brief.md` (§7 binding)
and `01_goals.md` (goals G1–G10, causes K1–K16, tensions T1–T13, scenarios S1–S9, characteristics
C1–C13 — none changed here). Self-contained: the shared base is stated once (section 2), the agent
arrangements once (section 3), then the reference row K0 and each candidate as what is specific to
it. Nothing is ranked or recommended.

**Marks.** `[E n]` a fact review 1 established by reading the repository (its section 1 gives the
path) · `[R1-…]`, `[R2-…]` a review finding · `[O]` owner statement in the brief · `[G]` goals file
· `[P x]` a planner's claim, not re-derived · `[I]` my inference · `[U]` could not be verified here
· `[A]` a number that follows from review 2's rate assumption (section 8.3), not a measurement.
`DS/` = `/home/user/devbox-setup/roles/devbox/`; paths without prefix are in `/home/user/kadmos`.

**Words.** As `01_goals.md` §0. An **item** is the requirement, concept or invariant that persists
through change; an **edition** is one landed note that states it; a **stem** is an identifier
without its edition suffix; a **holder** is the model session that follows a role description in
one run; **landed** means present on the default branch of the vault's own repository `[R2-F3]`;
a **dependent** of note X is a live note with a link to X in a dependency position (2.4).

**Method (FPF).** E.23 drove the revision: every change below starts from a finding (observed
defect), names the construction that caused it, makes the smallest change, and is re-checked on
the scenario the reviewer named (section 11, column "re-check"). A.7 was applied to the text
(section 10). C.38's parity view survives as section 8; STR.18's order of commitment as section 9.

**What changed since version 1, in ten lines.**
1. The repository facts `E1`–`E18` are adopted; four of them remove whole mechanisms (2.1).
2. One reading of the owner ruling: bodies change by link target only; frontmatter writes are
   listed per candidate in four classes; what stays uncertain is one question (Q-A).
3. No composite identifier lives in `aliases`; D-006 is not touched by any candidate.
4. The "pin to buried text" outcome is gone; the statement/record split is a uniform permission
   with a per-kind obligation; "found" covers superseded, retired and resolved targets.
5. Derived mirror fields, label aliases and the `lineage` field are dropped: no consumer was named.
6. The helper script, the landing gate, code-anchor edits and the vault auditor are charged to
   every candidate; a reference row **K0** shows the smallest thing that could work.
7. The agent arrangement is factored out of the vault forms (section 3).
8. The descendants' landed identifiers (`INV-00017`, `SC-…`, `TERM-00042-…`) are treated as
   observed, and each candidate says what happens to them.
9. Survivors (section 7): K0 and KN stand; NE stands for word-keyed kinds and conditionally for
   numbered ones; IS, DF and CP stand only on named owner answers, in reduced forms.
10. Worked notes were rewritten and re-checked line by line against the repaired rules.

---

## 1. Facts this revision is rebuilt on

| # | Fact (source in review 1, section 1) | What it changes here |
|---|---|---|
| E1 | A landed note may change in three ways today: all of its **frontmatter**, under its directory spec; its **location** by a retention move, file name kept; **link targets that follow a moved note**. No rule singles out `aliases`. | Only the body repoint to a *successor* is new. Version 1's refusal of "editable frontmatter" was the owner's ruling read strictly, not a kadmos rule. |
| E2 | "A link in frontmatter may be edited, as frontmatter is" (`standards/kadmos-links.md`). | Repointing a relation field needs no new permission. |
| E3 | D-062 point 3 forbids pointing a body link at a different note; its overturn sentence is "a link whose rewritten target changes what the sentence around it says". | The repoint decision *takes precedence over* point 3; the overturn sentence is the S9 test, word for word. |
| E4 | Wikilinks inside kadmos are basename links. | Burial does not break a wikilink; a link to a buried edition still resolves, to the file under `graveyard/`. "Stale" means "names a note that is no longer live", not "broken". |
| E5 | A `kadmos://` address never contains the retention root; a buried target resolves with outcome `stale`, "reported and do not fail". A reader holding an id finds a buried edition at `graveyard/<yyyy>/<mm>/<same file name>`. | A code anchor survives burial. "Id expands to path by rule" is true for the live edition and for `kadmos://`; a buried edition is a two-level glob in every candidate. |
| E6 | The root spec admits `~` and `.` in file names; no character set was checked against Obsidian (D-052 clause 4); hyphenated block ids are in kadmos's own vectors. | Block ids like `^req-1` are safe on the kadmos side. |
| E7 | D-006's contract: every alias is Latin letters, digits, hyphen, underscore; the first alias is the entity id `<TYPE>-<NNNN>[-<slug>]`. 86 of 86 notes have exactly one alias. | Composite identifiers and labels cannot live in `aliases` (2.3). |
| E8 | A `descriptor` declares prefix and width only. `external-feature-requirement` has no descriptor and no alias: its identifier is a declared field (`requirement_id`) with a `pattern` (one separator, word sets, last word set). Implications keyed on (property, value) are in use. Every `target_kinds {}` is empty. | The D-006-safe carrier for a non-handle identifier already has a precedent. |
| E9 | No nested directory spec exists; dated layouts of live homes are stated in comments, not declared. | No candidate may count "a subdirectory spec narrowing a field" as seen. |
| E10 | An open question is answered by a `decision` (`D-NNN`); there is no answer kind; a resolved question is *archived*, not superseded. | Every answered question mints a `D` number; a resolved question is a third way a target stops being current. |
| E11 | daidalos holds `INV-00017` replaced by `INV-00035`, `SC-00014`/`SC-00015` replaced by `SC-00051`/`SC-00052`; kadmos's own vectors show nomos `invariants/INV-00007-single-writer.md`, `specifications/SPEC-00003-store.md#^put-is-idempotent`, `terms/TERM-00042-invariant.md` (vectors are illustrations `[I]`). | In at least one descendant an invariant is a note of its own with a five-digit handle and a successor takes a new number; a scenario is a kind. Version 1's unknown U3 is partly settled (2.9). |
| E12 | Roadmap items plan separate FR / NFR subtypes in dated directories of notes, and "a directory that is the specification". Plans, not decisions. | Every candidate answers them differently and says so. |
| E13 | CAD-FR-34 (agent working records) and CAD-FR-20 (a vault outside the repository) are `proposed`. A code anchor's `oikos` is the vault of the code's own repository. | The work-profile vault and the working record are outside what kadmos defines today (2.6). |
| E14 | D-043: a subtype's notes live in its subtree and nowhere else; a directory with several subtypes is tolerated "only until its subtypes are separated"; broad subtypes are named as debt. | One home per kind, with no exception to borrow from `deliberations/`. |
| E15 | D-064: the validator "needs no per-subtype table of what may change"; clause 3: references to a buried predecessor "stay valid and are expected"; "no live note … asks a reader to read anything below `graveyard/`". | The permission to repoint is uniform across kinds; a live note cannot rest on buried text. |
| E16 | D-020: no hot pointer ("a committed file whose live purpose is to name the latest state snapshot"); a derived view only for a named use. | Bears on IS's pointer and on any committed projection. |
| E17 | kadmos overrides one clause without superseding the decision: D-041 "takes precedence over [D-028] … over its clause that …; D-028 remains the authority for everything else". | The idiom used in 2.2 and in each candidate's override list. |
| E18 | `consistency_checker` audits the agent library, has `Bash`, runs on sonnet; `/techne-spec` does not exist; subagents cannot start subagents; the modeller is skipped by a rule in `/techne-domain-analysis`; `domain_expert` and `domain_modeller` deploy on lean but name the lean-excluded skill `agent-communication`; `SK/config` names `REQ-NNNNN`, `INV-NNNNN`, `SC-NNNNN`. | Section 3 names who starts each run; the vault audit is a new role description. |

Also adopted from review 2: executable vault automation "belongs to the external `vault-tool` …
missing behaviour is reported as an implementation gap, not prototyped here"
(`standards/tooling-boundary.md`); the playbook already deploys a global Git hooks directory
(`core.hooksPath` → `~/.config/git/hooks/`) that applies to every repository on the machine; five
`OQ` notes exist and the `OQ` handle is three digits wide.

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
owner as one question with three levels (**Q-A**, section 9): (a) L and R only, as assumed here;
(b) also A and T for bookkeeping, which would allow a verdict mark on the dependent and a late
"anchors kept" declaration; (c) also content fields, which would make a rename one edit in every
candidate. Nothing below depends on (b) or (c); each candidate says what it would save.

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
- Composite identifiers use only `_` between parts and `-` inside a part, the last part being the
  edition number: `billing_account_2`, `REQ-12_2`. This replaces version 1's `.` and `~`: it stays
  inside the characters of D-006 and of ordinary file names, is close to the seen `pattern` form
  (one separator, last word digits; a word containing `-` is `[U]`), and removes the open points
  about `~` and `.` in Obsidian, GitHub's strikethrough and dotted names read as extensions
  `[R1-F18]`. A stem part must contain a letter, so the edition is always the last part.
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
   it bears on this note is the question's `blocks` entry.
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
new work in every candidate except K0, and were in no cost row of version 1.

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
hop. A working record of a run (the expert's analysis, a judging run's notes) has no declared
kind or home until kadmos answers CAD-FR-34 `[R1-F14]`; until then it stays outside the vault.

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
and a successor takes a **new number** (`INV-00017` → `INV-00035`). Indicated by kadmos's own
vectors, not observed: nomos has `INV-00007-single-writer`, `SPEC-00003-store` with block-anchored
statements, `TERM-00042-invariant`. Those files can never be renamed (D-042), and a descendant
"extends, never redefines". So for every kind a candidate ships from kadmos, one of three things
is true and each candidate says which: **same shape** — the descendants' notes are already valid
notes of the kind; **two shapes** — the kind's spec must admit the landed handle form beside the
new form, in the vaults that have such notes; **different kind** — the descendants keep a local
kind and the kadmos kind is for vaults that start empty. Question Q-B asks the owner which of
these he accepts. One point stays open even for "same shape": the nomos vector shows `invariants/`
undated, `SK/config` shows dated homes.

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
| Held by the main session in S1 / in S9 with a hub term (k = 8) | S1: the owner dialogue, 1–2 drafts, 3 relays · S9: 8 judgements | full — S1: 3 relays; S9: 0 judgements, 2 relays · lean: as A1 | S1: 3 relays; S9: 0 judgements, 2 relays |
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
setting. Each candidate below names a default; choosing another changes only the rows above.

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
unverified is load-bearing. **Descendants:** same shape — `INV-00017`, `INV-00035`,
`INV-00007-single-writer`, `TERM-00042-invariant` are already notes of this form; dated or
undated homes is the one point to confirm (2.9).

**What stays exposed, by cause.** K7 — the recorded double mint recurs for every new kind (10
handles a week by hand `[A]`). K8 — a term handle is a number; the word is in the slug only, and
the owner called such counters insufficient `[O]`. K11 and `[R2-F6]` — nobody is told when
unsettled dependents accumulate. `[R2-F7]` — nobody certifies a `reword` label. On the work
profile nothing checks anything. A goal kept as a decision is a standing statement in a record
kind: it changes only by a superseding decision `[R1-KN-3]`.

K0's worked notes are KN's (5.1) without the placeholder; its S9 is KN's without the trailer rule.

---

## 5. The candidates

Each section gives only what is specific: referent · identifiers, carrier and paths · kinds ·
cost of a change · S9 record · frontmatter written after landing · clauses overridden · Lynkeus
beyond 2.8 · the descendants' landed ids · default arrangement and what another changes ·
migration · worked notes · drawbacks that remain · the number at which the form is reconsidered.
Scenario walks are in section 6, status after repair in section 7.

### 5.1 KN — Kept numbers (K0 made operable)

Lineage: planners A3, BW, D2. After repair KN is K0 plus the tooling of 2.7, a tool-held mint, and
a placeholder so that no writer types a handle. Version 1's `lineage` field, label aliases, mirror
fields and `confirmed_under` are gone `[R1-KN-2, R1-F10, R2-F9, R2-F5]`.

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

**S9 record.** The commit that repoints carries one trailer per judged dependent:
`Revalidated: REQ-00012 against TERM-031: holds — <reason>`. The hook refuses a body repoint
across a non-`reword` edge in a commit without such a trailer. The reason is not readable in
Obsidian (question Q-J).

**Frontmatter after landing.** Classes L and R only (R: `distinct_from`, `refines`, `broader`,
`part_of`).

**Overrides.** As K0. Also departs from roadmap item `requirement-and-adr-subtypes` (one
requirement kind with a `kind` field instead of separate FR / NFR subtypes) — a plan to close, not
a decision `[R1-F17]`.

**Lynkeus beyond 2.8.** LN6 with rewrite of a provisional handle at landing is **load-bearing**
and is the one means the owner said comes later `[R2-F11]`. Until then `mint` looks at the default
branch and both retention roots, and the `pre-merge-commit` hook catches two notes with one handle
before the second lands (the unlanded one is renumbered); a fast-forward merge is not covered.

**Descendants.** Same shape; nothing happens to their notes. KN's version-1 "fails if" was not
about them.

**Arrangement.** Default A2 (nearest to today, smallest M5). With A1 or A3 nothing in the form
changes; `resolve` stays in every writer's path.

**Migration.** `FR-n` → `REQ-NNNNN` with `former_ids`; `INV-n` → `INV-NNNNN` with `former_ids`
(transcription; the slug is the only thing invented).

**Worked notes.**

`requirements/2026/12/REQ-00012-refund-window.md`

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
bounded_context: ["billing"]
kind: functional
status: proposed
change: new
refines: []
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
# REQ-00012: Refund within fourteen days

## Demand

When a customer asks for [[TERM-008-refund|a refund]] within fourteen days of a charge on a
monthly plan, the system returns the full charge to [[TERM-007-account|the account]] that was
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
The demand covers monthly plans; annual plans are the subject of
[[OQ-007-refund-window-for-annual-plans|the question of their window]].
```

`OQ-007` carries `blocks: ["[[REQ-00012-refund-window]]"]`, written when the question was filed.

`vocabulary/billing/TERM-007-account.md`

```markdown
---
note_id: "20261206094200"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
aliases: ["TERM-007"]
bounded_context: ["billing"]
preferred: "account"
admitted: ["billing account"]
forbidden: ["wallet", "customer"]
former: []
category: entity
distinct_from: ["[[TERM-019-account]]"]
status: accepted
change: new
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/2"
---
# TERM-007: account (billing)

In billing an account is the running record of what one [[TERM-011-payer|payer]] has been
charged, has paid and has been refunded. It has exactly one payer and one currency.

It is not [[TERM-019-account|the account a person signs in with]]: one sign-in may pay through
several billing accounts, and a billing account outlives the sign-in that opened it. It holds no
money, which is why "wallet" is not a word for it.

A company with one sign-in and two cards has two accounts.
```

*Check against the rules:* one alias each, a handle (D-006); no status sentence; three display
forms as 2.4 rule 2; no mirror field; the domain is a string. *Homonym:*
`vocabulary/identity/TERM-019-account.md`, `bounded_context: ["identity"]` — told apart by handle
and folder; the slugs are equal.

*Supersession with the S9 judgement.* A modeller run lands `TERM-031-account` (`change: meaning`,
`anchors: move`: the record kept under one contract, which may have several payers) and
`TERM-032-refund` (`change: reword`, `anchors: carry`), sets the lifecycle fields of `TERM-007`
and `TERM-008` and moves them to `graveyard/2027/01/`. In the same change set it repoints the
refund link of `REQ-00012` (reword) and judges its own dependents: `TERM-019`'s `distinct_from`
holds and is repointed (class R); `INV-00003-account-has-one-payer` does not hold — a jointly
signed contract has two payers — and is replaced by `INV-00009-charge-names-one-payer`
(`change: context`). It returns "`REQ-00012` links `TERM-007` and is not mine". The main session
starts a `product_manager` run with that list (A2, full); the verdict comes back: the demand
speaks of the account that was charged, whichever contract it is kept under — **holds**. The body
target becomes `[[TERM-031-account|the account]]`; the commit carries the trailer. Had the product
role not been reachable, `REQ-00012` would keep its link to `TERM-007` and a new `OQ-021` would
name it in `blocks`.

**Drawbacks that remain.** The term handle is mute and the owner's remark is answered by tooling
and a slug only. Every change mints. A repoint is unreadable in a diff. An id in a commit message
dies at the next successor. The mint is load-bearing on something that does not exist yet. A goal
is a decision. The reason for a verdict is outside the vault.
**Reconsider when** `[I]`: one double-minted handle reaches the default branch in a quarter; or
`resolve` refuses more than one link in ten; or `show` is asked for a buried id more often than
for a live one (chains are being walked to read).

### 5.2 NE — Named editions

Lineage: planners A1, BA, CA, D1. Repaired on the identifier carrier (2.3), on what "successor"
means `[R1-NE-1]`, and split in two scopes because of what the descendants already hold.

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
audited, not asked of Lynkeus yet `[R2-F16]`. About one record per item per year `[A]`.

**Frontmatter after landing.** L and R only.

**Overrides.** The decision takes precedence over **D-015's identifier clause** for the kinds in
the table (typed identifier in a declared field with a pattern; no alias; basename = identifier);
D-015 remains the authority for every other kind. D-006: untouched (no aliases). D-005: as K0,
plus its handle for `term` is replaced. Roadmap items `requirement-and-adr-subtypes` and
`specification-subtype` are answered differently.

**Lynkeus beyond 2.8.** A pattern whose words may contain `-` `[U]`; basename = `spec_id`; a stem
never reissued across retention roots; a kind without a descriptor (the precedent exists `[E8]`,
that the typed-id role tolerates it for a new kind is `[U]` — planner B's "Lynkeus refusing kinds
whose aliases are not handles", dropped in version 1, is this point). LN6 only in NE-n, once per
item; before Lynkeus a path collision in Git stands in.

**Descendants.** NE-w: requirements and invariants same shape; for `term`, *two shapes* if nomos
really holds `TERM-00042-…` (a vector, not an observation). NE-n: two shapes or a different kind
for invariants — observed.

**Arrangement.** Default A1 (its parents' choice). With A2 the relay returns on full and the
record note is still written by the main session.

**Migration.** `INV-3` keeps its number in NE-n (`INV-3_1`), goes to `former_ids` in NE-w. Each
concept needs a key — the modeller's choice.

**Worked notes.**

`requirements/REQ-12_1.md` (NE-n; in NE-w this note is KN's, with the two concept links written
`[[billing_refund_1|a refund]]` and `[[billing_account_1|the account]]`)

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
spec_id: "REQ-12_1"
bounded_context: ["billing"]
kind: functional
status: proposed
change: new
refines: []
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
# Refund within fourteen days

## Demand

When a customer asks for [[billing_refund_1|a refund]] within fourteen days of a charge on a
monthly plan, the system returns the full charge to [[billing_account_1|the account]] that was
charged, without a support agent taking part.

## Acceptance

Given a charge made on 1 March, when the customer asks for a refund on 15 March, then the full
charge is back on the charged account and its history shows a refund. ^a1

Given the same charge, when the customer asks on 16 March, then the request is refused and the
reason is shown. ^a2

## Why

Refunds are the most frequent reason to write to support, and this demand serves
[[goal_fewer-support-contacts_1|the goal of fewer such contacts]]. The money goes back where it
came from because
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
The demand covers monthly plans; annual plans are the subject of
[[OQ-007-refund-window-for-annual-plans|the question of their window]].
```

`vocabulary/billing/billing_account_1.md`

```markdown
---
note_id: "20261206094200"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
spec_id: "billing_account_1"
bounded_context: ["billing"]
preferred: "account"
admitted: ["billing account"]
forbidden: ["wallet", "customer"]
former: []
category: entity
distinct_from: ["[[identity_account_1]]"]
status: accepted
change: new
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/2"
---
# Account (billing)

An account is the running record of what one [[billing_payer_1|payer]] has been charged, has paid
and has been refunded. It has exactly one payer and one currency.

It is not [[identity_account_1|the account a person signs in with]]: one sign-in may pay through
several billing accounts, and a billing account outlives the sign-in that opened it. It holds no
money, which is why "wallet" is not a word for it.

A company with one sign-in and two cards has two accounts.
```

*Check against the rules:* no `aliases`; `spec_id` uses only letters, digits, `-`, `_` and equals
the basename; no status sentence; no mirror; `distinct_from` names an edition (class R when
*identity*'s entry changes). *Homonym:* `vocabulary/identity/identity_account_1.md` — another
folder and another first part; the raw link says which meaning is meant.

*Supersession with the S9 judgement.* The modeller run lands `billing_account_2`
(`change: meaning`, `anchors: move`) and `billing_refund_2` (`change: reword`, `anchors: carry`);
the two `_1` files go to `graveyard/2027/01/` under their own names. It repoints the refund link
of `REQ-12_1` (one token), repoints `identity_account_1`'s `distinct_from` after judging it, and
replaces `INV-3_1` by `INV-3_2` (`change: context`). The main session (A1) judges `REQ-12_1`
itself, changes `billing_account_1` to `billing_account_2` in its body, and writes:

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
# Account becomes the record of one contract

## Verdicts

[[REQ-12_1|The fourteen-day refund]] holds: it speaks of the account that was charged, however
many payers stand behind it, and its link is repointed. [[INV-3_1|The rule of one payer per
account]] does not hold for a jointly signed contract and is replaced by
[[INV-3_2|the rule that every charge names one payer]]. The guard between
[[identity_account_1|the sign-in account]] and the billing one holds unchanged.
```

**Drawbacks that remain.** Every reword edits every dependent, by one token. A numbered file name
is mute in the explorer and has no word completion. A concept's identity is tied to its domain. A
key is not the word (and cannot be, for a Russian term). The record kind grows by about one note
per item per year. In NE-n a second identifier shape stands beside the descendants'.
**Reconsider when** `[I]`: more than one `reword` label in five is rejected by a dependent's
author; or the stem lookup is needed for most reads (editions change faster than references are
repointed: more than ten unsettled dependents older than thirty days).

### 5.3 IS — Items and statements (reduced form)

Lineage: planner A2. As written it did not survive review: a root carrying prose is a landed
statement that can never be reworded or corrected `[R1-IS-2, R2-F18]`; two kinds shared a home
`[R1-IS-1]`; "no body touched" was false for kinds without roots `[R1-IS-3]`; a reword cost the
same edits as in NE `[R2-F20]`. What can still be offered is this reduced form, **IS′**.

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

**Frontmatter after landing.** L and R; here R carries the design (`stated_by`, `as_of`).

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

**Arrangement.** Default A2; any fits, provided root and statements of an item have one author.

**Migration.** Two notes per item: for the product of 8.3, 440 live notes `[A]`.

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

`requirement_statements/REQ-12_1.md`

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: requirement-statement
gov_self_evolvement: false
retention: active
language: en
spec_id: "REQ-12_1"
states: "[[REQ-12]]"
kind: functional
status: proposed
change: new
as_of: ["[[billing_refund_1]]", "[[billing_account_1]]"]
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
# Refund without support, as first stated

## Need

A customer who was charged by mistake, or changed their mind soon after paying, wants the money
back without writing to anyone; this serves
[[goal_fewer-support-contacts_1|the goal of fewer support contacts]].

## Demand

When a customer asks for [[billing_refund|a refund]] within fourteen days of a charge on a monthly
plan, the system returns the full charge to [[billing_account|the account]] that was charged,
without a support agent taking part.

## Acceptance

Given a charge made on 1 March, when the customer asks for a refund on 15 March, then the full
charge is back on the charged account and its history shows a refund. ^a1

Given the same charge, when the customer asks on 16 March, then the request is refused and the
reason is shown. ^a2

## Why

The money goes back where it came from because
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
The demand covers monthly plans; annual plans are the subject of
[[OQ-007-refund-window-for-annual-plans|the question of their window]].
```

`vocabulary/billing/billing_account.md` — frontmatter `subtype: term`, `spec_id: "billing_account"`,
`bounded_context: ["billing"]`, `status: live`, `defined_by: "[[billing_account_1]]"`; body
`# Account (billing)` and nothing else.

`concept_definitions/billing/billing_account_1.md` — frontmatter `subtype: concept-definition`,
`spec_id: "billing_account_1"`, `defines: "[[billing_account]]"`, the designation fields and
`category` as in NE, `distinct_from: ["[[identity_account]]"]` (a root: never stale),
`as_of: ["[[billing_payer_1]]"]`, `change: new`; body:

```markdown
# Account (billing), first definition

An account is the running record of what one [[billing_payer|payer]] has been charged, has paid
and has been refunded. It has exactly one payer and one currency. It is not
[[identity_account|the account a person signs in with]], and it holds no money, which is why
"wallet" is not a word for it. A company with one sign-in and two cards has two accounts.
```

*Check against the rules:* no `aliases`; roots hold no sentence; body links of statements go to
roots, except the goal (no root; an edition link, repointed as in NE), the decision and the
question; `as_of` lists one statement per linked root. *Homonym:* two roots,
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

Lineage: planners CC, D3, CA. Repaired where repair was possible: the S9 record is NE's record
note and an open question is used only for the undecided case `[R2-F23, R1-DF-2]`; an invariant's
name is a topic mnemonic, not its claim `[R2-F24, R1-DF-3]`; the merged-analyst arrangement is
detached `[R2-F26]`; the kind is renamed so that it does not collide with "statement" `[R1-F15d]`.
Two findings have no repair inside the candidate (below).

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

**S9 record.** NE's. **Frontmatter after landing.** L and R.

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

**Arrangement.** Default A1; any fits. One kind has two author roles divided by `job`, so G7's
"one author role per kind" is met per `job` only.

**Migration.** Smallest vault setup, but every `FR-n` and `INV-n` needs a key — a judgement.

**Worked notes.**

`spec/billing/billing_req_refund-window_1.md`

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: spec-statement
gov_self_evolvement: false
retention: active
language: en
spec_id: "billing_req_refund-window_1"
bounded_context: ["billing"]
job: demand
status: proposed
change: new
refines: []
supersedes: []
superseded_by: []
former_ids: []
authorship: agent
run: "refunds/1"
---
# Refund within fourteen days

## Statement

When a customer asks for [[billing_refund_1|a refund]] within fourteen days of a charge on a
monthly plan, the system returns the full charge to [[billing_account_1|the account]] that was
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
The demand covers monthly plans; annual plans are the subject of
[[OQ-007-refund-window-for-annual-plans|the question of their window]].
```

`spec/billing/billing_account_1.md` — frontmatter as NE's term note with `subtype: spec-statement`,
`job: definition`; body as there under `## Statement` and `## Limits`. *Homonym:*
`spec/identity/identity_account_1.md`. *Supersession with the S9 judgement:* as NE, with
`billing_inv_account-payer_1` replaced by `billing_inv_account-payer_2` (same stem; the name is a
topic) and the same record note.

**Drawbacks that remain.** The three under "overrides". Kind-level checks become name and field
checks. A requirement has no number. `term` and `vocabulary/` (D-005) stay declared and unused.
**Reconsider when:** already — its failure condition is observed (section 7).

### 5.5 CP — Capability passages (reduced form)

Lineage: planner BP. Repaired: invariants are notes of their own again, as the descendants keep
them `[R1-CP-1, R1-CP-2]`; goals are notes, not blocks of the domain note `[R1-CP-4]`; an
acceptance case carries its demand's key `[R1-CP-3]`; each anchored paragraph links its own terms
`[R2-F30]`; keys are issued by the script `[R2-F29]`; anchors on unchanged keys are reported
current and need no code edit `[R2-F4, R2-F28]`. What is left of CP is **a different unit for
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

**Frontmatter after landing.** L and R.

**Overrides.** D-015's identifier clause as NE, and further: a statement's identifier includes a
block anchor. Roadmap items answered differently (there is no requirement kind).

**The blocking finding `[R2-F27]`.** A passage is not a short note; a demand in it has no status
of its own (in the worked note the settled `^req-2` reads `proposed` because `^req-1` waits on a
question); G4 asks that "a reader of one requirement note sees one checkable demand". The owner
asked for specifications "в формате коротких заметок" `[O]`. Only he can lift this (Q-E).

**Lynkeus beyond 2.8.** NE-w's points; a link to a key absent from its target fails; paragraph
comparison across editions (load-bearing; the script does it meanwhile); `#^key` resolution from
`kadmos://` links (in the standard and the vectors `[E5, E6]`; implementation unread).

**Descendants.** nomos's `SPEC-00003-store.md#^put-is-idempotent` (a vector) is the same idea in
the handle shape: two shapes for `passage` if it is real.

**Arrangement.** Default A2; in any arrangement the modeller reads every passage that uses its
concepts.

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

The term note is NE's `vocabulary/billing/billing_account_1.md`; the invariant is K0's
`INV-00003-account-has-one-payer`. *Check against the rules:* no `aliases`; each anchored
paragraph links its own terms; `^ac-1-*` belong to `^req-1`; no status sentence. *Supersession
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

The fixture: domain *billing*; the demand "a refund within fourteen days goes back to the account
that was charged"; it rests on `D-012`, has `OQ-007` on its scope, uses *refund* and *account*;
*identity* has its own *account*. Arrangement as each candidate's default; sessions are counted
for that default. "k" = live notes linking the changed note.

| | K0 | KN | NE | IS′ | DF′ | CP′ |
|---|---|---|---|---|---|---|
| **S1** new demand, new words | The product role drafts; a modeller run writes two term notes with hand-minted handles; the product role writes the requirement with those handles copied from a listing; a `D` for the goal; `OQ-007` filed with `blocks`. Main + 2–3 runs. To answer "what must it do, why, what is open, what do the words mean": 1 note + 4 loads, each found by basename | As K0, but the writer types `[[?account\|the account]]` and `resolve` writes the handle; `mint` issues handles; the hook refuses leftovers | The main session (A1) drafts with the owner; a modeller run writes `billing_refund_1`, `billing_account_1`; an expert run challenges; the acceptance step shows its record. Main + 2. 1 note + 4 loads, paths by rule | Root and statement for the requirement, root and definition for each concept, a goal, the question: 8 notes. 1 statement + up to 7 loads in two hops, or one `show` | As NE with one kind and one folder; the modeller returns the sentences it cannot formalise. Main + 2 | One passage holds both demands; two term notes. 1 passage + 2 loads. `^req-2` reads `proposed` with `^req-1` |
| **S2** reword, then meaning | Reword: new handle, the 2 dependents repointed by hand, reason "reword" in the commit. Meaning: new handle, 2 judgements, commit lines. A reader of an old link reaches the buried note and walks `superseded_by` | Same, with `guard`, `gate` and trailers; `show REQ-00012` prints the chain | `REQ-12_2` (`reword`): 2 one-token repoints. `REQ-12_3` (`meaning`): 2 judgements, one record note. NE-w: as KN for this note | `REQ-12_2`, `_3`: the root pointer moves; no dependent body changes; `as_of` entries of dependents: left on reword, judged on meaning | As NE (`billing_req_refund-window_2`, `_3`) | `…refunds_2`, key kept; all inbound links to the passage repointed mechanically. Meaning: `^req-1` retired, `^req-3`, `replaced`; links to `^req-1` judged |
| **S3** homonym; rename; redefinition | Two handles in two folders. Rename and redefinition are both a new handle, told apart by `change`; display-text gap handled by reading | Same; `vocab` shows both entries; `check` reports a forbidden word | Two stems. Rename keeps the stem while the old word is admitted; forbidden → new stem `billing_ledger-account_1`; the old key is never reissued. Redefinition → `_2`, `meaning`, record note | Two roots; a rename or redefinition is a new definition; no dependent body changes; the root's title is frozen with the old word (it can only be retired) | As NE, in two folders | As NE |
| **S4** split while a test points at the original | Two new handles (`split`, each with `anchors: move`); the test's anchor resolves `stale`; a developer reads the two successors to choose | Same; the report lists the anchor as "to move" with both candidates | `REQ-12_4` keeps the subject, a new `REQ-13_1` takes the rest; anchor "to move", two candidates | The root keeps the part whose need stays; a new root for the other; the anchor names a statement and is "to move" | Two new stems; "to move" | `^req-1` → `^req-3`, `^req-4` with `replaced`; anchor "to move", two candidates |
| **S5** two branches, a demand and a term each | Both mint `REQ-00013` and `TERM-033` with different slugs: the merge is clean and the duplicate handles are found only if someone looks (the recorded defect) | The `pre-merge-commit` hook finds two notes with one handle; the unlanded pair is renumbered before landing; a fast-forward is not covered | Terms: different keys merge, equal keys collide on the path (a Git conflict). Requirements: NE-n collides on `REQ-13_1.md`; NE-w as KN | As NE-n; a root and its statement collide together | Names: merge or collide on the path; nothing is minted | Two branches editing one passage both create `…_2.md`: conflict; the script reissues one branch's keys before landing |
| **S6** S1 on a lean machine | The main session holds the product role by the skill; modeller and expert runs as on full; the owner commits in the vault's repository; nothing checks | Same, with `resolve`, `check`, and the Git hook in the vault's repository if it can be installed (F5) | Identical to full (A1) | As KN (A2 on lean is A1) | As NE | As KN |
| **S7** an id from a commit message | `REQ-00012` → `**/REQ-00012-*.md`; if it lies under `graveyard/`, follow `superseded_by` | `show REQ-00012` | `REQ-12_1` → `requirements/REQ-12_1.md`, else `graveyard/*/*/REQ-12_1.md`; live edition: `requirements/REQ-12_*.md` | `REQ-12` → the root, then its pointer; `REQ-12_1` as NE | As NE, one folder | `…refunds_1#^req-1` → the file, then the paragraph; if not live, list `…refunds_*`, look for the key, else read `replaced` |
| **S8** carry over one `domain_model.md` | Glossary rows → term notes; `INV-n` → `INV-NNNNN` with `former_ids`; the state machine stays where it is (no kind). Consumers: fallback at M3, no generated view — unswitched readers keep the old file, which is now a second source until M7 | Same, with `vocab --legacy` generated from the notes, so the old file is retired at M4 | Each concept gets a key (the modeller's choice); `INV-3` → `INV-3_1` (NE-n) or handle + `former_ids` (NE-w); `--legacy` | As NE, plus a root per item | Every row and every `INV-n` gets a key; `--legacy` filters the folder by `job` | Glossary as NE; `INV-n` as K0; `FR-n` regrouped into passages by judgement |
| **S9** two of three linked notes revised | 2.6 by hand: dependents by text search; verdict lines in the commit; undecided = an open question | 2.6 with tooling; worked in 5.1 | Worked in 5.2; the record note holds the reasons | Worked in 5.3; the `as_of` repoint is the trace; the doubt is quiet | As NE | Worked in 5.5; class computed per key by byte comparison |

---

## 7. What stands after repair

Stated as findings for the acceptance stage; no order of merit.

**K0 — reference.** Works as a description; nothing in it is unverified. It leaves four recorded
or stated exposures open (double mint, mute term handle, no signal, nothing on the work profile).

**KN — stands as a whole alternative.** It is K0 with the tooling. Its one load-bearing means is
a mint that does not exist yet; meanwhile the merge hook bounds the exposure. Its distinguishing
weakness is the one the owner stated himself: a term is reached by number. It matches what the
descendants hold.

**NE — stands in the scope NE-w; NE-n stands only on an owner answer.** For concepts, domains and
goals there is no landed note in kadmos, the owner's statement on their keys is explicit, and the
descendants' evidence against it is one illustrative vector (`TERM-00042`). For requirements and
invariants, NE-n's own condition is observed against it in daidalos: it stands only if the owner
accepts two shapes or a separate kind there (Q-B). Once arrangement, record and derived fields are
factored out, **KN and NE-w differ in one thing: whether a concept, a domain and a goal are
identified by a number with a slug or by a key with an edition** — plus NE's goal kind.

**IS — does not stand as written; IS′ stands only if two owner answers go its way.** The root that
carried prose is gone; what is left is a claim-free root that is a stable link target and a
pointer. It is wanted only if the owner says a reference should follow the item (Q-D), and it is
admissible only if he accepts the pointer under D-020 or accepts nameless roots (Q-I). Otherwise
NE covers the same ground with fewer notes and no quiet doubt, and — because a bare stem is never
a file in NE — a root could still be added later for a kind that earns it `[I; that this survives
kadmos's reading of D-042 and Obsidian's resolution is unverified]`. The reverse move is not
available.

**DF — does not stand as written; DF′ stands only if the owner opens D-043 and accepts a kind the
descendants do not share.** With its S9 record, invariant names and arrangement repaired, DF′ is
NE with one kind, one folder per domain and no numbers. Its own failure condition is observed for
invariants; it needs D-043 opened, which the owner has not done; and it closes the most later
moves. What it uniquely gives — a domain that opens as one folder — is not available to any
candidate with typed kinds.

**CP — blocked as written unless the owner lifts "в формате коротких заметок"; CP′ is then a
different unit for requirements only.** After repair everything except the requirement unit is
NE-w's or K0's. Its cost on code is no longer higher than the others' (anchors on unchanged keys
are reported current); its cost on note links and its contention on one file are intrinsic.
Whether its reading benefit could be had as a generated per-capability view over short notes is
an untried idea of review 2; it is not adopted here, because it would be a new mechanism in
another candidate, not a repair of this one.

No two candidates became the same thing. K0 and KN are deliberately one form at two weights.

---

## 8. Comparison

Observations; no grade. All six columns include the base of section 2 except where K0 says "by
hand".

### 8.1 Against the characteristics

| | K0 | KN | NE (w / n) | IS′ | DF′ | CP′ |
|---|---|---|---|---|---|---|
| **C1 Reading coherence** | A note is whole; a raw link shows a number and a slug | As K0; the writer never types the number | Whole; a raw concept link shows domain, key, edition; a numbered requirement shows a number | The statement is whole; every link lands on a title and needs a second hop | As NE; the name also shows the `job` | The capability reads as one text; a demand has no page |
| **C2 Continuity of reference** | Old handle resolves to the buried note `[E4]`; item and "changed since" by walking the chain by hand | The same by `show` | Item = stem, edition in the reference; "a later one is live" by one listing | A body reference always shows the current statement; "what was relied on" only in `as_of`; code and other vaults target statements | As NE; a split or re-domain ends the stem | The key survives a reword and ends with the meaning; nothing outside the passage |
| **C3 Identifier fitness** | Existing form; hand mint; counters on all kinds, terms included | Existing form; tool mint | w: keys for word-keyed kinds, handles elsewhere · n: a number per item, no mint per change | As NE-n, plus bare stems for roots | Keys only; no number for requirement or invariant, which the owner said may be justified `[O]` | Keys for passages; local keys issued by script |
| **C4 Cost and trace of a change** (reword, k dependents) | 1 + 1, a handle; k repoints to an unrelated handle; trace `change` | Same; unreadable in a diff, guarded by tool | 1 + 1; k one-token repoints (handle targets in NE-w for requirement and invariant) | 1 + 1 + pointer; **0 dependent edits** | As NE-n | 1 + 1; every inbound note link, mechanical for unchanged keys |
| — a meaning change adds | k judgements, commit lines | k judgements, commit trailers | k judgements, one record note | k judgements, `as_of` repoints, one record note | As NE | judgements for links to changed keys only; one record note |
| **C5 Vocabulary power** | Homonyms by folder and handle; mapping as fields; loss only in prose | Same, plus `vocab` and forbidden-word check | Homonyms legible in the raw link; mapping note with loss; rename vs redefinition by `change` and by stem rule | Concept root is a stable target; a rename touches no dependent | Glossary is a filter of one folder; no note for the domain itself | As NE |
| **C6 Conformance** — clauses overridden | D-062 point 3 and D-064 clause 3 (2.2); D-005's field description | Same | Those, plus D-015's identifier clause for five to seven kinds | NE's, plus a reading of D-020 the owner must accept | NE's, plus **D-043, not opened by the owner**, and D-007 against a known case | NE-w's, plus block-anchored identifiers |
| — D-006 | untouched | untouched | untouched (no aliases) | untouched | untouched | untouched |
| **C7 Demand on Lynkeus** | LT only; the rest by hand | 2.8; **mint with rewrite load-bearing** | 2.8; pattern with `-` inside a word; a kind without descriptor; nothing load-bearing before the first parallel branch | NE's plus three `as_of` rules and the pointer rule, load-bearing | NE's plus an edge constrained by a target's property | NE-w's plus paragraph comparison, load-bearing |
| **C8 Economy** | 3 new kinds + `term` reworked; no script, no agent | Same kinds; the script (8 functions + `resolve`); the Git hook; 1 new agent (auditor); 2 skills | 4 new kinds + `term` + 1 record kind (+1 mapping kind); script; hook; auditor; 2 skills | 7 new kinds + `term` + record; script with pointer and `as_of` fill | 2 new kinds; script; hook; auditor | 3 new kinds + `term` + record (invariant as K0); script with key issue, bulk repoint, comparison |
| **C9 Ownership and lean** | By arrangement (section 3); no owner of consistency | By arrangement; auditor | By arrangement; auditor | By arrangement; root and statement one author | One role per `job`, not per kind | By arrangement; the modeller reads every passage |
| **C10 Migration** | Transcription; no generated legacy view, so the old file lives until M7 | Transcription; `--legacy` | A key per concept is a judgement; `--legacy` | Two notes per item | A key per item | Regrouping `FR-n` by capability is a judgement |
| **C11 Assumption load** | None beyond the descendants' dated-or-undated homes | The mint; file-name completion by slug; the Git hook on an external vault | File-name completion; the pattern form; a kind without descriptor; the hook; the descendants' `term` shape | NE's, plus writers choosing root or statement, and D-020 | NE's, plus sections by `job`; the descendants (refuted for invariants) | NE's, plus the bound holding and one passage reading better than several notes |
| **C12 Coherence** | Each part works alone; nothing connects them | Opaque handle ⇒ `resolve`, `show` and tool mint; all present | Edition in the name ⇒ item by stem, review by eye, collision instead of double mint | Stable link ⇒ reliance moves to `as_of` ⇒ pointer ⇒ quiet doubt | One kind ⇒ one home ⇒ folder = domain ⇒ kind-level checks by name | Key continuity carries identity, trace and S9 scope; fails together if keys drift |
| **C13 Running cost** (S1 with the default arrangement) | main + 2–3 runs; 1 + 4 loads | Same | main + 2; 1 + 4 | main + 2–3; 1 + up to 7 | main + 2; 1 + 4 | main + 2–3; 1 + 2 |
| **Notes per live item** | 1 | 1 | 1 | 2 | 1 | under 1 for requirements |

### 8.2 Against the goals (reached / partly / traded)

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

Assumption (review 2, 0.2; not measured): 3 domains, 60 concepts, 120 requirements in about 25
capabilities, 40 invariants; a term is linked by 8 live notes, a requirement by 2 notes and 2 code
anchors, an invariant by 2 notes and 1 anchor; ten changes a week — 6 rewords, 4 meaning changes
(4 on terms, 5 on requirements, 1 on an invariant); 44 dependents touched, 14 needing a
judgement; 11 code anchors left on a superseded target, 6 of them after a mere reword.

| Per week `[A]` | K0 | KN | NE-w | NE-n | IS′ | DF′ | CP′ |
|---|---|---|---|---|---|---|---|
| Notes created / buried | 10 / 10 | 10 / 10 | 10 / 10 | 10 / 10 | 10 / 10 (+10 pointer repoints) | 10 / 10 | about 8 / 8 after batching |
| Identifiers minted beyond `note_id` | 10 handles, by hand | 10 handles, by tool | 6 handles | under 1 counter | under 1 counter | 0 | 1 handle; local keys |
| Edits in landed dependents | 44 link targets, to unrelated handles | 44, same | 44: 32 one-token, 12 to handles | 44 one-token | 0 in bodies; up to 14 `as_of` entries | 44 one-token | about 80 link targets (every inbound link of each new passage, plus the term links) |
| Judgements | 14 | 14 | 14 | 14 | 14 | 14 | 14, located by key |
| Where the reason is | commit message | commit trailer | up to 4 record notes | up to 4 | up to 4 | up to 4 | up to 4 |
| Code edits in the product repository | 5; the other 6 anchors are true and stay, which a developer learns by reading the successor's `anchors` | 5; 6 reported "current by succession" | 5; 6 reported | 5; 6 reported | 5; 6 reported | 5; 6 reported | 5; the rest reported |
| Decisions minted for answered owner questions | one `D` per answered question that blocks a note `[E10]` — the same in every candidate | | | | | | |
| Live notes for this product | 220 | 220 | 220 | 220 | 440 | 220 | about 125 |

Under any rate, three things hold `[I]`: every form except IS′ edits k landed dependents per
reword; what differs is whether a person can verify the edit by eye (NE, DF′, CP′) or only a tool
can (K0, KN); and code pays the same in all of them once a reword is reported as current instead
of edited. With ten burials a week the graveyard passes the live set in about five months in every
form.

---

## 9. Order of commitment, what could flip, and what to ask

### 9.1 Order of commitment (review 2's proposal, corrected)

Corrections made to it: the descendants' shape is partly known `[E11]`, so step 1 asks the owner
to confirm and to choose (Q-B), not to list from nothing; "the `term` kind has no landed note" is
true of kadmos only — a kadmos vector shows `TERM-00042-invariant` in nomos — so the first one-way
door waits for that confirmation and also fixes the kind's *name* `[R1-F20]`; the Obsidian test of
`~` and `.` is no longer gating because the grammar changed; the repoint rule is one decision in
the precedence idiom with two standards; the external vault and the working record wait on
kadmos's own open requests.

| Step | What | Fixes a path or an identifier? |
|---|---|---|
| 0 | M0 corrections | no |
| 1 | Minutes-long observations and answers: Q-A, Q-B, Q-D, Q-E; Obsidian — file-name completion by a word inside the name, property links in backlinks, a link to a note under `graveyard/`; one Git `pre-commit` and `pre-merge-commit` hook on a vault outside the project (F5) | no |
| 2 | Adoptions every candidate and K0 need: the repoint decision with its two standards; the writing standard, with the sentence on display text; kept-current and record obligations; the mechanics skill; `health`. kadmos answers CAD-FR-20 and CAD-FR-34, or the work-profile path stays undefined | no |
| 3 | Trials that land nothing: one real project's specification carried into a branch vault under K0 and under the one or two forms still standing — counting rewords against meaning changes, fan-in and anchors (replaces 8.3's assumption); one S1 under A1 against one under today's agent | no |
| 4 | The first one-way door, where the evidence is strongest: the concept entry — its kind name, and number-with-slug (KN) or key-with-edition (NE-w). The owner's statement on its keys is explicit; no kadmos note exists | yes |
| 5 | Doors that wait for a named observation: requirement and invariant identifiers (handle, or numbered edition) — after Q-B and the Lynkeus landing contract; the domain as an address beyond concepts — after the trial; the unit of a requirement — after Q-E; root notes — only for a kind whose trial shows frequent rewords, and only if Q-D and Q-I allow; one broad kind — only if D-043 is opened | yes |
| 6 | Parts that follow: stored relation mirrors (if Lynkeus checks typed targets and a reader appears); the record kind's coverage rule; Codex and Antigravity | a record kind's home, once it has notes |

The arrangement is in no step: it is reversible at every point.

### 9.2 What could flip a comparison, and the cheapest test

| # | Condition | Affects | Cheapest test |
|---|---|---|---|
| F1 | Lynkeus cannot mint at landing and rewrite the provisional handle | KN (every kind); NE-w (requirement, invariant) | ask for the landing contract; meanwhile count duplicate handles in Git history |
| F2 | Lynkeus cannot check "a body diff touches link targets only, within the closure" | all — a loss of enforcement, the hook remains | a short script over one repointed note's diff |
| F3 | Obsidian does not offer a note when a word inside its file name is typed | NE, IS′, DF′, CP′ (no aliases); KN (slug) | a scratch vault with six files |
| F4 | Links in frontmatter properties do not show in backlinks; a link to a note under `graveyard/` is not visibly different | all (`blocks`, `distinct_from`); IS′ most (`as_of`, the pointer) | the same vault |
| F5 | A Git hook cannot be relied on in the vault's repository on the work profile (not a repository, hooks path overridden, fast-forward merges) | all but K0; fallback: a single landing role that alone writes into the vault, at the cost of a run and a hand-off per batch | one commit and one merge on a work machine |
| F6 | Rewords are far more frequent than meaning changes, or the reverse | frequent rewords: IS′ pays nothing per dependent, the others k edits; frequent meaning changes: IS′'s second note buys nothing | count both in one project's `spec.md` / `domain_model.md` history |
| F7 | The descendants must share kadmos's kinds and identifier shape (Q-B) — partly known `[E11]` | NE-n, IS′, DF′ (invariants); NE-w if `TERM-00042` is real; KN and K0 not | the owner confirms one id per kind per descendant and answers Q-B |
| F8 | The main session under a skill writes weaker requirements than a dedicated agent | A1; the lean profile under A2 | one S1 each way on the same owner input |
| F9 | A merged analyst loses what an independent expert finds | A3 | the same input through A1 and A3 |
| F10 | Domains are re-cut often | DF′, CP′ (every note); NE, IS′ (concepts) | ask the owner |
| F11 | Writers pick the statement where they meant the item | IS′ | twenty generated notes, links classified by hand |
| F12 | Authors label meaning changes as rewords | all (2.6 certification is the only defence); CP′ most | the rejected-label share in `health` after the trial |
| F13 | The owner answers Q-A with level (c) | every candidate's rename drops to one edit; nothing falls | Q-A |
| F14 | kadmos decides CAD-FR-20 against external vaults | the work-profile path of every candidate | kadmos's own decision |

Unknown and not testable here: what Lynkeus does with any rule marked new; whether a session
answers better from one long note or several short ones.

### 9.3 Questions for the owner (those that still separate what stands)

| # | Question | What the answer decides |
|---|---|---|
| **Q-A** | Under your ruling, which frontmatter of a landed specification note may change after landing: (a) only the lifecycle fields and link targets — assumed here; (b) also added links and text that keep books, such as a verdict mark or a late "anchors kept" note; (c) also fields that state content, such as the preferred and forbidden words of a glossary entry? | (a): nothing changes. (b): the verdict could sit on the dependent in KN. (c): a rename costs one edit everywhere |
| **Q-B** | daidalos already holds `INV-00017`-style invariants and `SC-…` scenarios (and nomos, by kadmos's examples, `TERM-00042-…`). Must a project's vault use the same kinds and identifier shape, may one kind admit two shapes, or may project vaults differ? | "same": K0, KN, NE-w for numbered kinds. "two shapes" or "differ": NE-n, IS′ become possible |
| **Q-C** | For a concept: is `TERM-007-account` — a number, with the word in the slug — enough, or should the identifier be the key with an edition, `billing_account_2`? | KN or NE-w: the one difference left between them |
| **Q-D** | Should a link to "the refund requirement" stay on the wording that was read and become visibly outdated when it changes, or follow the requirement to whatever it says now, with what was relied on kept in a field? | "follow": IS′ is wanted (then Q-I). "stay": IS′ is not |
| **Q-E** | Is "one demand, one short note" a requirement of yours, or is a capability told as one bounded text of up to seven demands acceptable? | lifts or keeps the block on CP′ |
| **Q-F** | May D-043 be opened so that one kind holds definitions, demands and invariants in one folder per domain? | DF′ is possible only if yes |
| **Q-G** | Who asks you the product questions: the main session itself (A1), an agent whose questions are relayed (A2), or one merged analyst agent — which would have to be deployed on the work profile too (A3)? | the arrangement, for any form |
| **Q-H** | After a change its author declares a mere reword, may dependents be repointed without a recorded judgement, with the label open to challenge afterwards — or do you want a judgement every time? | "every time": each reword costs what a meaning change costs, in every form except IS′ |
| **Q-I** | (only if Q-D is "follow") Is a link "the current statement of this item", written by a script and checked, acceptable under D-020? | IS′ with a pointer, or with nameless roots |
| **Q-J** | Should the reason for an S9 verdict be readable in the vault (a record note) or is the commit enough? | KN's record; movable in every form |

---

## 10. A.7 review of this file

| Check | Result |
|---|---|
| Acting subject | Sessions, roles' holders, the owner, Git and (later) Lynkeus act. "The script reports", "the hook refuses" name mechanisms run by Git or by a session; none judges. Notes, records and identifiers do nothing: a record note "holds the reasons", a root "is a link target". Each S9 run has a named starter (the main session). |
| Role, agent definition, holder | Section 3 keeps the role description (skill), the agent file (wrapper) and the holder (main session or a subagent run) apart and counts claims on holders. The vault audit is a separate role description, not a second scope of `consistency_checker`. |
| Note, statement, item, identifier, path | An item persists; an edition is one landed note; a stem names the item and is a mnemonic key, not the preferred term; a path follows from the identifier for the live edition only. In IS′ the root is a carrier that states nothing — said plainly, with its consequence. DF′'s `job` is a kind in everything but declaration — said as a finding against it, not defended. |
| Concept and term | The kadmos kind named `term` states a concept; its `preferred` / `admitted` / `forbidden` fields are the terms. The name is flagged as a pending decision. |
| Permission, obligation, check | What bytes may change (uniform, checked by bytes and closure) is separate from what a role must settle (per kind, reported) and from what a role must judge (the D-062 sentence, checked by nobody). |
| Design-time statement and run-time state | No body states another note's status or its own; scope is time-free; "in doubt" is derived. The worked notes were re-read for this. |
| Description, capability, work | Everything in sections 2–5 describes notes and rules that do not exist; nothing was run. `[A]` numbers follow from an assumption. A proposal ("reconsider when") is marked `[I]` and is not a target. |
| Preparation and adoption | Section 9.1 separates trials, low-regret adoptions and one-way doors; the stand-in script is a cost with a retirement rule, not an adoption of Lynkeus's job. |
| Recommendation and authority | Section 7 states what stands and under which owner answer; it gives no order of merit. Opening D-043 or D-020, and lifting "short notes", are named as the owner's alone. |

---

## 11. Disposition of every review finding

**R** accepted and repaired · **D** accepted, not repairable inside the candidate: stays as a
named drawback · **P** accepted in part · **X** rejected, with reason. "Re-check" names the
scenario or text on which the repair was checked.

### 11.1 Review 1

| Finding | Disp. | Where and how | Re-check |
|---|---|---|---|
| R1-F1 D-006 characters | R | 2.3: composite ids in a declared field with pattern, no `aliases`; separators `_` and `-`; KN labels dropped. No candidate needs D-006 opened | "check against the rules" under each worked note |
| R1-F2 "extends" D-062 | R | 2.2: precedence over D-062 point 3 and D-064 clause 3; two standards; frontmatter needs no rule | 8.1 row C6 |
| R1-F3 two readings of §7 | R | 2.1: strict for bodies; four frontmatter classes; Q-A. Version 1's finding N2 is withdrawn — it was the strict reading applied to one family of fields | S3 rename and S9 "holds" under levels (a)–(c): nothing falls under (a) |
| R1-F4 pin on buried text | R | 2.6: "holds only against the old meaning" → a successor that restates it; no pin field; retired target row | S2, S9 verdict table |
| R1-F5 per-kind permission | R | 2.2: uniform permission, per-kind obligation | LN1 in 2.8 names no kinds |
| R1-F6 "found" rule | R | 2.4 dependency and record positions; 2.6 found (i)–(iii) | S9 followed by a later reword of the new entry: the record (commit line or record note) is not scanned |
| R1-F7 status sentence in a body | R | 2.4 rule 3; every worked requirement | S1, then `OQ-007` resolved: the sentence stays true; the requirement is in `blocks` and is re-read |
| R1-F8 "answer note" | R | `[E10]` adopted; DF′ record moved to a record note; a new question only for "undecided"; the `D` per answered question is counted in 8.3 | DF′ S9; 8.3 |
| R1-F9 display text added by repoint | R | 2.1: clause dropped | — |
| R1-F10 label aliases | R; D for KN | dropped everywhere; KN's answer to the owner's remark is the slug and `resolve` only (5.1 drawbacks) | S1 in KN |
| R1-F11 mirrors and D-020 | R | 2.4: no stored cross-kind mirrors; only IS′'s pointer remains under D-020 (Q-I) | term notes in 5.1, 5.2 have no unmirrored link left to explain |
| R1-F12 display text vs restating | P | 2.4 rule 4 proposes the sentence; NE's record has no `## Change`. The sentence itself is kadmos's to decide | NE record note |
| R1-F13 `correction`; `checked` | R | 2.5 | — |
| R1-F14 working record; external vault | R; D | 2.7, 2.6, F14: both await kadmos's open requests; the gap stays for every candidate | S6 |
| R1-F15 roles and runs | R | (a) `vault_auditor`, 2.7; (b) who starts runs, 2.6 and section 3; (c) skip rule in M2; (d) DF kind renamed, `statement_checker` reuse dropped | S9 in 5.1 (A2, full) |
| R1-F16 descendants partly known | R | 2.9; "Descendants" in each candidate; section 7 | — |
| R1-F17 unsupported statements | R | C6 row rewritten; nested specs and dated layouts no longer "seen" `[E9]`; KN follows D-005's layout and names the roadmap item; "nothing unverified is load-bearing" withdrawn for NE; DF's per-folder spec replaced by a script check; "path by rule" limited to live editions and `kadmos://` | 8.1 |
| R1-F18 `~` and `.` | R (moot) | 2.3: neither character is used | F3 lists what remains to test |
| R1-F19 Russian terms | R | 2.3; DF's premise withdrawn (5.4) | — |
| R1-F20 kind named `term` | P | 2.5, step 4 of 9.1: named as a decision frozen by the first note; not decided here, since D-005 and `kadmos-links` use the name | — |
| R1-KN-1 domain note | R | 5.1: domain has a handle; `bounded_context` is a checked string | a domain's description superseded: no note of the domain changes |
| R1-KN-2 `lineage` | R | field dropped; `show` derives the chain and "merged into" | S2 in KN |
| R1-KN-3 goal as decision | D | K0, KN, DF′ drawbacks; G10 "partly" | 8.2 |
| R1-NE-1 stem reuse | R | 2.3: closure only; stems never reissued; a key is a mnemonic | S3: "account" forbidden, later wanted again → another key |
| R1-NE-2 | R | as R1-F1; planner B's Lynkeus point is in 5.2 | — |
| R1-NE-3 item relations on editions | P | `bounded_context` uniform and checked; edition-named relations stay as a counted cost (class R) | 5.2 supersession: `identity_account_1` repointed |
| R1-NE-4 record note | R | one author (the main session); no paraphrase | 5.2 |
| R1-IS-1 shared homes | R | separate homes (5.3 table) | — |
| R1-IS-2 root as statement | D | root reduced to a title; consequences stated; IS stands only conditionally (section 7) | S2 on the need: it is in the statement now and has editions |
| R1-IS-3 "no body touched" | R | claim limited to targets that have roots | 5.3 worked statement (goal link) |
| R1-IS-4 silent target | R | code and cross-vault links target statements | S4 in IS′ |
| R1-IS-5 pointer and D-020 | D | stated in D-020's words; Q-I; fallback | — |
| R1-IS-6 root aliases | R | none | 5.3 root note |
| R1-DF-1 broad kind, D-043 | D | 5.4: no repair; D-043 would have to be opened (Q-F) | — |
| R1-DF-2 open question as record | R | NE's record note | 5.4 |
| R1-DF-3 names as claims | R | keys are topic mnemonics for invariants too; continuity by closure | S9 in DF′: same stem, `_2` |
| R1-DF-4 failure condition observed | D | 5.4, section 7 | — |
| R1-DF-5 no carrier for a domain | D | G5 "partly" | 8.2 |
| R1-CP-1 term links always judged | R | invariants are notes again; a term note is its definition | S3 in CP′ |
| R1-CP-2 failure condition observed | R | same; CP′ is a unit for requirements only | section 7 |
| R1-CP-3 acceptance untied | R | `^ac-<k>-<m>` | worked passage |
| R1-CP-4 goals in the domain note | R | goals are notes (NE-w) | worked passage |
| §4 item 3: kind × author, working record | R | section 3 (by arrangement); 2.7 | — |
| §4 item 6: S8 per candidate; S6 external vault | R | section 6 row S8; 2.6 | — |
| §4 item 7: a row per goal | R | 8.2 | — |
| §5 four drawbacks lost in synthesis | R | T13 → 2.3; Lynkeus refusing non-handle aliases → 2.3 and 5.2; product judgement loads the main context → section 3, A1; a spec per domain → 5.2 and 5.4 (a script check, no nested spec) | — |

### 11.2 Review 2

| Finding | Disp. | Where and how | Re-check |
|---|---|---|---|
| R2-F1 no smaller alternative | R | section 4 (K0); 2.11 causes; sections 7–8 measured with K0 as a column | S1, S2, S9 in section 6, column K0 |
| R2-F2 the script | R | 2.7: three classes, retirement rule, Lynkeus wins; counted in C8, C10 | S5 column KN |
| R2-F3 landing and the gate | R; P | 2.6: "landed" defined; per-profile table; S9 on the work profile; S5 with a supersession. The Git hook is the first form to test, not an established fact (F5) | 2.6 walks |
| R2-F4 anchor after a reword | R; X for one premise | Three reported states and `anchors: carry / move` declared by the successor. Rejected: "the anchor's path has simply stopped existing" — a `kadmos://` address has no retention root and resolves `stale` after burial `[E5]` | S2 step one: 0 code edits; S4: "to move" |
| R2-F5 frontmatter premise | R | 2.1 classes; A and T removed from every candidate; Q-A | S3, S9 |
| R2-F6 no signal | R | `health`; a number per candidate | the fixture's invariant left undecided for a month: counted with its age, shown to the owner by the next session that opens specification work |
| R2-F7 self-certified reword | R | 2.6: audit lists reword successors with the byte difference; a dependent's author may reject | S2 with the meaning change mislabelled |
| R2-F8 holders promised several times | R | section 3 counts per arrangement; "who is told"; auditor counted | — |
| R2-F9 mirror fields | R | dropped (2.4) | G4 on S1: relations are the body links |
| R2-F10 three display forms | R | 2.4 rule 2; fixtures corrected | worked notes |
| R2-F11 KN's mint | D | 5.1; bounded by the merge hook; step 5 of 9.1 | S5 column KN |
| R2-F12 placeholder | R | 5.1: invocation, matching, refusal, count | S1, S6 column KN |
| R2-F13 unreadable repoint | D | 5.1 drawbacks; C4 | — |
| R2-F14 challenge enforced by the challenged | R; D | section 3: the acceptance step shows the record or "no challenge run"; `health` counts. That one holder enforces it stays | S1 column NE |
| R2-F15 the lookup | R | 5.2 referent; C2 | — |
| R2-F16 record coverage rule | R | audited, not asked of Lynkeus yet | — |
| R2-F17 grammar as a one-way door | R | the grammar no longer uses `~` or `.`; remaining Obsidian checks are step 1 of 9.1 | — |
| R2-F18 root prose | D | as R1-IS-2 | — |
| R2-F19 quiet default | D | 5.3; `health` threshold | S9 column IS′ |
| R2-F20 reword cost in IS | R | `as_of` left alone across rewords; F6 restated | S2 step one, k = 8: 0 edits |
| R2-F21 Git comparison | R | dropped; anchors target statements | S4 |
| R2-F22 divided unit of meaning | R; D | the statement carries the whole meaning; the extra hop stays; Q-D asks about it | 5.3 worked statement |
| R2-F23 open question as verdict record | R | DF′ uses the record note; "S9 with no new kind" withdrawn | 5.4 |
| R2-F24 invariant names | R | mnemonic keys | S9 in DF′ |
| R2-F25 doors closed by DF | D | 5.4; step 5 of 9.1 | — |
| R2-F26 arrangement attached to DF | R | section 3; DF′ default A1 | 8.1 row C9 |
| R2-F27 CP against short notes and G4 | D | 5.5, section 7, Q-E. The suggested generated capability view is not adopted (it is a mechanism for other candidates, untried) | S1 column CP′ |
| R2-F28 code work per edition | R; D | code half removed by reported states; note links intrinsic | 8.3 |
| R2-F29 writer-kept keys | R; D | script-issued keys; contention intrinsic | S5 column CP′ |
| R2-F30 paragraph without links | R | each anchored paragraph links its own terms | worked passage |
| §3.1(b) arrangement belongs to no form | R | section 3 | — |
| §3.2 "CP is dominated on cost of change wherever code anchors exist" | X in part | After R2-F4's own repair, code edits are equal across forms (8.3); CP′ remains costlier on note links and contention. The block on CP is R2-F27, not cost | 8.3 |
| §3.2 IS dominated in option value by NE | P | adopted in section 7 with the caveat review 2 itself gives: the reserved-stem hedge is unverified | — |
| §4 order of commitment | P | 9.1; step 4's premise "the term kind has no landed note" holds for kadmos only `[E11]` | — |

---

## 12. Unverified, tentative, not done

**Unverified.** Anything about Lynkeus beyond what review 1 read in kadmos's specs: whether a
`pattern` word may contain `-`; whether a new kind may have no descriptor and no alias; every rule
marked new. Obsidian: completion by a word inside a file name, property links in backlinks, how a
link into `graveyard/` looks. That a Git hook can guard a vault on the work profile, and what
happens on a fast-forward merge. The descendant vaults themselves: `[E11]` rests on one request
note and on conformance vectors. That a root can be added later at a reserved stem.

**Tentative.** The separators `_` and `-` and the field name `spec_id` are my choice of a
D-006-safe carrier; the precedent is real, this spelling is not tested. `anchors: carry | move`
on the successor is my replacement for two removed fields. The reduced forms IS′, DF′ and CP′ are
my reductions after review; their planners might cut differently. NE-w / NE-n is my split. The
"reconsider when" numbers are proposals. Baseline frontmatter fields in the worked notes are
copied from the planners' specimens and were not checked field by field against
`.vault-spec.txtpb`; the notes were checked against this file's own rules and against D-006.

**Not done.** I did not re-read the repositories behind `E1`–`E18`; they are taken from review 1,
except three I looked at for this revision: the `requirement_id` pattern in
`requests/.vault-spec.txtpb`, the typed-id role in the root spec, and D-006's contract. No trial,
no measurement: every count in 8.3 follows from review 2's stated assumption. FPF: E.23 and A.7
were applied as the reviews apply them and as the brief describes them; I did not re-read their
text for this revision. No ranking and no recommendation, by instruction.

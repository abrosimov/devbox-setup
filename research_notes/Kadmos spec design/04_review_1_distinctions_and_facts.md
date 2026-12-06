# Review 1 — distinctions (FPF A.7) and factual conformance (stage 3 of 4)

Object: `03_consolidated_candidates.md` (shared base, KN, NE, IS, DF, CP), read in full, against
`00_owner_brief.md` (§7 binding) and `01_goals.md`. Independent of the author. Nothing is ranked
and no candidate is rewritten. Only this file was written.

**Marks.** `[V path]` verified by reading that file in this session · `[I]` my inference ·
`[U]` could not be checked here. Paths without a prefix are in `/home/user/kadmos`; `DS/` is
`/home/user/devbox-setup/roles/devbox/`. "03 §x" / "03:n" are sections / line numbers of the
candidates file.

**Severity.** *Blocking* — as written the candidate breaks an accepted decision the owner did not
open, contradicts brief §7, or makes a goal unreachable. Where a repair exists inside the candidate
I say "blocking as written, repairable". *Serious* — a conflation or factual error that changes
the comparison. *Minor* — the rest.

**FPF A.7 as applied** (Solution 5.1–5.10, checklist CC-A7.1–20, anti-patterns, one-page review
read in the vendored file). What it changed here: CC-A7.3 (an episteme does not act) and
anti-pattern 10 (carrier and episteme swap) are the tests behind F3, F6, F7, NE-1, IS-2, CP-1;
5.5 (episteme vs carrier vs source-currentness record) is the test behind "validity of a note vs
currency of its links" (F4, F6, IS-4); 5.3 (description / method / capability / work) is behind
F15; CC-A7.15 (specification use needs checkable claims and a named checking relation) is behind
F13 and CP-3.

---

## 1. Facts established that the author did not have

These help every candidate. Each was read in the repository.

**E1. What is editable in a landed note today.** Three things and nothing else: (1) *frontmatter,
all of it*, "under the specification of the note's directory"; (2) *location*, by a retention
move, the file name kept; (3) *link targets that follow a moved note* — "Only the target changes;
the link text and every other byte stay. A link is not added, removed or pointed at a different
note this way" `[V standards/landed-note-lifecycle.md § What may change in a landed note]`. No
rule singles out `aliases`: it is ordinary frontmatter, `PRESENCE_OPTIONAL` in the baseline
`[V .vault-spec.txtpb, baseline values "aliases"]`. In `graveyard/` and `archive/` "any registered
kind may land", the root field set is `OPEN`, and "bodies are immutable here whatever the live
directory allowed" `[V graveyard/.vault-spec.txtpb; .vault-spec.txtpb field_set]`.

**E2. A link in frontmatter may already be edited.** "A link in a landed body is not edited to
follow its target … A link in frontmatter may be edited, as frontmatter is"
`[V standards/kadmos-links.md § Resolution, last paragraph]`. So only the *body* repoint is new.
Repointing `uses`, `as_of`, `stated_by`, `confirmed_under` needs no new permission in kadmos.

**E3. What D-062 says.** Point 1: content immutable, "its frontmatter and its links are not".
Point 2: a body link "may be rewritten only so that it keeps resolving to the same note after that
note moved". Point 3: "A link is not added, removed or pointed at a different note this way. That
is a change of content and needs a successor note." Its overturn condition: "a link whose
rewritten target changes what the sentence around it says." Consequence: "Lynkeus must tell a link
that follows a move from an edit of the body" `[V decisions/2026/11/D-062-….md]`. Point 3 is the
*prohibition* the owner ruling lifts; the overturn sentence is, word for word, the S9 test.

**E4. Wikilinks inside kadmos are basename links**, so burial does not break them and does not
need point 2 at all; the only path-qualified wikilinks in the vault point at Katoptron evidence
files `[V grep over *.md: all hits under katoptron/…]`. A buried edition therefore still resolves
in Obsidian (to the graveyard file) provided basenames are unique `[I for Obsidian's behaviour]`.

**E5. A `kadmos://` address never contains the retention root**: "`<path>` is the target's active
path … without a retention root … A retention move does not change the address; resolution finds
the retained note" through `retained_from`, outcome `stale`, "reported and do not fail"
`[V standards/kadmos-links.md § Grammar, § Resolution; vectors "The target was superseded and
buried … expected: STALE"]`. So a code anchor on `requirements/REQ-12~1.md` keeps resolving after
burial; "id expands to path by rule" is sound for `kadmos://` links. For a *reader holding an id*
(S7) the rule yields the active path only; a buried edition is found by
`graveyard/<yyyy>/<mm>/<same file name>` `[V D-041 clause 2: "keeps its file name; its former
directory is not mirrored"]`.

**E6. Entry names.** The root spec admits `~` (0x7E) and `.` (0x2E) in file names and rejects
`" * / : < > ? \ |` and `# [ ] ^`, plus a trailing full stop or edge space
`[V .vault-spec.txtpb entry_names]`. "No character set has been checked against the Obsidian
application" `[V D-052 clause 4]`. Block ids with hyphens (`^put-is-idempotent`,
`^single-writer`) are in kadmos's own conformance vectors `[V standards/kadmos_links_vectors.txtpb]`
— CP's "block-anchor keys with a hyphen" is not an open point on the kadmos side.

**E7. D-006's contract restricts the characters of every alias.** "`aliases:` — список строк,
только латиница, цифры, дефисы и подчёркивания. Первый alias — каноничный entity ID (формат
`<TYPE>-<NNNN>` или `<TYPE>-<NNNN>-<slug>`)" `[V decisions/2026/06/D-006-cyrillic-aliases-banned.md
§ Последствия / Контракт]`. Space, `.`, `~` and `,` are outside it. In kadmos today 86 notes carry
`aliases`; every one has exactly one entry and every entry matches `[A-Za-z0-9_-]+`
`[V script over all *.md]`. Nothing in the root spec enforces the charset (the baseline declares
presence only) — it is decision text.

**E8. What the spec language is seen to declare for identifiers.** A `descriptor` has
`canonical_prefix`, `legacy_prefixes`, `decimal_width`, `retired_handles` and nothing else
`[V decisions/, open_questions/, vocabulary/, deliberations/ specs]`. A separate `pattern`
primitive on a *field* has one `separator`, `word_set`s, `last_word_set`, `word_lengths`
`[V requests/.vault-spec.txtpb requirement_id; .vault-spec.txtpb note_id]`. `unique … scope VAULT`,
`inverse` edges, `acyclic`, `cardinality`, `membership`, and `implications` keyed on
(property, value, kinds) with `requires` / `forbids` / `retention_state` are all in use
`[V same files]`. Every `target_kinds {}` is empty `[V]`. **Precedent the author missed:**
`external-feature-requirement` has no descriptor and no alias; its identifier is a declared field
(`requirement_id`) with a `pattern` `[V requests/.vault-spec.txtpb]`. An identifier carried by a
dedicated field, not by `aliases`, already exists in kadmos.

**E9. No nested directory spec exists.** `.vault-spec.txtpb` files are at the root and in
top-level directories only `[V find]`. Dated subdirectories inherit (stated in comments); a
subdirectory spec that *narrows* a field is not seen anywhere. The dated layout of live homes is
stated in comments, not declared; only `RETENTION_LAYOUT_YEAR_MONTH` for the retention roots is
declared `[V .vault-spec.txtpb retention; decisions/.vault-spec.txtpb comment]`.

**E10. An "answer note" is a `decision`.** `templates/open_question_answer_template.md` has
`subtype: decision`, `aliases: ["D-NNN"]`, H1 `# D-NNN: …`; an open question is "One undecided
question, answerable by a decision"; the question is archived "when *accepted* answers settle the
whole question" `[V both templates; .vault-spec.txtpb implication status=resolved]`. There is no
`answer` kind in the `admits` list `[V .vault-spec.txtpb]`.

**E11. Descendants already keep invariants and scenarios as separate numbered notes.** daidalos:
"`INV-00017`, replaced by `INV-00035`"; "`SC-00014` and `SC-00015`, replaced by `SC-00051` and
`SC-00052`" `[V requests/2026/11/29/daidalos/CAD-FR-32-….md § Anchors]`. nomos, in kadmos's own
vectors: `kadmos://nomos/invariants/INV-00007-single-writer.md#Statement`,
`specifications/SPEC-00003-store.md#^put-is-idempotent`, `terms/TERM-00042-invariant.md`
`[V standards/kadmos_links_vectors.txtpb]`. So at least: an invariant is a note of its own, the
handle is a 5-digit counter, a successor takes a *new* number, a scenario is a kind, and a
specification note with block-anchored statements is anticipated. The vectors are illustrations
`[I for how far they mirror the real vaults]`; the CAD-FR-32 passage is an observation at a named
commit. Unknown U3 / flip condition F7 is therefore partly settled, not open.

**E12. Planned work in kadmos the candidates answer differently.**
`roadmaps/note-kinds/requirement-and-adr-subtypes.md` plans *separate* functional and
non-functional requirement subtypes, "each a dated directory of notes, for example
`functional-requirements/YYYY/MM/<slug>/`"; `specification-subtype.md` plans "a directory that is
the specification, with its related notes living beside it" `[V both, status: planned]`. Roadmap
items are plans, not decisions.

**E13. Carriers the candidates lean on are still open requests.** CAD-FR-34 (agent working
records: home, kind, format) is `proposed`; it also asks "what freezes [a body] when the vault
lives outside that repository (CAD-FR-20)"; CAD-FR-20 (vault root may name an external directory)
is `proposed` `[V requests/2026/12/06/devbox-setup/CAD-FR-34-….md; D-065 Consequences]`. For a
link from code, `oikos` "is the vault of the code's own repository" `[V standards/kadmos-links.md
§ Grammar]`.

**E14. D-043, beyond its headline.** Clause 1: notes of a subtype "live in its subtree and nowhere
else" — a subdirectory under the home is inside the rule. Clause 4: "A directory that holds more
than one subtype today is outside this rule only until its subtypes are separated." Rationale: "If
subtypes could share directories, a move between them would be indistinguishable from a rename,
and a change of subtype could hide inside it." Cost accepted: "a larger number of narrower
subtypes and directories, and a rework of subtypes that are broad today. The `rule` subtype is the
known case" `[V decisions/2026/10/D-043-….md]`.

**E15. D-064, beyond its headline.** Rationale: "the validator compares landed bytes and needs no
per-subtype table of what may change"; CAD-FR-03 (per-subtype mutation policy) is rejected.
Clause 3: "References to the buried predecessor stay valid and are expected." Consequence: "No
live note, skill, template or instruction file asks a reader to read anything below `graveyard/`
or `archive/`." Overturn: "a retained note that is read as a current rule"
`[V decisions/2026/11/D-064-….md]`.

**E16. D-020, the clause that matters.** "No new state snapshot or hot pointer is created. A hot
pointer is a committed file whose live purpose is to name the latest state snapshot." "A derived
view may be added only for a named human or machine use and remains a projection rather than a
second source of truth" `[V decisions/2026/08/D-020-….md]`.

**E17. kadmos has an idiom for overriding one clause without superseding the decision.** D-041
"takes precedence over [D-028] … over its clause that …; D-028 remains the authority for
everything else"; D-054 "overrides clause 5 of D-040" `[V both]`. A repoint decision can use it.

**E18. Agent side.**
- `consistency_checker`: tools `Read, Grep, Glob, Bash`; model sonnet; description "Library-wide
  auditor … across all agent and skill definitions"; skills include `agent-builder`,
  `skill-builder`, `agent-communication` `[V DS/files/dot_ai/agents/consistency_checker.md]`. It
  has no Write/Edit tool but has a shell. It is not in the lean exclude list, but three skills it
  names are (`agent-builder`, `skill-builder`, `agent-communication`)
  `[V DS/defaults/main/core.yml:153-203]`.
- `domain_expert` and `domain_modeller` are deployed on lean; both name the lean-excluded skill
  `agent-communication` `[V agent frontmatter; core.yml]`. `technical_product_manager`,
  `implementation_planner`, `architect`, `formal_model_writer` and skill `tla-plus` are excluded
  `[V core.yml]`.
- `/techne-spec` does not exist; `/techne-think`, `/techne-options`, `/techne-domain-analysis`,
  `/techne-audit` do `[V DS/files/dot_ai/commands/]`.
- The modeller is skipped by rule: "Cynefin = `clear` AND < 5 entities → skip Domain Modeller"
  `[V commands/techne-domain-analysis.md:105]`; and "subagents cannot start subagents of their
  own" `[V same file:36]`.
- `SK/config` names `requirements/` `REQ-NNNNN` (TPM), `invariants/` `INV-NNNNN` (expert prose,
  modeller predicate — two authors), `scenarios/` `SC-NNNNN` (`bdd-spec-writer`), the dated layout,
  and the three-field anchor `[V DS/files/dot_ai/skills/config/SKILL.md:73-85]`.
- Readers of `domain_model.md` by name: agents `api_designer`, `code_reviewer`,
  `database_designer`, `formal_model_writer`, `implementation_planner`, `observability_engineer`,
  three `software_engineer_*`, `unit_tests_writer`; skills `agent-communication`, `tla-plus`,
  `workflow`; Codex `formal-model-writer.toml` `[V grep]`. `code_reviewer` already falls back to
  "requirement and scenario notes in the vault" when the model is absent `[V code_reviewer.md:252]`.
- `se_output.schema.json`: `invariants_implemented[].id` is a free string
  `[V DS/files/dot_claude/schemas/se_output.schema.json]`.
- `statement_checker` exists; its job is "statements against their sources (files, slide images,
  URLs)" `[V agent frontmatter]`.

---

## 2. Findings on the shared base (apply to every candidate unless said)

### R1-F1 — D-006's character clause is broken by the identifiers and labels placed in `aliases`
**Candidates:** NE, IS, DF, CP — *blocking as written, repairable*; KN — *minor*.
**Evidence.** 03:74-78 states as settled fact: "D-006 bans Cyrillic in `aliases` only … So a title
or a Latin label *after* the identifier in `aliases` is inside the accepted rule." The same note
says, three lines below the passage quoted, that aliases hold "только латиница, цифры, дефисы и
подчёркивания" and that the first alias has the format `<TYPE>-<NNNN>[-<slug>]` (E7). The worked
notes carry `"REQ-12~1"`, `"billing.account~1"`, `"billing.req.refund-window~1"`,
`"billing.spec.refunds~1"` (`~`, `.`), `"Refund within fourteen days"`,
`"Refund without support, statement 1"` (spaces, comma), and in KN `"billing account"` (space)
(03:378, 429, 670, 721, 966, 990, 1235, 1285, 1471).
**Which two things are merged.** "D-006 forbids Cyrillic" (its title) with "D-006's contract" (its
character set and first-alias format).
**What breaks.** C6 is a gate and D-006 is on the not-open list (`01_goals.md` §4). NE (8), IS (8),
DF (8), CP (8) each say D-006 is "kept"; with `~` and `.` in the first alias it is revised
silently. Section 7's line "none of the five breaks a decision silently" is false for this row.
**Repair (three ways, each with a price).** (a) Name D-006's character clause as revised by the
identifier decision and put it to the owner — he opened D-015 only. (b) Keep `aliases` inside
D-006 by carrying the composite identifier in a declared field with a `pattern`, as
`requirement_id` already does (E8), and let the basename equal that field; `aliases` is optional
in the baseline, so it may be absent — this loses Obsidian alias completion (Y4). (c) Choose
separators inside the charset (hyphen, underscore), which also removes F18. For KN: labels become
`billing-account`, or go.

### R1-F2 — The repoint rule is described as "extending D-062 point 3"; it lifts point 3, and three more landed texts say the opposite
**Candidates:** all — *serious*.
**Evidence.** B8 (03:109): "a kadmos decision extending D-062 point 3, and a successor of the
standard `landed-note-lifecycle`". Every candidate's (8) repeats "Extended: D-062 point 3" and
lists D-054/D-064 and D-065 as "kept". Facts E3, E2, E15: point 3 is the prohibition; the sentence
"A link in a landed body is not edited to follow its target" stands in `standards/kadmos-links.md`
(the standard D-065 points at); D-064 clause 3 says references to a buried predecessor "stay valid
and are expected", and B3 itself says that clause "stays true for *them*" (record kinds), i.e. not
for statement kinds.
**Merged.** "Extend" with "override"; "the standard that states the rule" with "all the texts
that state it".
**What breaks.** C6 as observed in section 7 undercounts: the decision must override D-062 point 3
and D-064 clause 3 (for the notes concerned) and needs successors of *two* standards
(`landed-note-lifecycle`, `kadmos-links`). Nothing here is forbidden — the owner ruled it — but
the list of revised decisions per candidate is wrong, identically, in all five.
**Repair.** One decision that "takes precedence over" D-062 point 3 and D-064 clause 3 in the form
kadmos already uses (E17), with D-062's own overturn sentence as the admission test (a repoint is
admissible when the sentence around the link still says what it said — that is the S9 verdict
"holds"); successors of both standards. State (E2) that frontmatter repoints need no new rule.

### R1-F3 — Two readings of brief §7 are used in one document
**Candidates:** all — *serious*.
**Evidence.** N2 (03:191) refuses designation fields in editable frontmatter because "Brief §7
admits link changes only" — the *whole-note* reading. The same document then relies on frontmatter
changes to landed notes that are not link repoints: `anchors_kept: <reason>` — free prose written
into a *buried* note (Y10, 03:178); `code_follows` and `pinned_to` — links *added*;
`confirmed_under` — a link *appended* (KN, CP); the IS root's `aliases` "Latin labels mirrored
from the live definition" (03:874), rewritten on every rename; plus the ordinary `status`,
`superseded_by`, `retention`, `retained_from` edits D-064 requires. Under the *body* reading
(E1: frontmatter is editable today) all of these are fine — and so are designation fields.
**Merged.** Note (carrier with frontmatter and body) with body; "a field that states content"
with "a field that keeps books".
**What breaks.** Either N2 falls (and the rename cost in section 7, DF's reason for "rename = new
stem", and the X8 axis all change), or Y10 / `confirmed_under` / `pinned_to` / the IS alias mirror
fall (and KN's, CP's S9 record and every candidate's answer to CAD-FR-32 go with them). Q3 asks
the owner about designation fields only; the same question decides both lists.
**Repair.** State one reading and ask Q3 in its general form: "the body is immutable except link
targets; which frontmatter fields are part of what the note states (change by successor) and
which are bookkeeping (editable)?" Then sort every proposed field into one of the two, per
candidate.

### R1-F4 — The "pin" outcome makes a live statement rest on buried text
**Candidates:** all (B9 outcome 3; `pinned_to` in KN, NE, CP; `keeps` in DF; a statement link in
IS; "retire → pin or successor" in every evolution table) — *serious, gate-relevant*.
**Evidence.** B9 (03:110): "holds only against the old statement → declared pin". E15: "No live
note … asks a reader to read anything below `graveyard/`", and D-064 is overturned by "a retained
note that is read as a current rule". A live requirement pinned to a buried definition tells its
reader that the buried definition is the meaning in force for that requirement.
**Merged.** Citation of a record (expected, D-064 clause 3) with reliance on a statement as
current (what burial exists to prevent). Also "superseded" with "ended": a pin to a *retired*
note relies on something declared no longer actual `[V D-059 title: the graveyard holds only what
is no longer actual]`.
**What breaks.** S9, third outcome; S2 "deliberately pinned"; retire rows. D-064 is not open.
**Repair.** "Holds only against the old statement" is a successor of the *dependent* that states
the relied-on meaning in its own words (`change: context`) — D-064 clause 1 lets a note restate a
buried one; the pin field then disappears for notes. Keep a pin only for record-like use, or name
D-064's consequence as revised and ask the owner. Code is a separate matter (CAD-FR-32, open).

### R1-F5 — Statement kinds vs record kinds is written as a permission; D-064 rejected per-kind mutation rules
**Candidates:** all (B3, LN1, LN2) — *serious*.
**Evidence.** B3 (03:99): a link from a record kind "is never repointed"; LN1 admits a body diff
"in a landed note of a statement kind". E15: D-064's rationale is that the validator "needs no
per-subtype table of what may change", and it rejects CAD-FR-03.
**Merged.** A rule Lynkeus checks (what bytes may change) with a rule a role follows (what must be
judged).
**What breaks.** The owner's ruling names no kinds. As written, kadmos gains exactly the per-kind
table D-064 declined, and a decision whose link to a buried standard someone repoints is a
violation in one kind and a duty in another.
**Repair.** Make the *permission* uniform (any landed body: a link target may move along the
`superseded_by` closure, nothing else) and the *obligation* per kind (a statement kind's stale
link is an unsettled dependency the author role must settle; a record kind's is a citation nobody
is asked to touch). Lynkeus checks the first by bytes and closure; LN2 reports the second.

### R1-F6 — "Found" (B9 step 1, LN2) catches links it must not and misses links it must
**Candidates:** all — *serious*.
**Evidence.** B9 (03:110): "every live statement-kind note with a link or relation to a buried,
superseded note that it does not declare as pinned". (a) Every successor's `supersedes` names a
buried, superseded note; so do `confirmed_under` (a history of verdicts — when TERM-031 is later
reworded, the entry names a buried note), NE's `distinct_from` after the other entry is reworded,
`former_ids`-like records. As phrased, LN2 reports them and B10 would repoint
`confirmed_under`, destroying the record. (b) It misses a target that was *archived* rather than
buried — a resolved open question (E10) — and a *retired* target with no successor
(`status: retired`, "buried and no successor", B7), which is "buried" but not "superseded".
**Merged.** Record *kinds* with record *fields* inside statement-kind notes; "superseded" with
"ended" and with "resolved".
**What breaks.** S9 detection in every candidate; G8 (LN2 is on every Lynkeus list).
**Repair.** Per kind, declare which fields are dependencies (scanned) and which are records
(exempt: `supersedes`, the S9 record fields); extend "found" to archived and retired targets, with
their own outcome (a retired target has no successor to repoint to: the dependent is restated or
retired).

### R1-F7 — Every worked requirement writes the state of another note into an immutable body
**Candidates:** all five examples (03:413-415, 705-707, 1009-1010, 1269-1271, 1510-1512) — *serious*.
**Evidence.** "Whether annual plans get the same window `[[OQ-007-…|is still open]]`, so this
demand speaks of monthly plans only and stays proposed." When OQ-007 is resolved it is archived,
not superseded (E10): the sentence becomes false, the link stays "current", S9 does not fire
(F6 b), and the body cannot be edited. "Stays proposed" also restates the frontmatter `status`,
which *is* editable — after acceptance the body contradicts it.
**Merged.** A design-time statement (the demand and its scope) with a run-time occurrence (the
state of a question, the status of this note on one day).
**What breaks.** G1(d) ("what is open" answered from the note) is met by a sentence that goes
false; S1 → every answered question costs a successor edition of each requirement that mentions
it, or leaves a false sentence in an accepted note. C4 counts do not include this.
**Repair.** The scope stays in the body in time-free form ("covers monthly plans; annual plans are
the subject of `[[OQ-007…|the question of their window]]`"); openness is read from the question's
own `status` and `blocks` (frontmatter, editable, already proposed in 03:298). The prose-link
standard (B1) needs the rule "a body does not assert another note's status or its own".

### R1-F8 — "Answer note" is treated as a kind; it is a decision with a `D` number
**Candidates:** shared base B3 and Y5/Y6; DF — *serious*; NE, IS — *minor*.
**Evidence.** B3 lists "a decision, open question, answer, deliberation, …" (03:99). DF (6):
"adds one open question and its answer (2 notes, 1 `OQ` number)"; DF (9): "LN6 only for the `OQ`
counter"; DF (7): "each judging role's verdict and reason is a sentence of the **answer note**
(the existing template)". Fact E10: the template yields a `decision` (`D-NNN`), accepted before
the question may be resolved. NE/IS (Y6): "every question to the owner and his answer are an
open-question note and its answer note".
**Merged.** A verdict on whether a note still holds, or an owner's reply, with a `decision`
("a choice among options at a time", B4).
**What breaks.** DF's cost row and Lynkeus list (two dense, hand-minted counters, `OQ` *and* `D`,
per meaning change — K7's exposure doubled, S5); DF's claim that S9 needs "no new kind" holds only
by putting revalidation verdicts into the decision series every reader of `decisions/` scans; one
decision note written by two judging roles has two authors; U8 (decision vs specification
statement) is blurred where B4 had it clean. For NE/IS every owner answer mints a decision.
**Repair.** Say it plainly and count it, or give the verdict its own record kind (NE's
`revalidation`) and leave open questions for questions.

### R1-F9 — B8's last clause changes more than a target
**Candidates:** all — *minor*.
**Evidence.** "a link that had no display text gains one equal to what it showed
(`[[old]]` → `[[new|old]]`)", said of "the body or … a frontmatter relation" (03:109). Applied to
a relation field it yields `uses: ["[[billing.account~2|billing.account~1]]"]`; the worked notes
do the sensible thing instead ("`uses` follows", 03:468, 777). In a body it makes the reader see
the old identifier over a link to the new note, and it adds bytes other than the target, against
the sentence it extends ("every other byte stay", E1).
**Repair.** Scope the clause to bodies, or drop it: B1 already forbids a bare link in running
prose, so a bare body link exists only "when the sentence is about the note" — a case where
repointing changes what the sentence says and D-062's overturn test (E3) refuses it.

### R1-F10 — Labels after the identifier in `aliases` (Y4) rest on nothing kadmos does today
**Candidates:** all; "load-bearing in KN" (03:172) — *serious for KN, minor for the rest*.
**Evidence.** E7: 86 of 86 notes have exactly one alias; D-006 forbids the space in
"billing account". 03:82-83 marks only "whether Lynkeus tolerates further entries" as unverified.
The root binds the typed-id role to the whole `aliases` property `[V .vault-spec.txtpb roles]`;
with a `descriptor` (prefix + width) on the kind and vault-wide uniqueness asked of typed ids
(LT), a second entry `"account"` shared by `billing` and `identity` is either a malformed handle
or a duplicate `[I — Lynkeus not read]`.
**What breaks.** KN's answer to the owner's remark on mute term counters is the placeholder flow
plus alias completion; without label aliases only the script half remains, and the human in
Obsidian is back to typing `TERM-007-…`.
**Repair.** Treat it as a demand on Lynkeus with its own row (not folded into "U2"), keep the
labels inside D-006's charset, and say what KN is without it.

### R1-F11 — Derived mirror fields (Y3): the derivation rule is incomplete, and D-020's clause applies to all of them
**Candidates:** all — *minor to serious (serious where "mirror = body links" is a Lynkeus check)*.
**Evidence.** (a) The rule "by the kinds of both ends" lists requirement → term / decision /
invariant / goal and invariant → term / requirement (03:296-297, 574-575). The worked notes also
link term → term (`payer`), term → domain (`[[billing]]`), requirement → open question, passage →
passage (`charging`), anything → domain goal block. KN's and NE's term notes carry no mirror for
the `payer` link while DF's definition does (`uses: ["[[billing.payer~1]]"]`, 03:1293). "Mirror
fields equal body links" (KN (9), NE (9)) cannot be checked until every pair has a field or an
exemption. (b) Only IS's `stated_by` is put to the owner under D-020 (Q8). E16 applies equally to
every committed mirror field and to label aliases duplicated from `preferred` / `admitted`
(KN 03:429-433): each is a committed projection that "remains a projection rather than a second
source of truth" only if something regenerates and checks it.
**Repair.** Complete the pair table (or say "links to kinds outside the table are not mirrored and
not checked"); widen Q8 to "are script-written, checked projections in frontmatter acceptable
under D-020?".

### R1-F12 — B1's display-text rule is not reconciled with "a note does not reproduce another note's prose"
**Candidates:** all; NE's `revalidation` note most — *minor*.
**Evidence.** `landed-note-lifecycle` § Content of other notes; D-064 clause 1 (no quoting,
restating or paraphrasing unless the predecessor is buried). CAD-FR-21 asks that the standard
"says whether display text counts as restating the linked note" `[V requests/2026/11/25/apme/…]`.
B1 claims to answer CAD-FR-21 "by decision" (03:97) without answering that item. NE's record
(03:765-774) paraphrases the *live* `billing.account~2` in `## Change` and quotes `INV-3~1` as
display text.
**Repair.** One sentence in the standard; in NE drop `## Change` (the two links say it) or accept
the paraphrase explicitly.

### R1-F13 — `change` has no value for "the note was wrong"; an evidence status sits on the statement
**Candidates:** all — *minor*.
**Evidence.** B7's list (03:108): new, reword, rename, meaning, split, merge, context, move.
D-064: "A fact correction follows the same path" — a correction would be filed as `meaning`. For
dependents the two are alike; for code they are opposite (a changed demand is new work, a
corrected one means what was built on it may be a defect). G6 asks the trace to say "what sort of
change it was". Separately, KN's `formal: prose/formal/checked` (03:288, from `SK/config`) stores
"checked" — a claim that a check was run — on the statement, with no link to the run: requirement,
check and evidence in one field.
**Repair.** Add `correction`; make `checked` derivable from something that names the check, or
drop the value.

### R1-F14 — The kind × author tables leave out kinds the roles are said to write, and lean on carriers kadmos has not decided
**Candidates:** all — *minor*.
**Evidence.** The expert writes "an analysis working record" (03:353, 638, 943); DF's analyst "one
analysis record per run"; D's parents had "a revalidation working record". None appears in a
kind × author row, and D-056 requires every note to have a declared kind. E13: the working
record's home and kind are an open request. NE S6 (03:800-801): "On a work machine the vault is
another repository" — E13: that arrangement is itself an open request (CAD-FR-20), and a code
anchor's `oikos` is the code's own repository, so `ariadne-kadmou[kadmos://oikos/requirements/…]`
does not address an external vault under the present standard.
**Repair.** Add the row, mark it "awaits CAD-FR-34"; mark the external-vault case as outside what
kadmos defines today (it is in F5 only as a hook question).

### R1-F15 — Role, agent definition and run on the agent side
**Candidates:** all — *minor*; KN, IS, CP, DF for the S9 run path — *minor to serious*.
**Evidence.** (a) Y8 gives `consistency_checker` "a vault scope" as "exists, deployed on lean, has
no write tool" (03:176). E18: its definition is the auditor of the agent library, it loads
library-building skills (two of them absent on lean), runs on a smaller model, and has a shell.
One agent definition would then carry two unrelated role descriptions; "read-only" is a property
of its instructions, not of its tools. (b) B9: the judge is "the role that authors the dependent's
kind". In KN, IS, CP (full profile) and DF the modeller's change must be judged by the product
role, held by another subagent; a subagent cannot start a subagent (E18). Which holder starts the
judging run, and which command carries the landing gate, is not said anywhere — the role is
named, the run is not. NE answers it (the main session holds the role). (c) B12 says the
vocabulary owner is "never skipped"; today the modeller *is* skipped by a command rule (E18), and
no candidate lists `/techne-domain-analysis` step 105 among the files that change. (d) DF reuses
`statement_checker` (statements against sources) for "unvalidated assumptions", and has both a
kind `statement` and an agent `statement_checker` that does not check `statement` notes.
**Repair.** A separate small agent or an explicit second section for the vault audit; one line per
candidate on who runs the S9 pass in the full profile; the skip rule in the migration list.

### R1-F16 — U3 is treated as wholly unknown; part of it is in kadmos
**Candidates:** DF, CP — *serious*; NE, IS — *serious*; KN — *minor*.
**Evidence.** E11. DF (14): "*Fails if* the descendants already keep invariants and glossaries as
distinct kinds (U3)". CP (14): "*fails if* … the descendants already keep one invariant per note
(U3)". F7 (03:1625) lists it as unknown with "the owner lists the kinds" as the test.
**What breaks.** For invariants DF's and CP's own failure condition is observed in daidalos.
For NE and IS: the grammar `^INV-[1-9][0-9]*~[1-9][0-9]*$` rejects `INV-00017`; a descendant
"extends, never redefines" and its landed files cannot be renamed (D-042), so a kadmos-shipped
`invariant` kind in that grammar cannot be adopted by daidalos for its existing notes — two
grammars for one kind name, or a different kind name. B5 ("no scenario kind") stands beside a
descendant that has `SC-NNNNN` notes with tests anchored to them. KN matches the observed shape
(5-digit counter, new number per successor), with one difference to check: the nomos vector shows
`invariants/` undated, KN and `SK/config` dated.
**Repair.** Move this from "unknown" to "partly known" in section 9 and in each candidate's
"fails if"; state per candidate what a descendant with `INV-NNNNN` notes does on adoption.

### R1-F17 — Statements in the comparison and the Lynkeus lists that the text or the repository does not support
**Candidates:** as named — *minor*.
- Section 7, C6 preamble: "none of the five breaks a decision silently" — see F1, F2, F4, KN-1,
  IS-1, DF-1.
- NE (9) and DF (9) list "a subdirectory inheriting and narrowing its parent's spec" /
  "a subdirectory pinning a field" under "*Seen in kadmos's own specs*". E9: not seen.
- KN (9) lists "the dated layout" as seen in specs. E9: declared for retention roots only.
- Section 7 C6 for KN: "D-062 point 3 only". KN also departs from D-005's consequence
  ("При наличии bounded contexts — подкаталоги `vocabulary/<context>/`" `[V D-005]`) by keeping
  `vocabulary/` flat with the domain "repeated in the slug by convention", and answers roadmap
  item `requirement-and-adr-subtypes` differently (one kind with a `kind` field vs separate FR /
  NFR subtypes, E12) — NE and CP are charged with their roadmap divergences, KN is not.
- Section 7 C7 for NE: "nothing unverified is load-bearing before adoption". NE-1 below (the
  string test for "successor") and F1 are load-bearing and unverified.
- DF (11): "M1 is the smallest (one kind, one directory spec…)" against DF (1): "the directory's
  spec pins `bounded_context`" — a spec file per domain folder, in a form not seen (E9).
- "Path by rule" (section 5 table, C3): true for the live edition and for `kadmos://` addresses
  (E5); an identifier copied from an old commit message (S7's case) usually names a buried
  edition, which is a two-level glob in every candidate.

### R1-F18 — Rendering and file-system behaviour of `~` and `.` beyond the one test proposed
**Candidates:** NE, IS, DF, CP — *minor, untested*.
**Evidence.** F3 (03:1621) proposes a scratch Obsidian vault. Not covered there: (a) GitHub's
Markdown treats text between two single tildes as strikethrough (GFM strikethrough extension,
"one or two tildes") `[I — from the GFM spec, not rendered here]`; a paragraph with two edition
links — every worked `## Demand` has two — would render with the words between them struck out in
GitHub's file and pull-request views, where wikilinks are plain text. (b) `REQ-12~1` has the shape
of a Windows 8.3 short name (irrelevant on macOS/Linux; relevant if a vault is ever checked out on
NTFS with short names on). (c) In IS a root has no suffix: `billing.<word>.md`. A concept whose
word is a file extension Obsidian knows (`pdf`, `png`, `csv`, `canvas`, `md`) gives a wikilink
`[[reports.pdf]]` that names an attachment `[I]`.
**Repair.** Add the three to the test list; (a) is settled by one pushed file.

### R1-F19 — The Russian-term case (T13, O10) is worked in KN only
**Candidates:** NE, IS, DF, CP — *minor*; DF — *serious for its stated premise*.
**Evidence.** KN (5): "A non-English preferred term goes in `preferred`; aliases stay Latin."
The other four say nothing; planner B had it as a drawback ("Latin-only aliases cannot hold a
Russian preferred term (T13)", `02_planner_B_prose_first.md:926`) and the synthesis dropped it.
In NE/IS/DF/CP the stem is `[a-z][a-z0-9-]*`, so for a concept whose preferred term is Cyrillic
the identifier's word is a transliteration or a gloss — a designation chosen by whoever mints, not
the preferred term. DF's reason for "rename = new stem" is that "identifier and folder listing
always show the current word" (03:1147): false in such a domain. B11's "display text against the
target's labels" and alias completion (Y4) have nothing Latin to match.
**Repair.** One paragraph per candidate; for DF, restate the premise.

### R1-F20 — The kind that states a concept is named `term`
**Candidates:** all — *minor*.
**Evidence.** `01_goals.md` §0 separates concept from term and warns about "the kadmos kind named
`term`". All five keep the name for the note that states a concept (in IS the kind `term` is the
*concept root* and the terms sit on `concept-definition`). No `term` note exists
`[V vocabulary/.vault-spec.txtpb comment]`, so the name is free to change now and frozen after the
first note.
**Repair.** Decide the name in M1, or record why `term` stays (D-005, `kadmos-links` § Terms
across vaults use it).

---

## 3. Per candidate

### 3.1 KN — Kept numbers

**R1-KN-1 — The domain note has no successor path.** *Blocking as written, repairable.*
Evidence: (2) "`domain` | `billing` (basename, no handle) | `domains/billing.md`"; (3) domain has
"`status`, succession"; every specification note carries `bounded_context: "[[billing]]"`
(03:266, 276, 290, 380). D-042 clause 3: "A path once held by a note is not taken by another
identity" `[V]`; burial keeps the file name (E1). A superseded `domains/billing.md` moves to
`graveyard/…/billing.md` and its successor cannot be `domains/billing.md`. Merged: the domain
(what persists) with the note that describes it (one landed carrier). Breaks: any change to a
domain's description (its neighbours, its users — G5) either cannot be made or renames the target
of `bounded_context` in every note of the domain, each a stale link under S9. Repair: give the
domain a handle like the other kinds, or make `bounded_context` a string from the set of domain
notes (NE's choice) and say Lynkeus must check it.

**R1-KN-2 — `lineage` uses one note's handle as the item's name.** *Minor (acknowledged in part).*
"`lineage` value — the handle of the first note of the chain" (03:263). `REQ-00012` in a commit
message then means either the buried first note or the item; KN's own S2 says "the number people
remember is not the number of the current note". After a merge the absorbed lineage has no live
note and no field says it ended rather than was forgotten ("at most one live note per lineage"
passes). Repair: a lineage value that is not a handle, or a derived "ended by merge into …" in
`show`.

**R1-KN-3 — A goal is a `decision`.** *Minor (shared with DF).* (3): "what a requirement serves is
a `decision` note that records the goal and its measure"; B3 makes decisions record kinds, kept as
written; B4 defines a decision as "a choice among options at a time". A goal with a measure is a
standing statement that must be kept current; here it can change only by a superseding decision,
and the derived relation cannot tell `serves` from `rests_on` (KN admits the second half).

**Gate.** Not clean as written: KN-1 (D-042), F1 in its minor form (space in a label), F2, F4, F5
shared; D-005's consequence and one roadmap item are departed from without being named (F17).
**Unverified assumptions, by load.** LN6 with rewrite at landing — load-bearing (stated). Label
aliases tolerated by Lynkeus and by D-006 — load-bearing for the answer to the owner's remark
(F10). Handle uniqueness across retention roots — load-bearing for `show`. Property links in
Obsidian backlinks — moderate. Descendant shape — now partly supported (E11).
**Examples.** Internally consistent with KN's own rules (handle, slug, dated path, mirror of the
two decision and two term links, `confirmed_under` after the meaning change). Exceptions: the
term note's `payer` and `[[billing]]` body links have no mirror and no stated exemption (F11); the
OQ sentence (F7).
**S9 walk.** All points of brief §7 answered. Weak points: the reason for "holds" lives in a
commit message only; `confirmed_under` is caught by its own "found" rule (F6); who starts the
product role's run in the full profile is not said (F15).

### 3.2 NE — Named editions

**R1-NE-1 — "Everything before `~` is the item" fails when a word is used again, and the string
test for "successor" follows it.** *Serious.* Evidence: (1) "everything before `~` is the item";
(7) "*Found*: a live statement-kind note that names an edition while a later edition of the same
stem is live — a pattern over file names, no chain walk"; LN1 here means "'a later edition of the
same stem, or a declared successor' — a string test" (03:530, 598-610). NE's own S3: once
"account" is forbidden, `billing.billing-account~1` supersedes `billing.account~2`. The stem
`billing.account` is then vacant *as a word* but its paths `…~1`, `…~2` are held for ever (D-042
clause 3, "the check covers the whole history"). If billing later needs a concept called
"account", it is either refused, or minted as `billing.account~3` — and then the pattern reports
old links to `~2` as superseded by `~3`, and the string test admits repointing them to a different
concept. The same holds for a *retired* stem, and for `REQ-13` if the stand-in script mints
"against the default branch" by listing the live home only (a retired `REQ-13~1` lies in the
graveyard). Merged: term (a word, reusable) with identifier of the item (must never be reused);
"a later edition of the same stem" with "reachable through `superseded_by`". Breaks: S9 detection
and LN1 soundness; S3; D-042 if the script lets the path be retaken. Repair: staleness and LN1 are
defined on the `superseded_by` closure only (the pattern is a fast pre-filter); the mint and the
name check look at live homes *and* retention roots; a burnt stem is refused, so the grammar needs
a disambiguator for a reused word — which means the stem is a mnemonic, not the word.

**R1-NE-2 — F1 applies in full.** *Blocking as written, repairable.* (8): "it stays the first
entry of `aliases`, so the typed-id role and D-014 are unchanged" — D-014 yes, D-006 no. Planner
B's "Lynkeus refusing kinds whose `aliases` are not handles `[U2]`"
(`02_planner_B_prose_first.md:931`) is absent from NE's "Unverified" list.

**R1-NE-3 — Relations between items ride on edition targets.** *Minor (cost acknowledged, cause
not named).* `distinct_from: ["[[identity.account~1]]"]`, `serves: ["[[goal…~1]]"]`, `refines`,
`broader`, `part_of` relate items but name editions; a reword of *identity*'s entry makes
*billing*'s homonym guard stale, a reword of a goal makes every requirement's `serves` stale.
`bounded_context` avoids this by being a string — so the same candidate uses two carriers for
item-level relations, and the string one is unchecked: "plain strings from the closed set of
domain notes" (03:537) has no row in NE (9). The field is also a list on a requirement and a
scalar on a term (03:671, 722).

**R1-NE-4 — The `revalidation` note.** *Minor.* F12 (paraphrase of a live note). It is described
as written by several roles ("each judging role adds one sentence per dependent") — one note, many
authors, before landing; `authorship` and `run` then name one of them.

**Gate.** Not clean as written: F1 (D-006). Otherwise the revisions are named, with F2's
correction.
**Unverified assumptions, by load.** `~` and `.` in basenames in Obsidian — load-bearing (stated),
plus GitHub rendering (F18). Lynkeus accepting a non-descriptor first alias — load-bearing,
unstated. Nested spec narrowing a field — light (a script can check). Alias completion — moderate.
Hooks on an external vault — load-bearing for "no curator between writer and vault", and the
external vault is itself undecided (E13). The main session holding the posture — stated.
**Examples.** Obey NE's grammar, flat paths, H1-as-title, mirrors for requirement links. The
record note's path and frontmatter fit (2) and (3). Exceptions: F1 (alias characters), F7, F11
(term note has no mirror for `payer`), NE-3 (two shapes of `bounded_context`).
**S9 walk.** Complete against brief §7, and the only one where the holder that judges is named for
both profiles. Soundness of "found" and of LN1 depends on NE-1.

### 3.3 IS — Items and statements

**R1-IS-1 — Two kinds share each home.** *Blocking as written, repairable.* (3): "Two kinds share
a home (D-043 is one home per kind; `deliberations/` already holds three)". E14: D-043 clause 4
treats a multi-subtype directory as a temporary exception "only until its subtypes are separated",
and its rationale is that sharing lets "a change of subtype … hide" inside a rename. `requirements/`
holding `requirement` and `requirement-statement` is exactly a directory where a note's subtype
could change without a move. `deliberations/` is a composite directory decided on its own
(D-035); it is not a general licence. Repair: separate homes (`requirement_statements/`, …); the
path rule survives — the home is still a function of the id's shape (suffix or none).

**R1-IS-2 — The root is the item's carrier *and* an immutable statement.** *Serious.* (3): root
body = "the need in a few sentences" / "what is being pointed at, by one example and one
counter-example"; (2): "A root's identifier never changes"; (6): "a changed *need* is a new item".
A root has no editions and its body is landed, so it cannot be reworded or corrected at all
without a new identifier — the property IS sells ("one address per requirement for the whole life
of the product") holds only while nobody needs to fix a sentence in a root. The worked concept
root says "A company with one sign-in and two cards has two of them" (03:1042); after the worked
redefinition (an account is the record of one contract) nobody is asked whether that example
still holds, because a root is outside the `as_of` procedure. Merged: item (what persists) with a
statement about it (which can become false). Breaks: S2 for the root, S9 (a dependent that is
never found), G6. IS lists "roots written as empty stubs" as a *failure*; under immutability the
stub is the only root that cannot go wrong. Repair inside IS: the root carries no claim (title and
frontmatter only) and the need becomes a statement kind with editions — which removes the reason
given for the split in "holds together because", or accept frozen roots and say so.

**R1-IS-3 — "No body touched" is contradicted by the worked notes.** *Serious.* (6) reword:
"**no body touched**"; (7): "Its body links are untouched and still correct, because they name
items"; merge is "the one place B8 is used in bodies"; section 7 C4: "**0 bodies**". But `goal`,
`domain` and `term-mapping` have no root ("single notes with `~n`, as NE", 03:859), and the root
example's own body links `[[goal.fewer-support-contacts~1|we want fewer of those]]` (03:976); the
statement links a decision by its full basename. A reworded goal, a superseded decision or a
changed domain note makes those body links stale and repointed as in NE. `as_of` "is filled by
the script with the live statement of every *root* the body links" (03:884), so these links are in
neither mechanism's list. Repair: correct the claim to "no body touched for requirement, invariant
and concept targets", and say which procedure covers the rest.

**R1-IS-4 — A target that follows silently is what D-065 chose a path to avoid, and nothing
replaces the signal across vaults.** *Serious.* E-fact: "A path was chosen over a bare handle
because a retained target is exactly the drift a dependency update should surface, while a handle
would resolve silently" `[V D-065 Rationale]`. An anchor or a `kadmos://dep/requirements/REQ-12.md`
link on a root resolves `resolved` for ever; on a lock change Lynkeus "reports each link whose
outcome changed" — none does. Inside the vault IS moves the signal to `as_of`; from code it
proposes a Git comparison (new); from another vault there is no `as_of` and nothing is proposed.
IS lists D-065 under "Kept". Repair: name the tension in (8); state that cross-vault and code
references to a root carry no drift signal, or require them to target statements.

**R1-IS-5 — What the pointer is, in D-020's words.** *Minor (the author raised it; this is the
text).* E16: a hot pointer is "a committed file whose live purpose is to name the latest state
snapshot". `stated_by` / `defined_by` are committed fields whose purpose is to name the latest
statement. Not literally the retired thing; the same mechanism. If the root's body is emptied
(IS-2), the root's *only* live purpose is the pointer and the analogy becomes exact.

**R1-IS-6 — The root's label aliases.** *Minor.* "Latin labels mirrored from the live definition"
(03:874): a non-link frontmatter value rewritten on every rename (F3), a second copy of the
designations (F11), in characters D-006 limits (F1).

**Gate.** Not clean as written: IS-1 (D-043), F1 (D-006), IS-4 (D-065's reason, unnamed).
**Unverified assumptions, by load.** Writers choosing item or statement correctly — load-bearing
(stated). A need staying stable — load-bearing, and stricter than stated (IS-2: it must also never
need rewording). The owner's reading of D-020 — load-bearing (stated). The Git comparison for
anchors — load-bearing for code. Obsidian resolving suffix-less dotted names (F18c) — light.
**Examples.** Root and statement obey (2) and (4) for requirement and concept links. Exceptions:
IS-3 (edition link in a root body), F1, F7, the definition's and statement's frontmatter are given
only in part, so "`as_of` covers every root the body links" cannot be checked on the page for the
definition.
**S9 walk.** Complete against brief §7 for dependents inside the vault; the record is the `as_of`
edit, which needs no new permission (E2). Not covered: roots as dependents (IS-2), links to
root-less kinds (IS-3), cross-vault dependents (IS-4). The doubt is invisible in prose (stated).

### 3.4 DF — Domain folders

**R1-DF-1 — One broad kind with a `job` field is the shape D-043 calls debt.** *Serious; silent
in (8).* (8): "*Kept:* D-043/D-056 by having one kind"; only D-007 is called strained. E14: D-043
accepts "a larger number of narrower subtypes" and names the broad `rule` subtype as the case to
split; its reason is that a change of subtype must not hide. In DF required fields, body sections,
the author role, the admissible link targets and the identifier grammar all follow `job`
(03:1144, 1155-1158, 1196-1198, 1211-1213): `job` is the kind in everything but the declaration.
Section 11 notes that `job` "is deliberately not called a kind" — that is the conflation, kept on
purpose. What breaks: the checks kadmos gets from kinds (home, closed field set per kind, typed
edge targets) are re-asked of Lynkeus as new capabilities (N11), and G7's table is met "per `job`
only" (admitted). Repair: none inside DF that keeps "one folder per domain" — separate kinds mean
separate homes (D-043). The candidate should carry D-043 next to D-007 as strained and let the
owner see it.

**R1-DF-2 — S9 on open questions costs a decision per change and blurs U8.** *Serious.* F8 in
full: two counters, a `decision` per revalidation, several roles writing one decision. DF's
advantage "S9 runs on a kind, a template and a lifecycle that exist today" is true of the
carriers and wrong on the count ("2 notes, 1 `OQ` number"). Also unverified: "question and answer
land together, resolved" puts a note into `archive/` that was never active on the default branch,
with a `retained_from` path it never held there `[I; D-041 clause 3 defines the value as the path
"the note had when it was last active"]`.

**R1-DF-3 — Names of invariants are claims, so the stem is not the item.** *Minor to serious.*
(2): "A demand's name is a topic mnemonic, not a claim"; the worked invariant is
`billing.inv.account-has-one-payer~1` and its S9 successor is
`billing.inv.charge-names-one-payer~1`, "a new stem because the claim in the name changed"
(03:1325). For invariants every meaning change, and for requirements every split (S4: "two new
stems"), ends the stem; "changed-since is visible as `~1` while `~3` is live" (S2) then does not
apply, and continuity is the `supersedes` walk that section 7 C2 credits DF with avoiding
("As NE"). With NE-1 (word reuse) this is the same root cause: the name is a designation.

**R1-DF-4 — Its own failure condition is observed.** *Serious.* F16 / E11: daidalos keeps
invariants and scenarios as kinds of their own. "Then this merges what they separate, against
'extend, never redefine' in spirit" (DF's words) is no longer hypothetical for invariants.

**R1-DF-5 — No carrier for what a domain is.** *Minor.* "There is no domain note: opening a domain
is a decision note and a directory" — the description of a domain (what it covers, its
neighbours) is then a record kept as written (B3), and G5's "how it relates to the same word in
another domain" has the mapping statement but no place for the domain itself. F19 for the premise
about current words.

**Gate.** Not clean as written: F1 (D-006); DF-1 (D-043's direction) unnamed; F8.
**Unverified assumptions, by load.** An edge constrained by a property of its target —
load-bearing (stated). Implications keyed on `job` — supported by the seen form (E8), so lighter
than the candidate fears; sections by `job` — not seen. Descendants not separating kinds —
refuted for invariants (E11). Merged analyst keeps quality — stated. A spec file per domain
folder — not seen (E9), light.
**Examples.** Obey the path rule and the middle-segment rule; the definition carries the `uses`
mirror the other candidates' term notes lack. Exceptions: F1, F7, DF-3 (the invariant name), and
the S9 text counts one counter where the template mints two.
**S9 walk.** Complete against brief §7. "Undecided" is the best-defined of the five (membership in
the `blocks` of an open question). Cost and kind of the record misdescribed (DF-2).

### 3.5 CP — Capability passages

**R1-CP-1 — "Judgement only where a statement actually changed" does not hold for links to
terms.** *Serious.* (5): "the invariants of a concept live in its own entry under
`## Always true`"; (7): the stale report is split into "links whose key survives unchanged or
reworded, and links whose key is gone or whose term changed meaning". The usual link to a term is
to the whole note (`[[billing.account~1|account]]`, 03:1491) — it has no key. Any change to any
invariant of the concept is a new edition of the term note, whose `change` is "the coarsest sort
in this edition" (03:1403). So an invariant change marks the edition `meaning` and every passage
that merely uses the word is "term changed meaning → judged", although the definition paragraph
is byte-identical; conversely the definition paragraph has no key by which the tool could show it
unchanged. Merged: a concept's definition with the invariants about it, in one carrier with one
`change` value. Breaks: the advantage stated in (14) and in section 7 C4 ("judgements only for
links to keys that changed, by computation"); S3; S9 load on the most-linked notes of the vault.
Repair: key the definition paragraph and classify whole-note links to a term by that key; or keep
invariants as notes (which E11 also suggests).

**R1-CP-2 — Its own failure condition is observed.** *Serious.* F16 / E11: "the descendants
already keep one invariant per note (U3)" — daidalos `INV-00017` → `INV-00035`.

**R1-CP-3 — A demand and its acceptance are tied by nothing.** *Minor.* `^req-1`, `^req-2` and
`^ac-1`, `^ac-2` correspond by equal numbers in the example only; after `^req-1` is retired for
`^req-3` the text does not say what happens to `^ac-1`. LN4 ("the section is non-empty") cannot
tell that each demand has a way to be known met (G4; CC-A7.15: a requirement, its acceptance item
and the checking relation are three things). Repair: the acceptance paragraph links the demand's
block, or shares its key by rule.

**R1-CP-4 — Goals inside the domain note.** *Minor.* `[[billing~1#^goal-1|…]]` (03:1506): every
change to the domain note (a new goal, a new neighbour) is a new edition and makes every link to
any goal of the domain stale — the passage problem repeated on the note every passage of the
domain cites.

**Gate.** Not clean as written: F1 (D-006). The D-015 extension to block-anchored identifiers is
named. E6 closes its doubt about hyphens in block ids; E5 confirms that `#^key` from `kadmos://`
is in the standard and the vectors (implementation unread).
**Unverified assumptions, by load.** Paragraph comparison — load-bearing (stated), and it compares
bytes only. A bulk repoint tool — load-bearing (stated). The bound on passage size — stated.
Descendants — refuted for invariants (E11).
**Examples.** Obey the grammar, the body shape of (3) and the anchor rules; the supersession text
uses `replaced` as defined. Exceptions: F1, F7 (`## Open` states a question's status; "the passage
stays proposed"), F11 (passage → passage and passage → goal-block links have no mirror rule),
CP-3.
**S9 walk.** Complete against brief §7; the class is computed per link, with CP-1's hole for
whole-note term links. One undecided link marks the whole passage (stated).

---

## 4. Wholeness against `01_goals.md` §7 (items 1–9)

All five contain items 1–9 in some form. Thin spots:
- Item 3 (kind × author × profile): present as a sentence in KN, NE; as a table without the
  author-per-kind row in IS, DF, CP ("Each author role works …"); every table omits the working
  record (F14). DF states that the cell is doubled per kind.
- Item 6 (scenarios): S1–S9 are worked; S8 is one or two lines in each and says "as (11)" in IS —
  G9's check ("after every step each consumer still finds its glossary, invariants and
  requirement ids") is answered by the shared skeleton, not per candidate. S6 for an external
  vault is asserted (NE) on a form kadmos has not decided (E13).
- Item 7 (a row per goal G1–G10 with reached / partly / traded): absent. Section 7 has rows per
  characteristic C1–C13 only. This item of the "whole candidate" definition is unmet for all five.
- Item 8 (U5 under each reading): superseded by brief §7; fine.

## 5. What I could not check

- Lynkeus (`vault.v0` semantics): whether the typed-id role tolerates several aliases or a
  non-descriptor first alias; whether a nested directory spec may narrow a field; any N row.
- Obsidian: `.` and `~` in basenames, alias completion, property links in backlinks, a wikilink
  whose text ends in a known extension. GitHub's rendering of single tildes was inferred from the
  GFM specification, not rendered.
- The descendant vaults themselves; E11 rests on one request note and on conformance vectors.
- Whether Claude Code hooks can guard a vault outside the session's project (F5 of the candidates).
- `sections` in the katoptron spec and the count "10 piped links" were not re-read.
- The four planner files were not read in full: I read their drawback paragraphs only, to test for
  loss in synthesis. Found dropped: T13 (planner B), "Lynkeus refusing kinds whose `aliases` are
  not handles" (planner B), "product judgement loads into the main context instead of an isolated
  one" (planner D, D1), "three directories and three specs per domain" (planner C, CA — becomes a
  spec file per domain folder in NE and DF, uncounted).
- No STR.18 or E.23 judgement — the second reviewer's lens.

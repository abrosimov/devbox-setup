# Review 1 — distinctions (FPF A.7) and factual conformance (stage 3 of 4)

Kind: reviewer's findings — an independent reviewer's statements about the candidates as the
synthesis wrote them; no decision, no ranking; a "repair" is a proposal to the author. Use: what
the repositories say on the points the design rests on (section 1), and which findings still
bind a choice (sections 2–3).

Object reviewed: `03_consolidated_candidates.md`, against `00_owner_brief.md` (§ 7 binding) and
`01_goals.md`; now `git show 6800482:"research_notes/Kadmos spec design/03_consolidated_candidates.md"`.

Spent findings: `05_revised_candidates.md § 11` — every `R1-…` id resolves there to its
disposition and the place of the repaired text. The findings kept below still bind; the verdicts
resting on them are in `06_acceptance.md § 1.1`. The review as written:
`git show 6800482:"research_notes/Kadmos spec design/04_review_1_distinctions_and_facts.md"`.

**Marks.** `[V path]` verified by reading that file in the review session · `[I]` the reviewer's
inference · `[U]` could not be checked. Paths without a prefix are in `/home/user/kadmos`; `DS/`
is `/home/user/devbox-setup/roles/devbox/`.

**Ids.** `E1`–`E18`: section 1. KN, NE, IS, DF, CP: the five consolidated forms,
`03_design_space.md § 2`. K, G, S, T, C, U: `01_goals.md` § 2.1, § 3, § 3, § 5, § 6, § 1.5; S9:
`00_owner_brief.md § 7`. "Flip condition F-n": `05_revised_candidates.md § 9.2`.

**Severity.** *Blocking* — as written the candidate breaks an accepted decision the owner did not
open, contradicts brief § 7, or makes a goal unreachable ("repairable" where a repair exists
inside the candidate). *Serious* — a conflation or factual error that changes the comparison.
*Minor* — the rest.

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
presence only) — it is decision text. The contract speaks of `aliases` and of nothing else: an
identifier carried in a declared field (E8) is outside it, whatever its characters
(`06_acceptance.md § 2.0`, «Три написания составного идентификатора»).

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

**E11. One descendant already keeps invariants and scenarios as separate numbered notes.** daidalos:
"`INV-00017`, replaced by `INV-00035`"; "`SC-00014` and `SC-00015`, replaced by `SC-00051` and
`SC-00052`" `[V requests/2026/11/29/daidalos/CAD-FR-32-….md § Anchors]` — an observation at a named
commit. So in daidalos an invariant is a note of its own, the handle is a 5-digit counter, a
successor takes a *new* number, and a scenario is a kind. kadmos's conformance vectors add no
observation of any descendant: they are illustrations, and of the three addresses this fact first
cited as nomos's only `kadmos://nomos/invariants/INV-00007-single-writer.md#Statement` is under
`nomos`; `specifications/SPEC-00003-store.md#^put-is-idempotent` is under `oikos` and
`terms/TERM-00042-invariant.md` under `fpf` `[V standards/kadmos_links_vectors.txtpb lines 14, 21,
203; `06_acceptance.md § 1.3` for `TERM-00042`]`. The vectors show only that the standard
anticipates a specification note with block-anchored statements. Unknown U3 / flip condition F7 is
therefore settled for daidalos's invariants and scenarios and open for every other kind and
descendant.

**E12. Planned work in kadmos the candidates answer differently.**
`roadmaps/note-kinds/requirement-and-adr-subtypes.md` plans *separate* functional and
non-functional requirement subtypes, "each a dated directory of notes, for example
`functional-requirements/YYYY/MM/<slug>/`"; `specification-subtype.md` plans "a directory that is
the specification, with its related notes living beside it" `[V both, status: planned]`. Roadmap
items are plans, not decisions.

**E13. Carriers the candidates lean on are still open requests.** CAD-FR-34 (agent working
records: home, kind, format) is `proposed`; it also asks "what freezes [a body] when the vault
lives outside that repository (CAD-FR-20)"; CAD-FR-20 (vault root may name an external directory)
is `proposed` `[V requests/2026/12/06/devbox-setup/CAD-FR-34-….md; D-065 Consequences]`. Until
CAD-FR-34 is answered the working record has a temporary home inside the vault, not none
(`06_acceptance.md § 1.3`, read from `SK/config` and the root spec). For a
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
**Evidence.** The candidates put composite identifiers with `~` and `.` (`"REQ-12~1"`,
`"billing.account~1"`) and labels with spaces and commas (`"Refund within fourteen days"`; in KN
`"billing account"`) into `aliases`, on the statement that "D-006 bans Cyrillic in `aliases` only".
E7: the contract limits every alias to Latin letters, digits, hyphens and underscores and fixes the
format of the first one.
**Which two things are merged.** "D-006 forbids Cyrillic" (its title) with "D-006's contract" (its
character set and first-alias format).
**What breaks.** C6 is a gate and D-006 is on the not-open list (`01_goals.md § 4`). With `~` and
`.` in the first alias it is revised silently.
**Repair (three ways, each with a price).** (a) Name D-006's character clause as revised by the
identifier decision and put it to the owner — he opened D-015 only. (b) Keep `aliases` inside
D-006 by carrying the composite identifier in a declared field with a `pattern`, as
`requirement_id` already does (E8), and let the basename equal that field; `aliases` is optional
in the baseline, so it may be absent — this loses Obsidian alias completion. (c) Choose separators
inside the charset (hyphen, underscore), which also removes R1-F18.
**Now.** Spent as a defect. The three ways became the owner's choice of spelling:
`06_acceptance.md § 2.0`, «Три написания составного идентификатора», and В1 in `06 § 5`. That
section corrects way (c): with the identifier in a declared field (b), D-006 does not limit its
characters (E7); (c) is a choice of spelling, not a requirement of D-006.

### R1-F10 — Labels after the identifier in `aliases` rest on nothing kadmos does today
**Candidates:** all; load-bearing in KN — *serious for KN, minor for the rest*.
**Evidence.** E7: 86 of 86 notes have exactly one alias; D-006 forbids the space in
"billing account". The candidates marked only "whether Lynkeus tolerates further entries" as
unverified. The root binds the typed-id role to the whole `aliases` property
`[V .vault-spec.txtpb roles]`; with a `descriptor` (prefix + width) on the kind and vault-wide
uniqueness asked of typed ids, a second entry `"account"` shared by `billing` and `identity` is
either a malformed handle or a duplicate `[I — Lynkeus not read]`.
**What breaks.** KN's answer to the owner's remark on mute term counters is the placeholder flow
plus alias completion; without label aliases only the script half remains, and the human in
Obsidian is back to typing `TERM-007-…`.
**Now.** The labels were dropped; what binds is KN without them — a drawback of KN and one side of
the owner's question В1: `06_acceptance.md § 1.1` (row KN, condition 2), `06 § 5`.

### R1-F12 — The display-text rule is not reconciled with "a note does not reproduce another note's prose"
**Candidates:** all — *minor*.
**Evidence.** `landed-note-lifecycle` § Content of other notes; D-064 clause 1 (no quoting,
restating or paraphrasing unless the predecessor is buried). CAD-FR-21 asks that the standard
"says whether display text counts as restating the linked note"
`[V requests/2026/11/25/apme/…]`. The candidates claim to answer CAD-FR-21 "by decision" without
answering that item.
**Repair.** One sentence in the standard.
**Now.** Binds as a dependency: the sentence is proposed in `05_revised_candidates.md § 2.4`
rule 4 and is kadmos's to decide.

### R1-F14 — The kind × author tables leave out kinds the roles are said to write, and lean on carriers kadmos has not decided
**Candidates:** all — *minor*.
**Evidence.** The expert writes "an analysis working record"; DF's analyst "one analysis record
per run"; planner D's forms had "a revalidation working record". None appears in a kind × author
row, and D-056 requires every note to have a declared kind. E13: the working record's kind and
permanent home are an open request. The candidates also say "on a work machine the vault is
another repository" — E13: that arrangement is itself an open request (CAD-FR-20), and a code
anchor's `oikos` is the code's own repository, so
`ariadne-kadmou[kadmos://oikos/requirements/…]` does not address an external vault under the
present standard.
**Now.** Binds as a dependency on CAD-FR-34 and CAD-FR-20: `05 § 9.2` F14 and В6 in
`06_acceptance.md § 5`. The working record is not homeless meanwhile (E13).

### R1-F16 — U3 is treated as wholly unknown; part of it is in kadmos
**Candidates:** DF, CP — *serious*; NE, IS — *serious*; KN — *minor*.
**Evidence.** E11. DF and CP each name "the descendants already keep invariants (one per note) as
distinct kinds" as their own failure condition; flip condition F7 listed it as unknown.
**What breaks.** For invariants that condition is observed in daidalos. For NE and IS: a grammar `^INV-[1-9][0-9]*~[1-9][0-9]*$` rejects `INV-00017`; a descendant "extends,
never redefines" and its landed files cannot be renamed (D-042), so a kadmos-shipped `invariant`
kind in that grammar cannot be adopted by daidalos for its existing notes — two grammars for one
kind name, or a different kind name. "No scenario kind" stands beside a descendant that has
`SC-NNNNN` notes with tests anchored to them. KN matches the observed shape (5-digit counter, new
number per successor); whether homes are dated is not observed (the one undated `invariants/`
path is a vector, E11; `SK/config` shows dated homes).
**Now.** Binds as the owner's question В2: `05 § 2.9` (the three possible answers),
`06_acceptance.md § 1.1` (row NE-n), `06 § 5`.

### R1-F18 — Rendering and file-system behaviour of `~` and `.` beyond the one test proposed
**Candidates:** NE, IS, DF, CP — *minor, untested*.
**Evidence.** The one test proposed is a scratch Obsidian vault. Not covered there: (a) GitHub's
Markdown treats text between two single tildes as strikethrough (GFM strikethrough extension,
"one or two tildes") `[I — from the GFM spec, not rendered here]`; a paragraph with two edition
links would render with the words between them struck out in GitHub's file and pull-request
views, where wikilinks are plain text. (b) `REQ-12~1` has the shape of a Windows 8.3 short name
(irrelevant on macOS/Linux; relevant if a vault is ever checked out on NTFS with short names on).
(c) In IS a root has no suffix: `billing.<word>.md`. A concept whose word is a file extension
Obsidian knows (`pdf`, `png`, `csv`, `canvas`, `md`) gives a wikilink `[[reports.pdf]]` that names
an attachment `[I]`.
**Now.** Closed for `~` — no surviving form uses it; (a) would be settled by one pushed file. Open
again for `.`, point (c) included, as an unverified dependency of spelling Б:
`06_acceptance.md § 2.0` and step 1 of `06 § 4`.

### R1-F20 — The kind that states a concept is named `term`
**Candidates:** all — *minor*.
**Evidence.** `01_goals.md § 0` separates concept from term and warns about "the kadmos kind
named `term`". All five keep the name for the note that states a concept. No `term` note exists
`[V vocabulary/.vault-spec.txtpb comment]`, so the name is free to change now and frozen after the
first note.
**Repair.** Decide the name in M1, or record why `term` stays (D-005, `kadmos-links` § Terms
across vaults use it).
**Now.** Binds as a one-way door and a formal confirmation asked of the owner:
`06_acceptance.md § 1.1` (row NE-w, condition 3), `06 § 5`.

---

## 3. Per candidate

### 3.1 KN — Kept numbers

→ `05_revised_candidates.md § 11` (R1-KN-1 … R1-KN-3).

### 3.2 NE — Named editions

→ `05_revised_candidates.md § 11` (R1-NE-1 … R1-NE-4).

### 3.3 IS — Items and statements

R1-IS-1, -3, -4, -6 → `05_revised_candidates.md § 11`.

**R1-IS-2 — The root is the item's carrier *and* an immutable statement.** *Serious.* As written,
a root's body is "the need in a few sentences" (for a concept: "what is being pointed at, by one
example and one counter-example"), "a root's identifier never changes", and "a changed *need* is
a new item". A root has no editions and its body is landed, so it cannot be reworded or corrected
at all without a new identifier — the property IS sells ("one address per requirement for the
whole life of the product") holds only while nobody needs to fix a sentence in a root. After a
redefinition nobody is asked whether a root's example still holds: a root is outside the `as_of`
procedure. Merged: item (what persists) with a
statement about it (which can become false). Breaks: S2 for the root, S9 (a dependent that is
never found), G6. Repair inside IS: the root carries no claim (title and
frontmatter only) and the need becomes a statement kind with editions — which removes the reason
given for the split — or accept frozen roots and say so.
*Now.* The revision took the first repair (`05 § 5.3`); the consequence — a note that states
nothing — is a stated basis of the verdict on IS′ in `06_acceptance.md § 1.1`.

**R1-IS-5 — What the pointer is, in D-020's words.** *Minor (the author raised it; this is the
text).* E16: a hot pointer is "a committed file whose live purpose is to name the latest state
snapshot". `stated_by` / `defined_by` are committed fields whose purpose is to name the latest
statement. Not literally the retired thing; the same mechanism. If the root's body is emptied
(R1-IS-2), the root's *only* live purpose is the pointer and the analogy becomes exact.
*Now.* Binds as an owner question (Q-I in `05 § 9.3`) and as a basis of the verdict on IS′ in
`06_acceptance.md § 1.1`.

### 3.4 DF — Domain folders

R1-DF-2, -3 → `05_revised_candidates.md § 11`.

**R1-DF-1 — One broad kind with a `job` field is the shape D-043 calls debt.** *Serious; silent
in the candidate's own list of strained decisions.* DF says it keeps D-043 and D-056 "by having
one kind" and calls only D-007 strained. E14: D-043 accepts "a larger number of narrower
subtypes" and names the broad `rule` subtype as the case to split; its reason is that a change of
subtype must not hide. In DF required fields, body sections, the author role, the admissible link
targets and the identifier grammar all follow `job`: `job` is the kind in everything but the
declaration, and the candidate notes that `job` "is deliberately not called a kind" — the
conflation, kept on purpose. What breaks: the checks kadmos gets from kinds (home, closed field
set per kind, typed edge targets) are re-asked of Lynkeus as new capabilities
(`03_design_space.md § 4`, N11), and G7's table is met "per `job` only". Repair: none inside DF
that keeps "one folder per domain" — separate kinds mean separate homes (D-043).
*Now.* Binds as an owner question — D-043 was not opened (Q-F in `05 § 9.3`) — and is the gate
failure named in the verdict on DF′ in `06_acceptance.md § 1.1`.

**R1-DF-4 — Its own failure condition is observed.** *Serious.* R1-F16 / E11: daidalos keeps
invariants and scenarios as kinds of their own. "Then this merges what they separate, against
'extend, never redefine' in spirit" (DF's words) is no longer hypothetical for invariants.
*Now.* A basis of the verdict on DF′ in `06_acceptance.md § 1.1`.

**R1-DF-5 — No carrier for what a domain is.** *Minor.* "There is no domain note: opening a domain
is a decision note and a directory" — the description of a domain (what it covers, its
neighbours) is then a record kept as written, and G5's "how it relates to the same word in
another domain" has the mapping statement but no place for the domain itself.
*Now.* A drawback of DF′ without repair: `05 § 8.2`, row G5.

### 3.5 CP — Capability passages

→ `05_revised_candidates.md § 11` (R1-CP-1 … R1-CP-4). The verdict on CP′ rests on R2-F27
(`04_review_2_strategy_and_quality.md § 1.6`).

---

## 4. Wholeness against `01_goals.md` §7 (items 1–9)

→ `05_revised_candidates.md § 11` (rows "§4 item 3", "§4 item 6", "§4 item 7").

## 5. What I could not check

→ `06_acceptance.md § 6`. The observation that four planner drawbacks were lost in the
synthesis: `00_owner_brief.md § 9`; their disposition: `05_revised_candidates.md § 11`.

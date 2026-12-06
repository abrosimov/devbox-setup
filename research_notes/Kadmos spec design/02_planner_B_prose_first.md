# Planner B — candidates that start from the note as a unit of meaning read in Obsidian (stage 2 of 4)

Stands on `00_owner_brief.md` (including section 7, the owner ruling on immutability and
repointing) and `01_goals.md`. Nothing here is implemented; nothing outside this file was changed.

**Marks.** `[F path]` fact read in a file in this session (paths without a prefix are in
`/home/user/kadmos`; `DS/` is `/home/user/devbox-setup/roles/devbox/files/`) · `[M]` my own count,
made by a throwaway script over kadmos's notes, method in 0.2 · `[R tag]` finding of the research
notes with its own tag (read / search / recall / prior) · `[O]` owner statement in the brief ·
`[G]` taken from `01_goals.md` · `[I]` my inference · `[U]` unverified premise, with the test that
would settle it.

**Three candidates, all whole, none ranked by me:**

| | Candidate W — woven prose on today's rails | Candidate A — the address is the name | Candidate P — passages with anchored statements |
|---|---|---|---|
| Unit of meaning | one statement per note | one statement per note | one capability per note; each demand is an addressed paragraph in it |
| A reference points at | a landed note; the item is the `lineage` value its successors share | a landed note whose name carries the item key and the revision (`billing.req.12.r2`) | a paragraph (block anchor) of a landed passage; the same anchor in the successor means the same statement |
| Identifier | counter handle per kind, as today (`REQ-00012`) | composite, expands to the path; counter only for requirement and invariant | composite for the note, name-keyed; no vault-minted counter at all |
| Domain carried by | a frontmatter link to a domain note | a directory level under each home, repeated in the id | the same as A |
| Typed relation lives | in frontmatter, mirrored by the woven link, the two checked for agreement | in the prose only, typed by the kind of the target and the section it stands in | in the prose only, as in A |
| Product judgement held by | the TPM agent (full), the main session (lean) | the main session in both profiles, by a skill | a broadened product-manager role, one description for both profiles |

## 0. What I read, what I measured, which FPF patterns changed the result

### 0.1 Facts this design leans on

- Wikilinks in kadmos name the file basename only (`[[D-064-a-landed-note-changes-through-a-successor]]`),
  never a path; `kadmos://` links name the active path `[F decisions/2026/11/D-065-…md]`.
- A retained note keeps its file name and moves to `graveyard/<yyyy>/<mm>/<file name>`; the
  graveyard is flat under the month `[F standards/landed-note-lifecycle.md; ls graveyard/2026/11]`.
  **Consequence `[I]`:** two notes with the same basename buried in one month would collide, so a
  naming rule for new kinds must give vault-unique basenames. That also removes the open question of
  how Obsidian resolves duplicate basenames (U6) from every candidate below. kadmos already holds
  three duplicated basenames among its own notes `[M: find | uniq -d]`, so this is not checked today.
- Kinds with a readable, handle-free basename already exist: standards and roadmap items
  (`[[kadmos-links]]`, `[[landed-note-lifecycle]]`) `[F standards/]`.
- Frontmatter of a landed note is editable; its body is not; a link target in a landed body may be
  rewritten only to follow a moved note, "the link text and every other byte stay"
  `[F decisions/2026/11/D-062-…md; standards/landed-note-lifecycle.md]`. The owner now extends this
  to repointing a link at a successor, as the occasion of a judgement `[O brief §7]`.
- A successor may restate a buried predecessor's prose in full `[F D-064 clause 1]`.
- Lynkeus's language, as kadmos uses it, has: value patterns, vault-wide uniqueness, membership,
  dates, lists, `edge` fields with `target_kinds`, `must_resolve`, `acyclic`, `cardinality`,
  `inverse`; a handle `descriptor` (prefix, width, legacy prefixes, retired handles); state
  `implications`; retention; one mutation mode `[F .vault-spec.txtpb; decisions/.vault-spec.txtpb]`.
  A `sections` clause (named level-two headings, each once, in order) exists and is used in one
  directory `[F roadmaps/lynkeus-schema-migration/12c-kind-sections.md; katoptron/.vault-spec.txtpb]`.
  Every `target_kinds` I saw is empty. Nothing I read shows Lynkeus reading links in a body by
  position, kind of target or section `[U2]`.
- `term` is declared in `vocabulary/` with prefix `TERM`, width 3, one required untyped field
  `bounded_context`, and no notes `[F vocabulary/.vault-spec.txtpb]`. D-005 allowed "a folder per
  bounded context with term files inside" `[R kadmos_entity_model.md:164, read]`.
- `external-feature-requirement` keeps its id in a pattern-checked field `requirement_id`, not in
  `aliases` `[F requests/.vault-spec.txtpb]`.
- CAD-FR-21 (proposed) asks for exactly the woven form and quotes the owner of apme calling the
  trailing form wrong; its example target is a claim-shaped basename that was still cited in
  brackets `[F requests/…/CAD-FR-21-…md]`.
- CAD-FR-32 (proposed) reports three test anchors in daidalos that name replaced notes and are true
  as they stand `[F requests/…/CAD-FR-32-…md]`.
- On a lean machine `technical_product_manager`, `implementation_planner` and the engineers are not
  deployed; `domain_expert`, `domain_modeller`, `consistency_checker`, `code_reviewer` are
  `[F /home/user/devbox-setup/roles/devbox/defaults/main/core.yml:153-200]`.
- `se_output.schema.json` types `invariants_implemented[].id` as a free string
  `[F DS/dot_claude/schemas/se_output.schema.json:180-190]`; `tla-plus` reads `domain_model.md`
  for `INV-n` and still shows the buried three-field anchor `[F DS/dot_ai/skills/tla-plus/SKILL.md:35,42]`;
  the reviewer's C-10 takes vocabulary from the domain model "when there is one", otherwise from
  the vault's requirement notes or the surrounding code `[F DS/dot_ai/agents/code_reviewer.md:252,338]`.

### 0.2 A measurement that separates the two mechanisms behind trailing links

The goal-setter named two candidate mechanisms (K9): no rule on where a link goes, or a
`HANDLE-slug` basename that cannot serve as a phrase. kadmos lets the two be told apart, because it
holds both sorts of target. I classified every body wikilink outside `templates/` by whether its
target basename starts with a handle (`D-064-…`, `CAD-FR-32-…`) or is a plain slug
(`landed-note-lifecycle`) `[M]`:

| Target basename | Links | Inside parentheses | Opening a list item | A list item that is only the link |
|---|---|---|---|---|
| handle + slug | 732 | 52 (7.1 %) | 190 | 161 |
| plain slug | 774 | 67 (8.7 %) | 129 | 65 |

(My pattern finds 1506 links against the goal-setter's 1716; the proportions are what matters.)
Links to phrase-capable basenames are parenthesised at least as often as links to handle
basenames. CAD-FR-21 shows the same in apme with claim-shaped basenames. **Reading `[I]`:** a
readable basename does not by itself stop the trailing habit — this is the refuting observation
K9 itself listed. A rule about where the link sits is necessary in every candidate. The basename
still matters, for a different reader: a human in Obsidian sees the display text, a session reads
the raw `[[target|text]]`, so the target is what an agent reads and what it must turn into a file
to load. The candidates therefore share one writing rule and differ in what the target string is.

### 0.3 FPF patterns applied and what each changed

- **B.5.WN** (Solution 4.2–4.4, CC-WN-1..8). CC-WN-3 "a connection supplies a reason, contrast …"
  became writing rule L1 (the sentence that holds the link states what the linked note contributes;
  a bare link is not a connection). CC-WN-4 and "one sentence, one screen and one file are possible
  conveniences, not definitions of a thought" produced candidate P and the split test in rule U1.
  4.4 "a small overview can state how several notes connect" against kadmos D-020 produced the
  domain note that states scope and boundaries and lists nothing. CC-WN-6 (a changed condition
  revises affected reasoning while keeping valid results) is scenario S9.
- **PSDA.1** — six formulations in section 1; four carried forward; one (the name defect alone)
  set aside on the measurement above.
- **PSDA.5** (keep the incumbent among the alternatives) — candidate W is today's form repaired,
  so the owner can see what the larger changes buy. **PSDA.9** — section 8 names the facts that
  would reverse a comparison.
- **B.5.2 / B.5.2.1** — the rivals are kept recoverable, including one I had to withdraw (0.4);
  P was kept although it is the least familiar, because it is the only one that resolves the
  atomic-note-against-readable-whole tension in the other direction.
- **C.40** — every part is reused material: kadmos's own slug-named standards, the `requirement_id`
  field pattern, D-062's link rewrite, the `sections` clause, D-005's folder per context, Obsidian
  aliases and block anchors, FPF's own `pattern:section` addressing, CAD-FR-21's wanted form,
  the existing `domain_expert` description ("challenges PM assumptions").
- **C.38 / C.39** — the three candidates answer the same nine scenarios at the same scope with the
  same tables, so a reviewer can compare row by row; section 7 does not grade.
- **C.32** — each candidate opens with its parts, what each part is responsible for and which
  property of another part it relies on, before any field list.
- **A.7** — vocabulary of `01_goals.md` §0 kept; review in section 10.

### 0.4 A withdrawn candidate (kept as a stepping stone)

I first drafted a third candidate in which a specification note was edited in place and a block
anchor on the statement was renamed whenever the meaning changed, so that old references broke
loudly. The owner ruling of brief §7 closes that road: bodies stay immutable. Two things survive
from it and are used below: an anchor that is carried over unchanged marks an unchanged statement
(candidate P), and a reference that names a revision makes "changed since referenced" visible in
the raw text (candidate A).

## 1. Problem formulations (PSDA.1)

Receiving inquiry: how should a project's specification be kept in a kadmos vault and written by
sessions, so that the owner can choose among whole options.

| # | Formulation | What it makes central | Evidence | What it would change | Carried? |
|---|---|---|---|---|---|
| F1 | **Placement.** Writers explain first and cite after; the vault form is fine | the writer's habit; no standard on link placement | CAD-FR-21 `[F]`; 0.2 `[M]` | one standard, one skill, one write-time check | yes, in all three (common part) |
| F2 | **Name.** `HANDLE-slug` cannot be a noun phrase, so it cannot sit in a sentence | the basename | refuted as sufficient by 0.2 | rename files to phrases | no, as a sole account; its residue is F3 |
| F3 | **Two readers.** The human reads display text, the session reads the raw target and must load a file from it | what the target string tells an agent: kind, domain, revision, path | `[I]`; K8 `[G]` | the identifier grammar; whether an id expands to a path | yes — drives candidate A |
| F4 | **Reference.** Woven or trailing, the link names a revision; after a successor lands it names a buried note and nobody is asked whether the citing note still holds | what a link refers to; repointing as a judgement | K6 `[G]`; owner ruling `[O §7]` | lifecycle, a repoint rule, a role, a check | yes — S9 in all three, answered differently |
| F5 | **Unit.** Notes cut to one sentence cannot cohere; trailing links are what is left of the missing narrative | the size of the unit of meaning | B.5.WN 4.2; T5 `[G]`; no measurement | fewer, longer notes with addressed paragraphs | yes — drives candidate P |
| F6 | **Double statement.** The relation is "really" in frontmatter, so the body link is felt as a citation and placed like one | where the typed relation lives | K10 `[G]`; `## Sources` lists account for most list-only links `[M, I]` | relation carried once | yes — W keeps two carriers and checks them; A and P keep one |

F1 and F4 are compatible and are in every candidate. F3, F5 and F6 pull apart and are what makes
the candidates differ. Gap: no observation of what agents actually write in daidalos, apme or
nomos was available (U3, U7), so the size of each problem there is unknown.

## 2. Common part (included unchanged in each candidate; a candidate is not whole without it)

### 2.1 Writing rules for a specification note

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

**S — sentence forms** (none is claimed better by evidence `[G §4]`; they are combined by role):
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
- L1. A link sits on the words that name the thing or carry the claim, in the sentence that says
  what the linked note contributes: `follows from the decision that [[…|invoices are issued per
  account]]`. A sentence followed by a link in parentheses, and a bare link after a restated claim,
  are not the form.
- L2. The display text is the phrase the sentence needs. A bare target is used only when the
  basename already is that phrase. The display text is never an identifier, unless the sentence is
  about the identifier.
- L3. Strip the brackets and targets: every sentence is still grammatical and says the same.
  Delete every parenthesis: no link is lost.
- L4. No section consists only of links. A specification note has no `## Sources` list; a source is
  linked in the sentence that uses it.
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

### 2.2 Statement kinds and record kinds

`[I]` Two sorts of kind behave differently when what they cite is replaced:
- a **statement kind** says what holds now (requirement, term, invariant, domain, goal, passage;
  in kadmos itself: standard, principle, interaction rule). A link from it to a buried note is a
  question: is this statement still right?
- a **record kind** says what was decided, asked or done at a time (decision, open question and its
  answer, deliberation, changelog imprint, request). A link from it to a buried note is expected
  and stays (D-064 clause 3, D-065 "the bodies of these live notes now lead into the graveyard and
  stay as they are").

Each kind declares which it is. This is the smallest thing that lets a checker treat the owner's
"third note" as a finding without flagging every old decision.

This also answers **U8**: a *requirement* states what the product must do and can be met or unmet
(statement kind, has `## Met when`); a *decision* records a choice among options at a time, with
its reasons (record kind); a *standard* states a rule about how the vault and the work are kept.
A requirement that exists because of a choice links to the decision in its `## Why`; the decision
never restates the demand.

### 2.3 Repointing (the base of S9; each candidate adds its own carrier)

Extension of D-062 clause 3, by a kadmos decision that supersedes D-062 `[O §7]`:

1. In a landed body of a statement kind, the target of a link to a note that was superseded and
   buried may be rewritten to name a live successor of that note. Only the target changes. The
   display text stays byte for byte; a link that had no display text gains one equal to what it
   showed before (`[[old]]` → `[[new|old]]`), so the rendered sentence does not change.
2. The rewrite is admissible only together with a recorded judgement that the citing note still
   holds in the light of the successor (the carrier of the record differs per candidate).
3. Outcomes for a citing statement note, per stale link:
   - **still valid** → the link is repointed and the judgement recorded;
   - **no longer valid** → a successor of the citing note is written against the new targets
     (`change: context`), the citing note is buried;
   - **valid only against the old statement** (for instance a rule that deliberately keeps the old
     behaviour for existing customers) → the link stays and the old target is named in a `pinned_to`
     list in the citing note's frontmatter;
   - **undecided** → nothing is edited. The state is derived, not stored: a live statement note
     with a link to a buried note that is neither repointed nor pinned. Lynkeus reports it; in
     Obsidian the link opens the buried note, whose properties show `status: superseded` and
     `superseded_by`; the buried note's backlinks pane lists every citing note still waiting.
4. If the successor's `change` is `reword`, the judgement is "nothing changed for me" by the
   successor's own declaration, and the repoint may be made in the same change-set by whoever
   reworded, for every citing note at once. `[I]` — the owner may prefer a judgement even then.
5. What the display text does when the successor is renamed: nothing — it is part of the landed
   statement. After repointing, the sentence still says "account" while the target's preferred term
   is "billing account". That mismatch is a signal a program can compute: display text against the
   target's `preferred` and `admitted` terms. If the old word is still admitted, the note is
   current and merely uses an older label; if the old word has been moved to `forbidden`, the note's
   wording is wrong and it needs a reword successor. A rename therefore costs no successors of
   citing notes until someone forbids the old word, and that step produces an exact work list.
6. Code anchors (`ariadne-kadmou[…]`) live in code, which is freely editable, so they need no
   repoint rule; they need CAD-FR-32's distinction. Proposed answer, on the note side as the
   roadmap direction says a declaration about expected code belongs in frontmatter
   `[F roadmaps/references/code-expected-for-a-block.md]`: the buried predecessor carries
   `code_follows: "[[successor]]"` while the implementation has not yet moved. An anchor on a buried
   note with that field is work to do; without it, a defect. Whoever buries the note sets the field
   if anchors exist; whoever moves the last anchor removes it.

### 2.4 A write-time check that does not wait for Lynkeus

kadmos ships declarations only `[G §4]`. Until Lynkeus runs on a project, the pattern-checkable
rows of 2.1, the id grammar and the "body diff touches only link targets" test are one
standard-library script in devbox-setup, called from the existing post-edit hook when the edited
file lies under the resolved vault. `post_edit_lint` is not among the hooks the lean profile drops
`[F /home/user/devbox-setup/CLAUDE.md, "Lean AI mode"]`, so the check runs on lean machines too.
It reports; it does not block. Codex and Antigravity follow later (O12). The script's rules are
copied from the kadmos standard and a deploy test pins the copy to the standard's text, which is
the tie whose absence produced K1.

### 2.5 What requirements serve (G10), minimal

One place per domain: the domain note states the domain's purpose, its users, and its goals with
their measures, in prose. W and A add one small kind `goal` so that a requirement can link the goal
it serves and a metric has one owner; P keeps goals as anchored paragraphs of the domain note. No
persona, assumption, strategy or metric kinds: an assumption that blocks is an open question; the
rest is prose until cases exist (D-007, O6).

### 2.6 What stays as it is in every candidate

`decision`, `open-question`, `deliberation` and their `D-NNN`, `OQ-NNN` handles; the 34 landed
`external-feature-requirement` notes and that kind, unchanged — a request is a demand one
repository files against another, with `status` and `resolved_by`; a requirement note is a
statement about the product. A requirement that came from a request links it in `## Why`.
D-042, D-043/D-056, D-054/D-064, D-065, D-020, D-061, D-006/D-013, D-046/D-057, D-003 are kept by
all three.

### 2.7 Corrections that are not choices

`DS/dot_ai/skills/config/SKILL.md` and `DS/dot_ai/skills/tla-plus/SKILL.md` are brought in line
with D-065 (no slug, no relation word in the anchor; no `anchored_by`); the commands pass the
resolved vault to the writing roles instead of `{PLANS_DIR}`.

### 2.8 Entering and moving through a multi-domain specification without a hand-kept index

No candidate has an index note, a map of content or a status table (D-020). What a reader uses:

| Reader starts from | W | A | P |
|---|---|---|---|
| "what domains are there" | the `domains/` directory | the same | the same |
| a domain | its domain note (purpose, users, neighbours, goals — statements, not a list); the members are the notes whose `bounded_context` links it, shown by Obsidian's backlinks pane `[U]` or a file search for the field value | its domain note; the members are the directory `<home>/<domain>/` under each home | its domain note; `specification/<domain>/` holds the 5–15 passages, whose names say what they cover |
| one requirement | the note; one hop to each term, decision, open question and goal named in its sentences | the same; the session computes each path from the link text | the passage; neighbours in the same capability are already on the page |
| a word | file search `TERM-*-<word>-*`; two hits show the homonym | `vocabulary/*/<dom>.term.<word>.r*` ; the domain is the directory | as A |
| an order of reading | `refines` from general to specific; the domain note's prose names the main capabilities | the same | the opening paragraph of each passage names the passages it leans on |
| "what is unsettled" | live notes with `status: proposed`; links under `## Open` | the same | the same, per passage |

What a session must load to act on one requirement: the requirement note (W, A) or its passage
(P); the term notes linked in the statement sentence; the decision under `## Why` only if the task
questions the demand; nothing else. The skill says so, so that a session does not load a domain.

## 3. Candidate W — woven prose on today's rails

### 3.1 Architecture

| Part | Carries | Relies on |
|---|---|---|
| Atomic note per statement, named `HANDLE-slug`, in a dated home | the statement; identity of one revision | Obsidian resolving a unique basename |
| `lineage` field | which item a revision belongs to | Lynkeus: at most one live note per lineage value |
| Relation fields in frontmatter (`edge` with typed targets) | every typed relation, checkable | the `edge` primitive, already declared |
| Woven piped link in the body | the same relation, readable | writing rules L1–L8 |
| Agreement check | that the two carriers say the same | a new Lynkeus capability; the hook script meanwhile |
| Domain note, linked from `bounded_context` | what a domain is; entry point through its backlinks | Obsidian listing property links as backlinks `[U]` |
| Three existing agents, re-pointed at the vault; one new skill | authorship per kind; note mechanics once | the skill being loaded on lean by the main session |

**First dependency.** A reference refers to one landed note. The item is the set of notes with the
same `lineage` value (the handle of the first revision); the current statement is the one live
note of that lineage. **U4.** A domain is a note of kind `domain`; every specification note links
it in `bounded_context`. No directory level. **U8.** As 2.2.

### 3.2 Vault form

| Kind | Home and file | Identifier | Counter | Fields beyond the baseline |
|---|---|---|---|---|
| `requirement` (new) | `requirements/<yyyy>/<mm>/REQ-NNNNN-<claim-slug>.md` | `REQ-NNNNN` in `aliases` | yes | `lineage`, `bounded_context`→domain, `status` (proposed, accepted, superseded, retired), `change`, `rests_on`→decision, `open_on`→open-question, `uses`→term, `serves`→goal, `refines`→requirement, `supersedes`, `superseded_by`, `pinned_to`, `code_follows`, `authorship` |
| `invariant` (new) | `invariants/<yyyy>/<mm>/INV-NNNNN-<slug>.md` | `INV-NNNNN` | yes | `lineage`, `bounded_context`, `status`, `change`, `uses`→term, `formal` (prose, formal, checked), succession fields |
| `term` (reworked) | `vocabulary/TERM-NNN-<term>-<domain>.md` | `TERM-NNN` | yes | `lineage`, `bounded_context` (now an edge to a domain note), `preferred`, `admitted[]`, `forbidden[]`, `status`, `change`, `broader`→term, `part_of`→term, and the cross-domain mapping fields `same_as`, `narrower_than`, `broader_than`, `overlaps_with`, `distinct_from`→term, succession fields |
| `domain` (new) | `domains/<name>.md` | the basename, as standards have | no | `status`, succession fields |
| `goal` (new) | `goals/GOAL-NNN-<slug>.md` | `GOAL-NNN` | yes | `bounded_context`, `status`, `measure` (one line), succession fields |

`change` is one of `new`, `reword`, `meaning`, `rename`, `split`, `merge`, `context`, `move`.
Retirement is `status: retired` with burial and no successor.

Body shape of a requirement: title; statement paragraph; `## Met when`; `## Why`; `## Open`
(absent when nothing is open). Declared with the `sections` clause.

Relations between concepts are a closed list of two inside a domain (`broader`, `part_of`) and
five across domains (the mapping fields); justification: generic and partitive relations are the
two every terminology standard separates, and the five mapping values are the ones G5 names. A
mapping is stored once, on either note; who asserted it is `authorship` and the commit.

**Link in a sentence.** Always piped, because the basename is not a phrase:
`[[TERM-003-account-billing|account]]`.

**Path from an id (S7).** No expansion: the year and month are not in the handle. The lookup is a
file-name search for `REQ-00012-*` in the vault including `graveyard/`, or Obsidian's quick
switcher on the alias. One lookup, always available, never deterministic.

### 3.3 Example notes (S1, S3)

`requirements/2026/12/REQ-00012-one-invoice-per-billing-account-per-period.md`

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
lineage: "REQ-00012"
bounded_context: "[[billing]]"
status: proposed
change: new
rests_on:
  - "[[D-041-invoices-are-issued-per-account-not-per-order]]"
open_on:
  - "[[OQ-007-does-a-closed-account-get-a-final-invoice]]"
uses:
  - "[[TERM-003-account-billing]]"
  - "[[TERM-005-billing-period-billing]]"
serves:
  - "[[GOAL-002-fewer-disputed-invoices]]"
supersedes: []
superseded_by: []
authorship: agent
---
# REQ-00012: One invoice per billing account per period

When a [[TERM-005-billing-period-billing|billing period]] closes, the system SHALL issue
exactly one invoice for each [[TERM-003-account-billing|account]] that had billable usage in
that period.

## Met when

Given an account with usage on three orders in March, when March closes, then one invoice
exists for that account and it lists all three orders. ^ac-1

Given an account with no usage in March, when March closes, then no invoice exists for
it. ^ac-2

## Why

The owner decided that
[[D-041-invoices-are-issued-per-account-not-per-order|invoices are issued per account, not per order]],
because customers disputed order-level invoices they could not reconcile; one invoice per
period is what makes [[GOAL-002-fewer-disputed-invoices|fewer disputed invoices]] reachable.

## Open

Whether [[OQ-007-does-a-closed-account-get-a-final-invoice|an account closed during the period still gets a final invoice]]
is not settled; the requirement stays `proposed` until it is.
```

The same content in today's trailing style, for contrast (what the rules forbid):

```markdown
# REQ-00012: One invoice per billing account per period

At the close of a billing period the system issues one invoice per account that had billable
usage ([[TERM-003-account-billing]], [[TERM-005-billing-period-billing]]).

## Rationale

Invoices are issued per account, not per order ([[D-041-invoices-are-issued-per-account-not-per-order]]).
This reduces disputes ([[GOAL-002-fewer-disputed-invoices]]).

## Sources

- [[D-041-invoices-are-issued-per-account-not-per-order]]
- [[OQ-007-does-a-closed-account-get-a-final-invoice]]
```

In the trailing version the decision's claim is restated beside its link (against the
no-reproduction rule), the open question is reachable only from a list that does not say what is
open, and stripping the parentheses loses four of the six links.

`vocabulary/TERM-003-account-billing.md`

```markdown
---
note_id: "20261206100200"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
aliases:
  - "TERM-003"
lineage: "TERM-003"
bounded_context: "[[billing]]"
preferred: account
admitted:
  - billing account
forbidden:
  - customer
  - client
status: accepted
change: new
distinct_from:
  - "[[TERM-009-account-identity]]"
supersedes: []
superseded_by: []
authorship: agent
---
# TERM-003: account (billing)

In [[billing]] an account is the party that is invoiced and owes payment: one legal customer
with one currency and one [[TERM-005-billing-period-billing|billing period]]. It is created
when a contract is signed and outlives every person who can act for it.

It is not [[TERM-009-account-identity|the account of the identity domain]], which is one
person's login; several logins may act for one billing account, and the two are never the same
record.

Say "account", or "billing account" where both domains are in view. "Customer" and "client"
are not used for it: sales uses "customer" for a party that has not signed.
```

**Homonym (S3).** `TERM-009-account-identity.md` exists beside it with
`bounded_context: "[[identity]]"`, `preferred: account`. Two files, two handles, two domains in
the frontmatter and in the slug; the mapping `distinct_from` is stored on TERM-003 and woven into
its second paragraph.

**Supersession (reword).** `REQ-00031-one-invoice-per-billing-account-per-period.md` lands with
`lineage: "REQ-00012"`, `change: reword`, `supersedes: ["[[REQ-00012-…]]"]` and the full restated
body. REQ-00012's frontmatter becomes `status: superseded`,
`superseded_by: ["[[REQ-00031-…]]"]`, `retention: buried`, `retained_from: requirements/2026/12/REQ-00012-….md`,
and the file moves to `graveyard/2026/12/`.

### 3.4 Evolution, step by step (counts are per change, before citing notes are handled)

| Change | Files created / moved / frontmatter-edited | Ids minted | Trace | Links in landed prose of other notes |
|---|---|---|---|---|
| reword | 1 / 1 / 1 | `note_id`, handle | `change: reword`, same `lineage` | stale; repointed mechanically in the same change-set (2.3.4), body target and frontmatter field together |
| change of meaning | 1 / 1 / 1 | 2 | `change: meaning`, same `lineage` | stale; each citing statement note is judged (S9) |
| rename of a term | 1 / 1 / 1 | 2 | `change: rename`; old word moved to `admitted` | repointed; display text keeps the old word; lag is computed (2.3.5) |
| split | 2 / 1 / 1 | 4 | both successors `change: split`, both `supersedes` the original; the one that keeps the original's subject keeps the `lineage`, the other starts its own | judged: the citing note chooses which successor |
| merge | 1 / 2 / 2 | 2 | `change: merge`, `supersedes` both; `lineage` of the survivor named by the author | repointed after judgement |
| retire | 0 / 1 / 1 | 0 | `status: retired` | no successor to repoint to: pin or successor of the citing note |

### 3.5 Decisions changed, extended, kept

- **D-015 identifier clause: kept as it is.** One timestamp key, handle in `aliases`, no sub-ids.
  W extends nothing in the id rules; it adds `lineage`, an ordinary field.
- **D-062: superseded** by a decision stating 2.3 (owner ruling).
- **New decisions:** the link-placement standard (answers CAD-FR-21 directly, not as a request);
  statement and record kinds; the new kinds; the reworked `term`; CAD-FR-32's answer (2.3.6);
  CAD-FR-19 answered by the kinds table.
- **Under the other reading of O1 (D-003):** nothing in W uses numeric directory prefixes.
- Depends on immutability being kept: everything. Depends on the D-062 extension: S9 only.

### 3.6 Agents

| Kind | Author role, full profile | Author role, lean profile |
|---|---|---|
| requirement, goal | `technical_product_manager` (subagent) | the main session, following skill `kadmos-spec-notes` |
| term, domain | `domain_expert` | `domain_expert` |
| invariant | `domain_modeller` | `domain_modeller` |
| decision, open question | whichever session meets the choice or the gap, as today | same |

- **Product judgement:** the TPM role on full machines, reaching the owner through the main
  session (one relay, as today, K14 unchanged); the main session on lean (no relay).
- **Mechanics once:** new skill `kadmos-spec-notes` (rules 2.1, the kinds table, the repoint
  procedure, the example notes). The three agent files lose their own format sections and name the
  skill. The lean main session loads the same skill.
- **Glossary first:** `domain_expert` writes term notes during analysis, before the modeller runs,
  so the skip rule for the modeller no longer removes the glossary (K3).
- **Consistency over time:** `consistency_checker` (deployed in both profiles) gains a vault mode:
  it reads the stale-link report and the note set, raises findings, writes open questions, and may
  make `reword`-class repoints. It never judges validity; that goes to the kind's author role.
- **Consumers:** planner refers to `^ac-n` blocks instead of writing `AC-n`; `tla-plus`,
  `formal_model_writer`, `observability_engineer` read `invariants/`; reviewer C-10 reads
  `vocabulary/` filtered by `bounded_context`; `se_output` ids become `INV-NNNNN` (the field is a
  free string, so no schema change).

### 3.7 Lynkeus — see the joint table in section 6.

### 3.8 Migration order

1. kadmos: decisions and standards of 3.5; `.vault-spec.txtpb` adds the kinds; four directory
   specs; `vocabulary/.vault-spec.txtpb` reworked; templates. No landed note changes.
2. devbox-setup: corrections of 2.7 (`config`, `tla-plus`), with `tests/deploy` pinning them.
3. Skill `kadmos-spec-notes`, the hook script (2.4) and its test.
4. Commands pass the vault; `domain_modeller` writes invariant notes **and** still writes
   `domain_model.md`, whose glossary table and `INV-n` list now carry the note handles. Every
   consumer still finds its input.
5. `domain_expert` writes term notes; reviewer C-10 prefers `vocabulary/` when present.
6. `tla-plus`, `formal_model_writer`, `observability_engineer` switch to the notes; then the
   modeller stops writing the glossary and invariant sections of `domain_model.md` (aggregates,
   events and the system-design bridge stay there — they are not specification statements).
7. TPM writes requirement and goal notes; `spec.md` stops; planner switches to block links.
8. Codex TOML adapters and the Antigravity copy follow; `validate-claude` and
   `test_lean_ai_mode` updated.
Artifacts of earlier runs stay where they are and are carried into notes only when a later task
touches them. Each step can be the last one for a while.

### 3.9 Scenarios

- **S1.** TPM lands REQ-00012 as in 3.3 (the decision and the open question exist or are written in
  the same change-set). Sessions: TPM, expert for the two terms. A reader answering the G1(d)
  question loads 1 note plus one hop to 4 (two terms, decision, open question).
- **S2.** Reword → REQ-00031 as in 3.3; the two plans and one requirement that cited REQ-00012 are
  repointed in the same change-set (body target and `refines` field). Later meaning change →
  REQ-00044, `change: meaning`, lineage REQ-00012; citing statement notes are judged (S9). A test
  anchored at `kadmos://oikos/requirements/2026/12/REQ-00012-….md` resolves `stale`; the report
  walks `superseded_by` and says "current is REQ-00044, last change `meaning`". The number people
  remember (12) is no longer the number of the current note — the lineage is the bridge.
- **S3.** TERM-003 and TERM-009 as above. Rename → TERM-014 `…-billing-account-billing`,
  `preferred: billing account`, `admitted: [account]`, `change: rename`, lineage TERM-003; citing
  notes repointed, display text still "account", reported as an older admitted label. Redefinition
  → TERM-021, `change: meaning`: the two events differ in the `change` value and in what the
  citing notes must do. A forbidden synonym in a note is caught by the hook script; in code by
  reviewer C-10 reading `forbidden`.
- **S4.** Split → REQ-00050 (keeps lineage) and REQ-00051 (new lineage), both `change: split`. The
  test's anchor resolves `stale` with two successors; `code_follows` on the buried note names the
  one the implementation will move to; the report lists the anchor as work to do, not a defect.
- **S5.** Two branches each mint `REQ-00052` and `TERM-022` by hand: the file names differ by slug,
  so Git merges silently and the duplicate alias is found only by Lynkeus's uniqueness check; one
  note must then be renumbered before landing. With Lynkeus minting at merge the collision does not
  arise `[O]`. This is today's weakness, kept.
- **S6.** Lean: the main session loads `kadmos-spec-notes`, talks to the owner, writes REQ and
  GOAL; `domain_expert` writes the terms. No empty cell in 3.6.
- **S7.** `REQ-00012` in a commit message → file-name search → `graveyard/2026/12/REQ-00012-….md`
  → `superseded_by` → current. Two steps, one of them a search.
- **S8.** One `domain_model.md`: each glossary row becomes a term note, each `INV-n` an invariant
  note, by `domain_modeller`, during step 4 of 3.8 while the file is still written; the state
  machine stays in `domain_model.md`.
- **S9.** REQ-00012 cites TERM-003, D-041 and REQ-00009. TERM-003 is redefined (TERM-021) and
  REQ-00009 changes meaning (REQ-00060); both old notes are buried.
  *Found:* Lynkeus lists REQ-00012 as a live statement note with two stale links; in Obsidian the
  backlinks of each buried note show it. *Who decides:* the requirement's author role (TPM, or the
  lean main session), asked by the session that buried the notes or by `consistency_checker`.
  *Still valid:* `uses` and `refines` in REQ-00012's frontmatter are repointed and the two body
  targets with them, display text untouched. In W the frontmatter relation is the record of the
  judgement — it is the field a typed check reads, it was already mutable, and a repointed
  relation with an unrepointed body link (or the reverse) fails the agreement check, so the two
  cannot drift. *Not valid:* REQ-00070 with `change: context`, lineage REQ-00012. *Undecided:*
  nothing edited; derived state. *Prose against frontmatter here:* the frontmatter relation says
  the judgement was made; the prose link shows the reader where the dependency sits in the
  statement; neither moves alone. Who judged and when is in the commit only — W adds no field.

### 3.10 Advantages, drawbacks, failure conditions, tentative points

**Strongest advantages.** No accepted identifier rule changes; descendants that already keep
`INV-NNNNN` notes need nothing new `[U3]`. Every typed relation is a declared `edge`, the one
relation mechanism Lynkeus is known to have. The judgement of S9 needs no new field.

**Real drawbacks.** The raw text an agent reads is the heaviest of the three
(`[[TERM-005-billing-period-billing|billing period]]`), and every relation is written twice. The
handle changes with every revision, so "REQ-12" stops naming the current statement after the first
reword; `lineage` repairs it only for those who run a tool. Counters on terms and goals add a
lookup and no information (K8 stays). S7 needs a search. S5 stays silent until Lynkeus mints.
Five places to edit per relation change on repoint.

**Would make it fail.** No agreement check: the two carriers drift (K10) and the frontmatter
becomes the place nobody reads. Writers who fill the fields and still cite in parentheses — the
measurement in 0.2 says a rule without a check will not hold.

**Tentative.** That Lynkeus accepts non-empty `target_kinds` and a second, non-handle use of a
lineage value `[U2]`; that property links appear in Obsidian backlinks `[U, recall]`; that the
descendants' existing invariant notes fit this field set `[U3]`.

## 4. Candidate A — the address is the name

### 4.1 Architecture

| Part | Carries | Relies on |
|---|---|---|
| Atomic note per statement, whose basename **is** its identifier: `<domain>.<kind-word>.<key>.r<N>` | identity of the item (everything before `.r`), of the revision (`.rN`), kind and domain — readable in the raw link by a session with no lookup | vault-unique basenames (true by grammar); Obsidian resolving a basename that contains dots `[U]` |
| Home with a domain level: `<home>/<domain>/` | browsing by domain; deterministic path | D-005's folder per context; D-043 (one home per kind is kept, the level is inside the home) |
| Woven piped link, and nothing else, for relations to other kinds | the relation, typed by the target's kind word and by the section the link stands in | a checker that reads body links `[U2, new]`; the hook script meanwhile |
| Frontmatter | lifecycle, succession, `change`, same-kind typed relations, the judgement record `confirmed_under` | the `edge` primitive |
| `aliases` on term notes = the admitted labels | Obsidian's own completion writes `[[billing.term.account.r1|account]]` — exactly rule L2 | the typed-id role tolerating kinds without a descriptor, as standards are today `[U2]` |
| Product judgement as a skill held by the main session; `domain_expert` as challenger; `domain_modeller` as vocabulary steward | one author per kind in both profiles | the skill being short enough to load with the task |

**First dependency.** A reference refers to a revision; the item is in the reference's own text.
`billing.req.12` (no revision) written in a commit message or in conversation means the item;
`billing.req.12.r2` means one landed statement. The current statement of an item is the only live
file matching `…/billing.req.12.r*.md`. **U4.** A domain is a directory level under each home and
the first segment of every id. Moving a statement to another domain is a new item with
`change: move` — argued: the same words in another domain rest on other terms, so it is a change
of meaning context, and it is rare. **U8.** As 2.2.

### 4.2 Vault form

| Kind | Id grammar (regular) | Example → path | Counter | Who mints what |
|---|---|---|---|---|
| `requirement` | `<dom>.req.<n>.r<N>` | `billing.req.12.r1` → `requirements/billing/billing.req.12.r1.md` | yes, per domain: requirements are cited by number in commits, tests and talk | `n`: Lynkeus `[O]`; `N`: predecessor + 1, by the writer |
| `invariant` | `<dom>.inv.<n>.r<N>` | `billing.inv.3.r1` → `invariants/billing/billing.inv.3.r1.md` | yes, per domain: cited from code, TLA+ and `se_output` | as above |
| `term` (reworked) | `<dom>.term.<name>.r<N>` | `billing.term.account.r1` → `vocabulary/billing/billing.term.account.r1.md` | no: its natural key is the word | writer; the name is the preferred term in lower case with hyphens |
| `goal` | `<dom>.goal.<name>.r<N>` | `billing.goal.fewer-disputed-invoices.r1` → `goals/billing/…md` | no | writer |
| `domain` | `<dom>.r<N>` | `billing.r1` → `domains/billing.r1.md` | no | writer |

`<dom>` and `<name>` are `[a-z][a-z0-9-]*`; `<n>`, `<N>` are decimal without padding. The home is
a function of the kind word, so **id → path is string concatenation** (S7), and the id is also the
wikilink target and the last segment of the `kadmos://` path. A buried note keeps its name under
`graveyard/<yyyy>/<mm>/`; if the expanded path is empty, the note is buried or the id is wrong, and
`retained_from` equals the expanded path.

On rename of a term: new item (`billing.term.billing-account.r1`, `change: rename`,
`supersedes` the old) — a name inside an id must not lie. On re-domain: new item, `change: move`.
On burial: name unchanged. Landed `D-NNN`, `OQ-NNN`, `CAD-FR-NN` notes are untouched and stay the
form for those kinds.

Fields: baseline; `title` (the claim, since the file name no longer holds a slug); `status`;
`change`; `supersedes`, `superseded_by`; `confirmed_under`, `pinned_to`, `code_follows` (2.3);
`refines` (requirement→requirement); for `term`: `bounded_context` (already required; equals the
directory), `aliases` (admitted labels, Latin only by D-006), `forbidden[]`, `broader`, `part_of`,
and the five mapping fields. **No** `uses`, `rests_on`, `open_on`, `serves`, `lineage`, `domain`.

Relation vocabulary and where it lives:

| Relation | Carrier | Read as |
|---|---|---|
| requirement / invariant uses term | link to a `.term.` note in the statement paragraph | by target kind |
| requirement rests on decision, serves goal, came from request | link in `## Why` | by section and target kind |
| requirement is open on question | link in `## Open` | by section and target kind |
| requirement refines requirement; term broader / part of; cross-domain mapping | frontmatter field **and** the sentence that says so | by field (two notes of one kind need the relation named) |
| succession | frontmatter | by field |

Justification for prose-only relations across kinds: for those pairs the kind of the target and
the section already determine the relation — the reason D-065 gave for dropping relation words
from code links `[F D-065 Rationale]`. Because the kind word is in the target string, a pattern can
classify a link without resolving it.

### 4.3 Example notes

`requirements/billing/billing.req.12.r1.md`

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
title: One invoice per billing account per period
status: proposed
change: new
supersedes: []
superseded_by: []
authorship: agent
---
# One invoice per billing account per period

When a [[billing.term.billing-period.r1|billing period]] closes, the system SHALL issue
exactly one invoice for each [[billing.term.account.r1|account]] that had billable usage in
that period.

## Met when

Given an account with usage on three orders in March, when March closes, then one invoice
exists for that account and it lists all three orders. ^ac-1

Given an account with no usage in March, when March closes, then no invoice exists for
it. ^ac-2

## Why

The owner decided that
[[D-041-invoices-are-issued-per-account-not-per-order|invoices are issued per account, not per order]],
because customers disputed order-level invoices they could not reconcile; one invoice per
period is what makes [[billing.goal.fewer-disputed-invoices.r1|fewer disputed invoices]]
reachable.

## Open

Whether [[OQ-007-does-a-closed-account-get-a-final-invoice|an account closed during the period still gets a final invoice]]
is not settled; the requirement stays `proposed` until it is.
```

Trailing style of the same, for contrast:

```markdown
The system issues one invoice per account per billing period (billing.term.account.r1,
[[billing.term.billing-period.r1]]). See [[D-041-invoices-are-issued-per-account-not-per-order]].
```

`vocabulary/billing/billing.term.account.r1.md`

```markdown
---
note_id: "20261206100200"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
title: account (billing)
bounded_context: billing
aliases:
  - account
  - billing account
forbidden:
  - customer
  - client
status: accepted
change: new
distinct_from:
  - "[[identity.term.account.r1]]"
supersedes: []
superseded_by: []
authorship: agent
---
# account (billing)

In [[billing.r1|billing]] an account is the party that is invoiced and owes payment: one legal
customer with one currency and one [[billing.term.billing-period.r1|billing period]]. It is
created when a contract is signed and outlives every person who can act for it.

It is not [[identity.term.account.r1|the account of the identity domain]], which is one
person's login; several logins may act for one billing account, and the two are never the same
record.

Say "account", or "billing account" where both domains are in view. "Customer" and "client"
are not used for it: sales uses "customer" for a party that has not signed.
```

**Homonym.** `vocabulary/identity/identity.term.account.r1.md`: a different directory, a different
first segment, a different basename; a session reading `[[identity.term.account.r1|account]]`
sees which meaning is meant without opening anything.

**Supersession (meaning).** `billing.req.12.r2.md` lands with `change: meaning`,
`supersedes: ["[[billing.req.12.r1]]"]`; `r1` gets `status: superseded`,
`superseded_by: ["[[billing.req.12.r2]]"]`, `retention: buried`,
`retained_from: requirements/billing/billing.req.12.r1.md`, and moves to `graveyard/2026/12/`.
The item is still called `billing.req.12` by everyone.

### 4.4 Evolution

| Change | Files created / moved / frontmatter-edited | Ids minted | Trace | Links in landed prose of other notes |
|---|---|---|---|---|
| reword | 1 / 1 / 1 | `note_id` only (the name is computed) | `.r2`, `change: reword` | repointed mechanically; the diff is `r1`→`r2` and nothing else |
| meaning | 1 / 1 / 1 | 1 | `.r2`, `change: meaning` | stale and **visibly** so in raw text (`…r1` while `…r2` is live); judged (S9) |
| rename of a term | 1 / 1 / 1 | 1 (new name chosen) | new item, `change: rename`, old word kept in `aliases` | repointed after judgement; display text keeps the old word |
| split | 2 / 1 / 1 | 1 counter + 2 `note_id` | `billing.req.12.r2` (keeps the subject) and `billing.req.27.r1`, both `change: split` | citing note chooses |
| merge | 1 / 2 / 2 | 1 | survivor's next revision, `change: merge`, `supersedes` both | repointed after judgement |
| retire | 0 / 1 / 1 | 0 | `status: retired` | pin or successor |

Two branches that change the same item both create `billing.req.12.r2.md`: Git reports an add/add
conflict. Two branches that both add the term "account" to billing collide the same way. A clash
that today is silent becomes a merge conflict, with no tool.

### 4.5 Decisions changed, extended, kept

- **D-015 identifier clause: revised for the specification kinds.** The timestamp `note_id` stays
  the primary key. Changed: these kinds carry no handle in `aliases`; their identifier is the
  basename; it is composite and has a revision sub-id (the clause said "no letter sub-ids").
  D-014's "the typed handle lives in `aliases`" is narrowed to kinds that have a descriptor.
  What depends on it: path expansion, readable raw links, loud branch collisions, the alias
  synergy, the absence of `lineage`.
- **D-062: superseded** as in 2.3. **D-064: kept.** Cost of keeping it: every reword is a new
  file and a repoint of every citing note.
- **Under the D-003 reading of O1:** not used; ids have numbers, directories do not.
- New decisions as in W (link standard, statement/record kinds, kinds, CAD-FR-32, CAD-FR-19).
- kadmos files that change: `.vault-spec.txtpb` (admits), five directory specs,
  `vocabulary/.vault-spec.txtpb`, `standards/` (links-in-prose, successor of
  `landed-note-lifecycle`, an identifier standard), `templates/`.

### 4.6 Agents

| Kind | Author role, full profile | Author role, lean profile |
|---|---|---|
| requirement, goal | the main session holding the product role under skill `product-judgement` | the same |
| term, invariant, domain | `domain_modeller` | `domain_modeller` |
| decision, open question | as today | as today |

- **Product judgement** is a method written once as a skill (`product-judgement`: how to draw a
  demand out of the owner, split it, state its fit criterion, name what it serves, decide what is
  an open question). The main session holds the role and talks to the owner: **no relay**. The
  agent file `technical_product_manager.md`, its Codex TOML and its entry in the lean exclusion
  list go; nothing of its judgement content is lost — it moves into the skill.
- **Independent challenge** (T11): `domain_expert` already is described as the one who "challenges
  PM assumptions" `[F DS/dot_ai/agents/domain_expert.md:3]`. It becomes that and only that: it
  reads the draft notes before they land and returns objections; it writes no specification kind.
  It is deployed on lean too.
- **Mechanics once:** skill `kadmos-spec-notes`, loaded by the main session and by
  `domain_modeller`.
- **Vocabulary steward and consistency:** `domain_modeller` is accountable for the glossary; it
  runs first when a task introduces a word. Consistency audit is a mode of the same two roles,
  driven by the stale report: the author role of the citing note's kind judges.
- **Consumers:** as in W, with ids `billing.inv.3` in `se_output` (free string) and code anchors by
  expanded path.

### 4.7 Lynkeus — section 6. 4.8 Migration — as W 3.8, with these differences: step 1 also lands
the identifier standard; step 7 replaces "TPM writes" by "the skill `product-judgement` is added,
the commands stop spawning the TPM, `domain_expert` is rewritten as challenger"; one more step
before 8 removes `technical_product_manager` from agents, Codex adapters, the lean list and
`validate-claude` cross-references. The order still never leaves a consumer of `domain_model.md`
without input, because steps 4–6 are unchanged.

### 4.9 Scenarios

- **S1.** Main session, with the owner, lands `billing.req.12.r1` (3 notes if both terms are new:
  the modeller writes them first). G1(d) question: 1 note + 4 one-hop loads, each path computed
  from the link text.
- **S2.** Reword → `r2`; citing notes repointed by a diff that changes one character each. Meaning
  → `r3`, `change: meaning`. The test anchor
  `ariadne-kadmou[kadmos://oikos/requirements/billing/billing.req.12.r1.md]` resolves `stale`; from
  the name alone the report says "item billing.req.12, current r3"; from `change` on r2 and r3 it
  says "meaning changed since referenced". A prose link still on `r1` shows the same to a human
  reading raw text.
- **S3.** `billing.term.account.r1` and `identity.term.account.r1`, mapping `distinct_from`.
  Rename → `billing.term.billing-account.r1`, `aliases: [billing account, account]`,
  `change: rename`. Redefinition → `billing.term.billing-account.r2`, `change: meaning`. The two
  events differ in what changes in the id: the name, or the revision. Forbidden synonym: hook
  script on notes; reviewer C-10 on code, reading `forbidden`.
- **S4.** Split → `billing.req.12.r2` and `billing.req.27.r1`. The anchor on `r1` is stale;
  `code_follows: "[[billing.req.12.r2]]"` on the buried `r1` marks it as work to do.
- **S5.** Branch X adds `billing.req.13.r1` and `billing.term.dunning.r1`; branch Y adds
  `billing.req.13.r1` (another demand) and `billing.term.grace-period.r1`. The terms merge cleanly;
  the two `billing.req.13.r1.md` files conflict in Git; the later branch takes 14 before landing
  (nothing landed is rewritten). With Lynkeus minting, no conflict arises.
- **S6.** Identical to S1: the author of every kind is the same in both profiles.
- **S7.** `billing.req.12.r1` → `requirements/billing/billing.req.12.r1.md`; not there →
  list `requirements/billing/billing.req.12.r*` → `r3`. No search, no chain walk.
- **S8.** Each glossary row → `vocabulary/<dom>/<dom>.term.<word>.r1.md`; each `INV-n` →
  `<dom>.inv.<n>.r1` keeping its number, so code that says `INV-3` maps by rule.
- **S9.** `billing.req.12.r1` uses `billing.term.account.r1` and refines `billing.req.9.r1`;
  both get an `r2` with `change: meaning`. *Found:* a live statement note whose body names an
  `.r1` while an `.r2` is live — a pattern over file names, no chain to walk. *Who:* the main
  session holding the product role, with the owner if the meaning touches a demand he stated.
  *Still valid:* the two body targets and the `refines` field move to `r2`; the note's
  frontmatter gains `confirmed_under: ["[[billing.term.account.r2]]", "[[billing.req.9.r2]]"]`.
  That list is the record: it is made of links, a reader sees it in the note's properties, and a
  checker requires every repointed target to be in it. *Not valid:* `billing.req.12.r2`,
  `change: context`. *Undecided:* derived. *Prose against frontmatter:* relations to other kinds
  have only the prose link, so the prose link is the thing repointed and `confirmed_under` is what
  makes the rewrite admissible; same-kind relations have a field and it moves with the body link.

### 4.10 Advantages, drawbacks, failure conditions, tentative points

**Strongest advantages.** One string is identifier, link target and path; a session loads the
right file from the text it is reading. Item and revision are both in the name, so "changed since
referenced" needs no tool to see. Counters exist only where a number is how people cite. Parallel
double-minting is a Git conflict. Each relation is stated once. The same author holds each kind
in both profiles and the owner is spoken to directly.

**Real drawbacks.** Obsidian's file explorer and tab titles show `billing.req.12.r1`, not the
claim; a human browsing a directory sees numbers (the `title` property and a Bases view repair
this only if Bases is admitted to the profile). A term rename breaks the item key, so the chain
of a renamed term is again a `supersedes` walk. Domain in the id makes re-domaining a new item.
Latin-only aliases cannot hold a Russian preferred term (T13). Relations in prose cannot be
checked by anything kadmos is known to have today. Dropping the TPM agent removes the
independent first draft; the challenger sees the notes only after the main session wrote them.

**Would make it fail.** Obsidian not resolving `[[billing.term.account.r1]]` because of the dots
`[U — test: create the file, type the link]`; the fallback is `~` or `-` as separators, same
grammar. Lynkeus refusing kinds whose `aliases` are not handles `[U2]`. Writers treating the
revision suffix as something to "keep up to date" by hand outside the repoint rule.

**Tentative.** Body-link checks by target pattern and section `[U2, new]`; per-domain counters
minted by Lynkeus `[O, U2]`; that descendants have no landed term notes under the old `TERM-NNN`
form `[U3]` (if they have, both forms coexist: old notes keep their handles, as `legacy`).

## 5. Candidate P — passages with anchored statements

### 5.1 Architecture

| Part | Carries | Relies on |
|---|---|---|
| Passage note: one capability of one domain told as prose, 1–7 demands | the readable whole; the context every demand in it needs | the author keeping it to one capability (rule U3) |
| Block anchor on each demand, acceptance case, invariant, goal (`^req-1`, `^ac-1`, `^inv-1`, `^goal-1`) | the identity of one statement inside the note; a link and a code anchor name it with `#^…`, which D-065 already admits | Obsidian block anchors; the rule that a key is never reused for another statement |
| Anchor continuity across revisions | "the same statement": the same key in the successor means the meaning did not change | a checker comparing the paragraph in predecessor and successor `[new]` |
| Note name `<domain>.<kind-word>.<name>.r<N>`, name-keyed | item, revision, kind, domain, path — as in A, without any vault-minted counter | as in A |
| Term note that also holds the invariants of its concept | the domain model of one concept in one place | — |
| Domain note that also holds goals and measures | what the passages serve | — |
| `product_manager` role (the TPM broadened), `domain_modeller` (the expert merged in) | two authors for three kinds | — |

**First dependency.** A reference refers to a paragraph of a revision:
`billing.spec.invoicing.r1#^req-1`. The item is `billing.spec.invoicing#^req-1`; it is "the same
requirement" for as long as successive revisions of the passage carry `^req-1`. **U4.** As A.
**U8.** As 2.2; in addition a passage is not a decision because it has no options and no date of
choice, and not a standard because it is about the product.

This is how FPF itself is addressed (`B.5.WN:4.3`, `CC-WN-3`): a unit long enough to be read,
with numbered claims inside it `[F FPF-Spec.md 48961–49223]`. Borrowed as an idea, under kadmos
names.

### 5.2 Vault form

| Kind | Id grammar | Example → path | Counter |
|---|---|---|---|
| `passage` (new) | `<dom>.spec.<name>.r<N>` | `billing.spec.invoicing.r1` → `specification/billing/billing.spec.invoicing.r1.md` | none |
| statement in a passage | `<passage id>#^(req|ac|inv)-<k>` | `billing.spec.invoicing.r1#^req-1` | `k` is local to the passage item, next unused, by the writer |
| `term` (reworked) | `<dom>.term.<name>.r<N>`; invariants `#^inv-<k>` | `billing.term.account.r1#^inv-1` | none |
| `domain` (new) | `<dom>.r<N>`; goals `#^goal-<k>` | `billing.r1#^goal-1` → `domains/billing.r1.md` | none |

No `requirement`, `invariant` or `goal` kind. Two new kinds and one reworked.

Anchor rules: a key names one statement for the life of the item; a reword keeps the key; a
change of meaning retires the key and takes the next unused number; a retired key is never used
again. When demands are split or merged, the successor's frontmatter says which keys replace
which: `replaced: ["req-1 > req-4", "req-1 > req-5"]` (a list of pattern-checked strings; nothing
else about the change is written by hand — which paragraphs are unchanged, reworded, added or
removed is computed from the two files).

Fields: baseline; `title`; `status`; `change` (the coarsest sort in this revision); `replaced`;
`supersedes`, `superseded_by`; `confirmed_under`, `pinned_to`, `code_follows`; for `term` as in A.
Relations: as in A's table, with "statement paragraph" read as "the paragraph that carries the
anchor"; `refines` between demands is a block link in the sentence and has no field.

Body of a passage: title; one opening paragraph saying what the capability is for; the demands,
one anchored paragraph each, in the order a reader needs; `## Met when`; `## Why`; `## Open`.

### 5.3 Example notes

`specification/billing/billing.spec.invoicing.r1.md`

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: passage
gov_self_evolvement: false
retention: active
language: en
title: Invoicing at period close
status: proposed
change: new
supersedes: []
superseded_by: []
authorship: agent
---
# Invoicing at period close

Billing turns the usage recorded during a [[billing.term.billing-period.r1|billing period]]
into invoices. This passage says what must hold when a period closes; how an invoice is
delivered and paid is told in [[billing.spec.payment-collection.r1|payment collection]].

When a billing period closes, the system SHALL issue exactly one invoice for each
[[billing.term.account.r1|account]] that had billable usage in that period. ^req-1

An invoice SHALL list every order of the period that contributed usage, each with its own
subtotal. ^req-2

The system SHALL issue all invoices of a period within ten minutes of its close. ^req-3

## Met when

Given an account with usage on three orders in March, when March closes, then one invoice
exists for that account and it lists all three orders with their subtotals. ^ac-1

Given an account with no usage in March, when March closes, then no invoice exists for
it. ^ac-2

Over a calendar month, 95 % of periods have all their invoices issued within ten minutes of
close, read from the issuing timestamps. ^ac-3

## Why

The owner decided that
[[D-041-invoices-are-issued-per-account-not-per-order|invoices are issued per account, not per order]],
because customers disputed order-level invoices they could not reconcile. One invoice with
order subtotals is what the goal of [[billing.r1#^goal-1|fewer disputed invoices]] asks for.

## Open

Whether [[OQ-007-does-a-closed-account-get-a-final-invoice|an account closed during the period still gets a final invoice]]
is not settled; until it is, the first demand covers only accounts open at the close and the
passage stays `proposed`.
```

A plan or another passage cites one demand as
`[[billing.spec.invoicing.r1#^req-1|one invoice per account per period]]`; a test as
`ariadne-kadmou[kadmos://oikos/specification/billing/billing.spec.invoicing.r1.md#^req-1]`.

Trailing style of the opening, for contrast:

```markdown
The system issues invoices at period close (see [[billing.term.billing-period.r1]],
[[billing.term.account.r1]]). Payment is described elsewhere ([[billing.spec.payment-collection.r1]]).
```

`vocabulary/billing/billing.term.account.r1.md` — frontmatter as in A 4.3; body:

```markdown
# account (billing)

In [[billing.r1|billing]] an account is the party that is invoiced and owes payment: one legal
customer with one currency and one [[billing.term.billing-period.r1|billing period]]. It is
created when a contract is signed and outlives every person who can act for it.

It is not [[identity.term.account.r1|the account of the identity domain]], which is one
person's login; several logins may act for one billing account, and the two are never the same
record.

Say "account", or "billing account" where both domains are in view. "Customer" and "client"
are not used for it: sales uses "customer" for a party that has not signed.

## Always true

An account has exactly one currency, fixed when it is created. ^inv-1

An account is in exactly one of the states open, suspended, closed; it never returns from
closed. ^inv-2
```

**Homonym.** As A. **Supersession.** `billing.spec.invoicing.r2.md` restates the passage with
`^req-1` reworded, `^req-3` replaced by `^req-4` (five minutes instead of ten), frontmatter
`change: meaning`, `replaced: ["req-3 > req-4"]`, `supersedes: ["[[billing.spec.invoicing.r1]]"]`;
`r1` is marked and buried as in A. Computed from the two files: `^req-2`, `^ac-1`, `^ac-2`
unchanged; `^req-1` reworded; `^req-3` gone; `^req-4` new.

### 5.4 Evolution

| Change | Files created / moved / frontmatter-edited | Ids minted | Trace | Links in landed prose of other notes |
|---|---|---|---|---|
| reword of one demand | 1 / 1 / 1 | `note_id` | same key, different bytes | **every** link into the passage, to any anchor, is stale; all repointed mechanically (`r1`→`r2`) because every cited key still exists |
| meaning of one demand | 1 / 1 / 1 | `note_id`; next local key | old key gone, `replaced` names the new one | links to unchanged or reworded keys repointed mechanically; links to the retired key judged (S9) |
| several changes to one capability at once | 1 / 1 / 1 | as above | computed per paragraph | as above — batching is free |
| split / merge of demands | 1 / 1 / 1 | local keys | `replaced` | judged for the affected keys only |
| split of a passage in two | 2 / 1 / 1 | — | both `supersede` the original; keys keep their numbers in whichever passage they go to | repointed after judgement of which passage |
| rename of a term, retire | as A | | | as A |

### 5.5 Decisions changed, extended, kept

- **D-015 identifier clause: revised** as in A (basename is the identifier, composite, with a
  revision sub-id), and further: a statement's identifier includes a block anchor. What depends on
  it: everything in 5.1.
- **D-062: superseded** as in 2.3, with one addition: a repoint to the same key in the successor
  needs no recorded judgement when the paragraph is byte-identical or the key is kept.
- **D-064: kept**, and used: the successor restates the buried passage in full, which clause 1
  permits. Cost of keeping it: a one-word change re-lands the whole passage and touches every
  citing note and code anchor.
- **The planned `[[specification-subtype]]` and `[[requirement-and-adr-subtypes]]`** (a directory
  that is the specification; dated directories of requirement notes) `[F roadmaps/note-kinds/]`
  are answered differently: the domain directory under `specification/` is the specification, and
  there is no requirement kind. **D-003 reading:** not used.

### 5.6 Agents

| Kind | Author role, full profile | Author role, lean profile |
|---|---|---|
| passage, domain | `product_manager` (subagent; the present TPM broadened to goals, measures and strategy as prose in the domain note) | the main session under skill `product-judgement` |
| term (with invariants) | `domain_modeller` | `domain_modeller` |
| decision, open question | as today | as today |

- **Product judgement:** the method is the skill `product-judgement`; `product_manager` is its
  holder on full machines (one relay through the main session, as today), the main session on
  lean. The agent file is a thin wrapper: role, tools, the skill.
- **`domain_expert` is merged away.** Its analysis duties go to `product_manager` (validating a
  demand against reality is product work); its challenge duty goes to `domain_modeller`, which
  must read every passage to define its terms and state its invariants, and returns every sentence
  it cannot formalise as an objection. Three agents become two.
- **Mechanics once:** skill `kadmos-spec-notes`.
- **Consistency:** `product_manager` (or the lean main session) for passages, `domain_modeller` for
  vocabulary; both work from the stale report.
- **Consumers:** planner cites `#^req-k` and `#^ac-k`; `tla-plus`, `formal_model_writer`,
  `observability_engineer` collect the `^inv-` paragraphs of the live term notes of a domain;
  reviewer C-10 reads the same term notes; `se_output` ids are `billing.term.account#^inv-1`.

### 5.7 Lynkeus — section 6. 5.8 Migration — as W 3.8 with: step 4, `domain_modeller` writes term
notes with invariants and still writes `domain_model.md`, whose invariant list gains a column with
the new anchor ids (the one mapping table of the migration; it disappears with the file at step
6); step 5 merges `domain_expert` into the two remaining roles; step 7, `product_manager` writes
passages, grouping the old `FR-n` list by capability.

### 5.9 Scenarios

- **S1.** `product_manager` lands the passage of 5.3 (or adds `^req-1` to it in a successor if the
  passage exists); `domain_modeller` lands the two terms. G1(d) question: one passage answers
  "what must it do, why, what is open" with no hop; "what does account mean here" is one hop.
- **S2.** Reword of `^req-1` → `r2`, key kept. All links into `r1` are repointed in the same
  change-set (suppose 12 links in 8 notes and 3 code anchors: 15 one-token edits, none judged).
  Meaning change → `r3`, `^req-1` retired, `^req-5` new, `replaced: ["req-1 > req-5"]`. A test
  anchored at `…invoicing.r1.md#^req-1` resolves: note `stale`, successor chain to `r3`, key absent
  there, `replaced` says `req-5` — reported as "meaning changed since referenced". An anchor on
  `#^req-2` is reported "unchanged, repoint".
- **S3.** As A for terms. The invariants of the concept travel with its note, so a redefinition
  (`billing.term.account.r2`) shows in one diff which invariants survived (keys kept).
- **S4.** Split of `^req-1` into `^req-5` and `^req-6` in `r3`, `replaced` lists both. The test's
  anchor is reported with two candidates; `code_follows` on buried `r1` marks work to do.
- **S5.** Two branches add a demand to the same passage: both create
  `billing.spec.invoicing.r2.md` → Git conflict, resolved by hand into one `r2` with both demands
  (their local keys may both be `^req-4`: the resolver renumbers one before landing). Two branches
  adding different passages or terms merge cleanly. No vault counter exists to collide.
- **S6.** The lean main session writes the passage under `product-judgement`; `domain_modeller`
  writes the terms.
- **S7.** `billing.spec.invoicing.r1#^req-1` → path by concatenation, then the paragraph. If not
  live: list `billing.spec.invoicing.r*`, look for `^req-1`, else read `replaced`.
- **S8.** Glossary rows and `INV-n` go into term notes; an invariant over two concepts goes to the
  note of the concept whose state it constrains, with a link to the other.
- **S9.** Passage *dunning* (`billing.spec.dunning.r1`) cites `…invoicing.r1#^req-3` (ten minutes)
  and `billing.term.account.r1`. Invoicing gets `r2` (req-3 replaced by req-4, five minutes);
  account gets `r2` with a changed definition. *Found:* the stale report, split by the computed
  class — links whose key survives, and links whose key is gone or whose term changed meaning.
  Here both of dunning's links are of the second class. *Who:* `product_manager`. *Still valid:*
  targets repointed (`…invoicing.r2#^req-4`, `…account.r2`), display text kept, and
  `confirmed_under` in dunning's frontmatter lists both. *Not valid:* `billing.spec.dunning.r2`.
  *Undecided:* derived; because the unit is a passage, one undecided link marks the whole passage
  as awaiting judgement, though only one of its demands depends on the changed statement — the
  report names the paragraph the link stands in. *Prose against frontmatter:* as A.

### 5.10 Advantages, drawbacks, failure conditions, tentative points

**Strongest advantages.** A reader gets a capability as connected prose with its reasons and its
open points in one load — the only candidate where the readable whole is a landed note and not a
query. Fewest kinds, fewest notes, no vault-minted counter. Judgement in S9 is asked only where a
statement actually changed; rewords and untouched neighbours are separated by computation.
Batching several changes to one capability costs one successor.

**Real drawbacks.** Any change to a passage makes every link and every code anchor into it stale;
the repoints are mechanical but numerous, and code must be edited for each. A one-word reword
re-lands 60 lines; the diff a reviewer wants is between two files in two directories. A demand's
`status` cannot differ from its passage's: one unsettled demand keeps the passage `proposed`, or
the author must move it out. The anchor key (`^req-3`) is mute outside its passage. Anchor
discipline (never reuse, keep on reword) rests on the author until a checker compares revisions.
Descendants that already keep one invariant per note `[U3]` would have two forms side by side.
Per-statement succession needs the hand-written `replaced` list.

**Would make it fail.** No tool for mass repointing: the cost of a reword then falls on a person.
Passages growing past the bound into the monolith this study set out to replace. Obsidian or
Lynkeus not treating `#^key` in the way D-065 assumes `[U]`.

**Tentative.** Comparing a paragraph across two revisions `[U2, new]`; block anchors on plain
paragraphs resolving from `kadmos://` links in the implementation (the standard says so
`[F standards/kadmos-links.md]`, the implementation was not read); that agents answer better from
one passage than from five short notes — no study exists `[G §2.2]`.

## 6. What each candidate asks of Lynkeus

Marks as G8 asks: **T** declared today in `vault.v0` as kadmos uses it · **U** in the language but
not seen used this way in kadmos's own specs · **N** needs something new · — not needed.
"Interim" = covered by the devbox-setup hook script of 2.4 while Lynkeus is not run.

| # | Rule | W | A | P | Interim |
|---|---|---|---|---|---|
| 1 | kinds, homes, closed field sets, status membership, dates | T | T | T | — |
| 2 | `supersedes` / `superseded_by` as inverse edges; `superseded` implies buried and a successor | T | T | T | — |
| 3 | relation fields with non-empty `target_kinds` and `must_resolve` | U (ten fields) | U (same-kind and mapping fields, `confirmed_under`) | U (mapping fields, `confirmed_under`) | no |
| 4 | handle descriptor, vault-unique handle | T | — | — | — |
| 5 | mint counters | N `[O]`: three vault-wide series | N `[O]`: two series per domain | — | manual, collisions silent in W, a Git conflict in A |
| 6 | file name matches the kind's id grammar and its directory | — | N | N | yes (pattern) |
| 7 | at most one live note per item (`lineage` value in W; name before `.r` in A and P) | N | N | N | yes |
| 8 | required sections in order (`Met when`, `Why`, `Open`) | U | U | U | yes |
| 9 | `accepted` forbids an empty `Met when` and a link to an open question that is still open | N | N | N | partly |
| 10 | link-placement patterns of 2.1 | N | N | N | yes |
| 11 | every relation field has its body link and every body link to a statement kind has its field | N — load-bearing | — | — | yes |
| 12 | body links classified by target name and section; at least one term link in a statement paragraph | — | N — load-bearing | N — load-bearing | yes (the name carries the kind) |
| 13 | a landed body's diff touches only link targets; the new target is a live successor of the old; display text unchanged | N (D-062 already asked Lynkeus to tell a move-following link from an edit `[F D-062]`) | N | N | yes |
| 14 | a repointed target is recorded: field moved with it (W) / listed in `confirmed_under` (A, P) | N | N | N | yes |
| 15 | a live statement note with a link to a buried note, not repointed and not pinned → reported; in a record kind → not reported | N (the `stale` class exists for kadmos links in the standard) | N | N | yes |
| 16 | the paragraph under one anchor compared across predecessor and successor; a link to a key absent from the target fails | — | — | N — load-bearing | no |
| 17 | words in `forbidden` used in a note of the same domain | N | N | N | yes; in code it stays with reviewer C-10 |
| 18 | display text against the target's labels (report only) | N | N | N | yes |
| 19 | code anchor on a buried note without `code_follows` → defect | N (awaits `[[lynkeus-resolves-and-checks-code-links]]`) | N | N | no |

Truth of the prose is on no row. On a machine without Lynkeus: Obsidian resolves every link; the
skill and the hook script hold rows marked "yes"; rows 3, 5, 16 and 19 are unguarded.

## 7. Report against the characteristics, goals and tensions (observations, not grades)

### 7.1 Characteristics C1–C13

| | W | A | P |
|---|---|---|---|
| C1 reading coherence | G1 checks (a)–(c) pass on 3.3; parenthesised or list-only links in the examples: 0. Raw target is long and mute (`TERM-005-billing-period-billing`). (d) 1 note + 4 hops, each a basename lookup. (e) one screen | same checks pass on 4.3; 0. Raw target says kind, domain, revision. (d) 1 + 4 hops, paths computed. (e) one screen | pass on 5.3; 0. (d) what, why, open with no hop; meaning of a word 1 hop. (e) bound: 7 demands, about 80 lines — not one screen |
| C2 continuity of reference | prose link, field and code anchor all name a revision; current and "changed" found by walking `superseded_by` and reading `change`; item = `lineage` | the same three name `…rN`; item and "a later revision exists" visible in the name; sort of change from `change` | the same three name `…rN#^key`; key present in successor = same statement; absent = changed, with `replaced` |
| C3 identifier fitness | grammar and minting as today; counter on all kinds but `domain`; no path from id (search); rename/re-domain/burial leave the handle alone; landed ids untouched | regular grammar; counter on two kinds; path by concatenation; rename and re-domain make a new item; burial keeps the name; landed ids untouched | regular grammar; no vault counter; path by concatenation plus fragment; as A on rename, re-domain, burial |
| C4 cost and trace (S2 reword / S3 rename+redefine / S4 split) | each step 1 created, 1 moved, 1 frontmatter edit, 2 ids; split 2 created, 4 ids; trace `change` + `lineage`; citing notes: 2 edits each (body, field) | same file counts, 1 id per step (plus 1 counter on split); trace in the name and `change`; citing notes: 1 edit each | same file counts per passage however many demands change, 1 id; trace computed per paragraph + `replaced`; citing notes: every citer of the passage, 1 edit each |
| C5 vocabulary power | S3 worked in 3.9; homonyms differ by handle and slug; five mapping fields; `forbidden` list; rename ≠ redefinition by `change` | S3 in 4.9; homonyms differ in the first segment of the name; same fields; rename changes the name, redefinition the revision; Obsidian completion from `aliases` | as A, plus the concept's invariants in the same note |
| C6 conformance | revises D-062 (owner ruling); D-015 untouched; nothing silent | revises D-062 and the D-015 identifier clause, narrows D-014; named in 4.5 | as A, extended to block-anchored statement ids; answers two roadmap items differently; named in 5.5 |
| C7 demand on Lynkeus | 11 N, 2 U; load-bearing and unverified: row 11 | 12 N, 2 U; load-bearing and unverified: row 12 | 12 N, 2 U; load-bearing and unverified: rows 12 and 16; no minting |
| C8 economy | 4 new kinds + `term` reworked; about 20 new fields; 0 agents added or removed; 1 skill; 1 hook script. Cases expected (D-007): descendants' invariants, scenarios, glossaries `[U3]` | 4 new kinds + `term`; about 12 new fields; 1 agent removed; 2 skills; 1 script | 2 new kinds + `term`; about 11 new fields; 1 agent removed, 1 renamed; 2 skills; 1 script |
| C9 ownership and lean | table 3.6: no empty cell; requirement has a different author role per profile; owner reached through 1 relay on full; consistency: `consistency_checker` | table 4.6: same author in both profiles for every kind; 0 relays; consistency: the kind's author | table 5.6: passage has a different author per profile; 1 relay on full; consistency: the kind's author |
| C10 migration | 8 steps, each a stopping point; smallest distance from `config`'s present table (`REQ-NNNNN`, `INV-NNNNN` already named there `[F DS/dot_ai/skills/config/SKILL.md:73-74]`) | 9 steps; ids in `config` and `tla-plus` rewritten; `INV-n` numbers carried into ids | 9 steps; one temporary mapping column; the `FR-n` list must be regrouped by capability, which is judgement, not transcription |
| C11 assumption load | Lynkeus typed targets and agreement check; property links in backlinks | dots in basenames; `aliases` free for labels; body-link checks; per-domain minting | all of A except minting, plus paragraph comparison and fragment resolution; that passages stay short |
| C12 coherence of the whole | relation fields (form) are what `consistency_checker` (agent) reads and what the agreement check (Lynkeus) guards; the hook script covers the check until then | the name grammar (form) is what lets the main session load files without lookup (agent), lets the script classify links (interim) and makes collisions Git conflicts (no Lynkeus needed) | anchor continuity (form) is what limits S9 judgement (agent work) and it is real only once row 16 exists (Lynkeus); before that it is the author's word |
| C13 running cost, S1 | sessions: main, TPM, expert; notes written 1–3; loaded for G1(d): 5 | sessions: main, modeller; written 1–3; loaded: 5, no lookups | sessions: main, product manager, modeller; written 1–3; loaded: 2–3, but each longer |

### 7.2 Goals G1–G10

| | W | A | P |
|---|---|---|---|
| G1 | reached for the human; partly for the session (heavy raw text) | reached | reached, with a longer unit; (e) by stated bound |
| G2 | partly: needs a tool to walk the chain; three states distinguishable by report | reached for revisions of one item; partly across a rename (chain walk) | reached per statement while the passage keeps its name |
| G3 | partly: declared and minted, but counters everywhere and no path (T1 and T2 traded for no change to D-015) | reached | reached; statement keys are writer-minted and local |
| G4 | reached; relations checked as fields | reached; relations checked only if row 12 exists | reached for the passage; a single demand has no status of its own |
| G5 | reached | reached | reached |
| G6 | reached; small change costs 2 ids and two edits per citer | reached; cheapest per change | reached per capability; costliest in citer edits |
| G7 | partly: one relay stays; requirement author differs by profile | reached | partly: one relay on full; author differs by profile |
| G8 | reached as a list; most rules new | same | same |
| G9 | reached | reached | reached, with a judgement step in regrouping |
| G10 | reached minimally: `goal` kind, `measure` owned by the product role | same | reached with no kind: goals as anchored paragraphs of the domain note |

### 7.3 Tensions, and the direction each candidate takes

| | W | A | P |
|---|---|---|---|
| T1 sayable id / stability | stability: mute handle | sayable; rename and re-domain cost a new item | sayable; same cost |
| T2 id → path / dated paths | lookup kept | new kinds are not dated; id is the path | same as A |
| T3 woven prose / checkable relation | both carriers, agreement checked | prose only; checkable by name pattern and section | same as A |
| T4 immutability / living glossary | immutability; mechanical repoint for rewords | same, cheaper per step | same; invariants ride with the concept |
| T5 atomic / readable whole | atomic; whole = domain note + backlinks | atomic; whole = directory + domain note | readable whole is the note |
| T6 lean / one author | two holders of one role | one | two holders of one role |
| T7 item identity / loud drift | drift loud (stale link), item quiet (field) | both in the name | both in the name and anchor |
| T8 one home / several domains | field | level under each home | level under each home |
| T9 cases first / kinds now | goes ahead of cases by owner instruction (O4); 4 kinds exposed | same; 4 kinds | 2 kinds exposed |
| T10 dense counters / invented ids | dense, vault-wide | dense per domain for two kinds; names elsewhere fail loudly when invented | no counters; an invented name fails to resolve |
| T11 direct talk / independent challenger | independent author, relayed | direct talk; independence moved to a challenger after the draft | independent author, relayed; challenge by the modeller |
| T12 curator / immutability | audit, findings, mechanical repoints | same, by the kind's author | same |
| T13 English, Latin / Russian words | `preferred` is a plain string and may hold any script `[I — D-006 bans Cyrillic in aliases and ids, not in other fields]`; slug stays Latin | hurts: the label is in `aliases` and in the id, both Latin-only; a Russian preferred term would need a separate `preferred` field | same as A |

## 8. What would reverse a comparison (PSDA.9)

| If this turns out true | Effect |
|---|---|
| Lynkeus cannot read body links at all and will not learn to | A and P lose their only relation check; W's frontmatter fields become the one checkable carrier |
| Lynkeus can read body links by section | W's double statement buys nothing |
| Obsidian mishandles basenames with dots, or the typed-id role rejects label aliases | A and P need another separator or lose the completion synergy; W unaffected |
| The descendants already hold hundreds of `INV-NNNNN` / `REQ-NNNNN` notes | W is an extension; A and P introduce a second form beside a living first one |
| No tool repoints links in bulk | P's reword cost falls on people; A and W degrade less |
| The owner cites requirements by number in talk and commits | favours W and A over P's `invoicing#^req-3` |
| The owner wants a judgement even after a declared reword | every candidate's reword cost rises to its meaning-change cost; P loses most |
| Agents answer worse from many short notes than from one passage (or the reverse) | decides T5; no evidence either way |

## 9. Synergies, and elements worth combining with other planners' candidates

**Inside the candidates.**
- *Piped link + repoint rule (all).* The rule written for reading (display text carries the phrase)
  is the same thing that makes repointing a pure target change, and the leftover display text is a
  computable record of which label the author used — one choice pays for G1, S9 and rename lag.
- *Statement / record kinds (all).* One declaration per kind closes the drawback of the repoint
  rule (it would otherwise flag every historical decision).
- *`change` on the successor (all).* It is the trace G6 asks for and it is what lets a reword be
  repointed without judgement, which is what makes immutability affordable for a glossary.
- *W:* the frontmatter relation is at once the checkable edge, the query surface for Bases and the
  record of the S9 judgement; its cost (double statement) is closed by the agreement check.
- *A:* the name grammar pays five times — path without lookup, kind and domain readable by an
  agent, item and revision both visible, branch collisions as Git conflicts, link classification
  without resolution — and its cost (unreadable file list for a human) is closed by `title` and,
  for terms, by aliases that make Obsidian write the wanted link form by itself.
- *P:* anchor continuity pays for item identity, for the computed trace and for narrowing S9; the
  passage pays for T5 and for economy; its cost (mass staleness) is closed only by a repoint tool.

**Worth carrying into any other candidate** `[I]`: the writing rules of 2.1 with their checkable
subset; the statement/record split; the display-text-against-labels signal; `code_follows` on the
buried note as the answer to CAD-FR-32; the hook script as the interim guard with a deploy test
pinning it to the kadmos standard; label aliases on term notes wherever the handle does not occupy
`aliases`; block anchors on acceptance cases so that a plan cites them instead of rewriting them;
the revision suffix `.rN` on a name-keyed kind even in a design that keeps counters elsewhere
(for instance W with A's naming for `term` only); glossary authored before the first requirement.

**Not relied on, flagged for the owner:** putting the preferred term in frontmatter so that a
rename is a frontmatter edit and not a successor. Frontmatter is editable today, so it is formally
open, but a label is part of what a glossary entry states, and brief §7 forbids relying on
in-place change of a landed statement. All three candidates treat a rename as a successor.

## 10. A.7 review of this file

1. **Acting subject.** Rules are followed by a session or checked by Lynkeus or the hook script;
   kadmos "declares", agent files and skills "describe". Repaired: "the frontmatter relation
   records the judgement" — a field records nothing by itself; the role that judged edits it, and
   the commit says who.
2. **Distinctions only where used.** Role against holder is used in the three author tables (the
   product role is held by a subagent or by the main session depending on profile). Skill
   (`product-judgement`, a description of a method) against the work of writing a note is used in
   4.6 and 5.6. Capability is not invoked.
3. **Description boundary.** A project's specification (P of `01_goals.md`), the vault form and the
   agent set stay three descriptions; kadmos's own standards are named as where the form's rules
   land, not as specification notes.
4. **Method and work.** Migration lists are planned orders; scenario walks are what would happen,
   not what was done; the measurement in 0.2 is the one piece of performed work and its method is
   stated.
5. **Episteme and carrier.** Note, statement, item, concept, term, identifier, path are kept apart:
   in A and P the identifier and the basename are the same *string* by rule, and the path is
   computed from it — three things, one spelling; "the same statement" in P is a claim made by
   keeping an anchor, checkable only by comparing paragraphs. The kind stays named `term` although
   its note states a concept and lists the terms that designate it; said in 3.2 by field names
   (`preferred`, `admitted`, `forbidden` are terms; the body defines the concept). In W the handle
   identifies a revision and `lineage` an item; neither is the note.
6. **Grouping.** No "the agents" acts; each table names a role and, where it matters, its holder.

**A point about the characteristics, reported against as given.** C4 counts file operations and
ids per change. After the owner ruling, the larger cost of a change is the repointing of citing
notes, which C4 does not name. I report it in the last column of each evolution table and in the
C4 row; a reviewer may want to weigh it explicitly.

## 11. Tentative, unverified, and not done

**Unverified premises, with the test that would settle each.**
- Obsidian resolves a wikilink to a basename containing dots (A, P) — create
  `billing.term.account.r1.md`, type `[[billing.term.account.r1|account]]`.
- Obsidian lists links held in properties among backlinks, and completes a link from `aliases`
  as `[[file|alias]]` (W's entry point; A's and P's synergy) — the second is in Obsidian's help
  `[R identifier_schemes.md:291, read]`, the first is recall.
- Block anchor keys accept `req-1` (letters, digits, hyphen) — recall.
- Everything marked U or N in section 6: Lynkeus's source was not available.
- What the descendant vaults already hold (U3): whether new kinds collide with theirs.
- The measurement in 0.2 covers kadmos's own notes only, written mostly by agents under kadmos's
  rules; it says nothing about apme or daidalos beyond CAD-FR-21's single quoted example.
- Whether Bases is, or may be, admitted to the Obsidian profile — no candidate depends on it.

**Inferences presented as design, not as settled:** the statement/record split; mechanical repoint
after a declared reword; `code_follows`; treating re-domaining as a new item; merging
`domain_expert` away (P) or turning it into a challenger (A); that the main session can hold the
product role without losing the quality an independent draft gives — never measured (K14).

**Not done.** No reading of Lynkeus, the descendants, or a real `spec.md` / `domain_model.md`.
No test in Obsidian. The Codex TOML adapters, the Antigravity copies and `tests/deploy` were
located but not read line by line; the migration lists name them without per-file edits. FPF
C.38, C.39, C.40 and C.32 were read at the level of their conformance lists only. I did not rank
the candidates.

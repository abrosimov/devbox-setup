# Planner D — candidates derived from the flow of work (stage 2 of 4)

Stands on `00_owner_brief.md` (including section 7, the owner ruling on immutability and link
repointing) and `01_goals.md`. Nothing here is implemented; no file but this one was written.

**Marks.** `[F path:line]` fact read in this session · `[R tag]` finding of the research notes or
report with its own tag (read / search / recall / inference) · `[O]` owner statement in the brief ·
`[I]` my inference · `[U]` unverified premise a candidate rests on. Path shorthand: `AG/`, `SK/`,
`CMD/` = `roles/devbox/files/dot_ai/{agents,skills,commands}/`; `BIN/` =
`roles/devbox/files/dot_claude/bin/`; `K/` = `/home/user/kadmos/`. "The note on agents" is
`research_notes/Specification and ontology in Kadmos/current_agents_and_artifacts.md`; "the note on
roles" is `product_vs_spec_writer_roles.md` in the same directory.

**Words.** As in `01_goals.md` §0. Two additions used throughout: an **agent role** is a description
(an agent file or a skill); its **holder** is the model session that follows it in one run — the
main session, or a subagent session the main session started. A **run** is the work of one holder
from brief to return, committed alone under one `Agent-Run` trailer `[F SK/workflow/SKILL.md:304]`.

**FPF patterns applied, and what each changed here.**
- PSDA.1 — eight formulations of the problem instead of one ("retarget three agents"); five carried
  forward as the axes on which the candidates differ, two folded into a base all candidates share.
- PSDA.5 / C.38 — each candidate is a whole way to the same result (a project's specification kept
  as vault notes that every consumer can act on, in both profiles), described on the same parity
  questions (section 3.0); the present arrangement and "retarget only" are kept as the baseline, not
  as a candidate.
- B.5.2 / B.5.2.1 — three rivals kept alive that differ in who holds product judgement, who lands a
  note and how continuity of reference is obtained; I do not rank them.
- C.40 — reuse before invention: the `Agent-Run` convention, `agent-artifact` working records,
  the stop-list protocol for subagents, `statement_checker`, `consistency_checker`, the advocate
  round, kadmos's `sections` and typed-edge clauses, the "one change-set" rule of
  `K/standards/kadmos-links.md`, BMAD v7's persona-skill over one document skill, OpenSpec's delta.
- C.39 — for each mechanism I say what input it needs and what defeats it (the "fails if" lines).
- C.32 — each candidate is stated as parts, what each part carries, and how the parts
  need each other (row C12 of each candidate and the synergy list of section 8); C.32.MWA was not opened.
- A.15.10 — every hand-off in a candidate lists what it carries (question, what is settled, what is
  tentative, locations, next operation).
- PSDA.9 — section 7 lists the observations that would flip the comparison.
- A.7 — the vocabulary above and the review in section 9.

---

## 1. Plural problem formulations (PSDA.1)

The receiving inquiry is fixed: *how is a project's specification kept in a kadmos vault and who
writes it, so that the owner can choose one whole arrangement*. The formulations vary what is
treated as the thing that is wrong.

| # | Formulation | What is central | What it suppresses | Evidence it needs | What it would change downstream |
|---|---|---|---|---|---|
| P1 | Three agents write to a directory that no longer exists | the agent files | who holds judgement; lean; consistency over time | none beyond `[F AG/technical_product_manager.md:152]` | retarget the three agents to the homes of `SK/config` — the baseline |
| P2 | Product judgement sits in a session that cannot hear the owner | where the interview happens (K14) | independence of the challenger | a measured relay loss (none exists `[R inference]`) | the product role becomes a main-session posture, or gets a direct line |
| P3 | The note form has no carrier that reaches every writer in every profile, and nothing checks a note when it is written | the method description and its checking (KP, K12) | content quality | whether hooks fire for a vault outside the repository `[U]` | one skill + one script + one write-time hook, or one landing hand |
| P4 | Readers load a 5–8k-token file to use three paragraphs | what a consumer is handed and loads | writers | token counts on a real `domain_model.md` (none examined, U7) | briefs carry note locations; a derived vocabulary view replaces the glossary table |
| P5 | Two agents discover the same entities, invariants, events and constraints at two levels of formality | ownership per sort of statement | pipeline order | a real pair of `domain_analysis.md` / `domain_model.md` (none, U7) | split by kind owned instead of by phase; or merge |
| P6 | The specification lives as long as the product; every role-holder lives one run | who owns the notes between tasks; revalidation after change (owner ruling, S9) | per-task speed | how often landed statements are superseded `[U]` | a curator, a steward, or a gate at landing |
| P7 | The lean profile is already the arrangement the tools of 2025–26 converged on; the full profile is the outlier | profile parity | the value of role independence | owner's experience on the work machine | full and lean share the specification step; they differ only downstream |
| P8 | Specification work has no run-level protocol: no `step` value, no commit rule, no record of what a run decided | the run and its commit | note form | none beyond `[F SK/commit-and-pr-text/SKILL.md:88]` | new `step` values; notes carry `run`; verdicts are working records |

**Material plurality.** P2, P3, P5, P6 and P7 lead to different role sets and are the axes of the
candidates. P4 and P8 change every candidate the same way and are in the shared base (section 2).
P1 alone is the baseline: it leaves the requirement kind without an author on a lean machine
(`technical_product_manager` is in the lean exclude list `[F roles/devbox/defaults/main/core.yml:174]`),
leaves the relay in place, and leaves KP untouched; it is kept as a stepping stone (migration step
M0–M2 below is exactly P1 done safely), not returned as a candidate.

**Incompatible pairs.** P2 against the reason `domain_expert` exists ("challenges PM assumptions"
`[F AG/domain_expert.md:3]`): a judgement held in the main session cannot also be the independent
challenger — the challenger must stay a separate holder. P3's "one landing hand" against P7's
"fewest sessions". These are tensions T11 and T6 of the goals and are resolved differently per
candidate.

**The three candidates in one line each.**
- **D1 — Posture and skill.** Product judgement is a skill the main session follows in both
  profiles; specialists own kinds; every writer writes its own notes through one skill, one script
  and one hook; a read-only auditor curates. Identity of an item is in the identifier
  (`REQ-42.2`).
- **D2 — Product manager and desk.** A broadened product-manager agent stays accountable for
  content; one steward agent lands every specification note from authors' drafts and does all
  bookkeeping and curation. kadmos's identifier scheme is left as it is.
- **D3 — Analyst and ontologist, domain first.** One analyst agent absorbs the TPM and the domain
  expert; the modeller becomes the standing owner and curator of each domain's vocabulary; domains
  are a directory level and a segment of every identifier (`billing.R12`, `billing.account`).

---

## 2. What the flow forces in every candidate (shared base)

Each candidate below is *this base plus its own choices*; a candidate that departs from a base
element says so. The base is stated once so that the candidates stay comparable on the same
parity questions (C.38 check 4), not to mix one candidate's strengths with another's costs.

### 2.1 What a consumer is handed and loads (P4)

Today ten readers are told to open `domain_model.md` and "use these exact terms"
`[F AG/software_engineer_go.md:99-104; AG/code_reviewer.md:248-252]`, and the commands resolve
`VAULT` but pass only branch variables to the agent `[F CMD/techne-domain-analysis.md:74]`.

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
- **B3 — the same script can print the legacy shape** (`vocab --legacy` gives the
  `Term | Definition | Context | Aliases` table and the `ID | Predicate | Description | Severity`
  table of `[F AG/domain_modeller.md:181, :211]`). It exists only for migration (G9): a consumer not
  yet switched, the Codex and Antigravity followers and the `tla-plus` eval fixtures keep an input
  while writers already write notes.
- **B4 — structured outputs follow.** `se_output.schema.json` `domain_compliance`
  `[F roles/devbox/files/dot_claude/schemas/se_output.schema.json:164-193]`:
  `terms_mapped[]` gains optional `concept` (the term note's id) beside `domain_term`;
  `invariants_implemented[].id` and `requirement.id` take the vault id; both additions are optional
  until migration step M7. `unit_tests_writer` already joins on these fields
  `[F AG/unit_tests_writer.md:230-231 via the note on agents]`.

### 2.2 The kinds the flow needs (smallest set; D-007 status per kind)

Derived from what the three agents write today `[F AG/technical_product_manager.md:313-408;
AG/domain_expert.md:389-533; AG/domain_modeller.md:170-292]` and what the consumers join on.

| Kind | Home | Carries | Replaces today | Cases (D-007) |
|---|---|---|---|---|
| `requirement` (new) | `requirements/` | one demand, how it would be known to be met, its boundary; `kind: functional \| quality \| constraint` | `FR-001` blocks, NFR bullets, the expert's constraint rows, the planner's `FR-n`/`AC-n` restatement | `REQ-…` notes in daidalos per CAD-FR-19/CAD-FR-32 `[R read through request files; vault not read — U3]`; the `Need / Requirement / Acceptance` shape of 34 landed requests `[F K/requests/.vault-spec.txtpb]` |
| `invariant` (new) | `invariants/` | one rule that always holds, as a sentence, with an optional predicate | expert's numbered prose list, modeller's `INV-n` rows | `INV-00017` in daidalos (CAD-FR-32) `[R, U3]`; `INV-n` joins in `se_output` and `tla-plus` `[F]` |
| `term` (declared, empty; extended) | `vocabulary/` | one concept of one bounded context and the words for it; commands, events, actors, aggregates and states are terms with a `category` | the Ubiquitous Language table; Commands / Events / Actors tables of both agents | declared with zero notes `[F K/vocabulary/.vault-spec.txtpb]`; first note sets the precedent — ahead of cases, marked |
| `bounded-context` (new) | `contexts/` | one domain: its purpose, classification, what is in and out, its relations to other contexts | the modeller's `Bounded Context:` sections and context map; the free string `bounded_context` | the modeller template; no vault case — ahead of cases by O4 default, marked |
| `goal` (new) | `goals/` | one outcome for a named persona and the measure that would show it | Personas & Goals, the expert's Quality Metrics table | TPM and expert templates only — ahead of cases; the one kind added for G10 (O6 default: one place, one owner) |
| `decision`, `open-question` (kept) | as today | a choice with its reason; a question only the owner can answer | Key Decisions, `decisions.md`, `D-1` rows, Open Questions, Open Challenges, Blockers | kadmos's own |
| `agent-artifact` working record (kept; CAD-FR-34 pending) | `agent_artifacts/<yyyy>/<mm>/` | what a run found: research, analysis with assumption verdicts, an audit, a revalidation record | `research.md`, most of `domain_analysis.md` | `[F SK/config/SKILL.md:91-116]` |

Not added: scenario (acceptance examples are blocks of the requirement note, addressed
`…#^a2`, stable because a landed body is immutable `[F K/standards/kadmos-links.md, "Grammar"]`),
work stream (belongs to the planner's redesign, outside this question), persona, metric,
assumption, risk, experiment (prose inside `goal` notes and working records until cases exist —
the note on roles prices the broad reading at eight kinds `[R inference]`).
`external-feature-requirement` is left exactly as it is (O9: its 34 landed notes stay valid): it
is a demand addressed to *another vault's owner*, travelling between vaults; `requirement` is a
demand on *this product*. They share section names, not a contract.

**U8 — requirement against decision against standard (same answer in all candidates).** A
`requirement` or `invariant` states what must hold of the product for as long as the note is live;
a test of the product could check it. A `decision` records that at one moment one option was chosen
over others and why; nothing tests it, and it stays true as a record after the product changes. A
`standard` governs how the vault and the work are done, not the product. Where a sentence could be
either ("reminders go by email only"): if it was *chosen among alternatives* it is a decision, and
the requirement that follows from it says so in prose with a link.

### 2.3 The requirement note (G4), same shape in all candidates

- **One note is one demand**: one actor or trigger, one obligatory response, one boundary. If the
  acceptance examples need two different triggers or two different responses, it is two notes.
- **Sections, closed and ordered**: `Demand`, `Acceptance`, optional `Boundary`. `Acceptance`
  holds the examples (Given / When / Then as sentences, each ending in a block id `^a1`) or, for
  `kind: quality`, the threshold and how it is measured. A note without `Acceptance` is detectably
  incomplete through kadmos's `sections` clause (used today only by katoptron
  `[F K/katoptron/.vault-spec.txtpb:64]`).
- **Acceptance criteria are authored once**, by the author of the requirement. The planner stops
  restating `FR-n` and writing `AC-n` `[F AG/implementation_planner.md:234-333 via the note on
  agents]`; a plan row cites the requirement and the block (`REQ-… ^a2`). The never-existing
  `bdd-spec-writer` leaves `SK/config`.
- **Relations.** To the decision behind it, the open questions on it, the terms it uses, the goal
  it serves and the invariants that bind it. Where they live differs per candidate (sections 4.2, 5.2, 6.2).

### 2.4 The prose-link rule (G1; answers CAD-FR-21 by a kadmos standard, not by the request)

A link stands on the words that name the linked thing, as the display text of the wikilink; the
sentence reads the same with the brackets removed. No link in parentheses after a restatement, no
bare link as a list item, no section made only of links. The first mention of each note is linked;
later mentions are plain words. A bare link stays right in frontmatter and when a sentence talks
about the note itself. Display text is the writer's words in the sentence, not a quotation of the
target, so it does not fall under D-064's rule against restating a predecessor `[I — the standard
must say so; CAD-FR-21 asks the same question]`.

### 2.5 Run conventions for specification work (P8)

Reused from the branch: the main session commits each run alone with one `Agent-Run` line and
pushes; subagents never touch Git; notes carry `run` and are linked to commits through run ids,
never commit ids `[F SK/config/SKILL.md:103; SK/commit-and-pr-text/SKILL.md:50-95 via the note on
agents; SK/workflow/SKILL.md:304]`. Added:

- `step` gains `specify`, `challenge`, `model`, `revalidate`, `audit`
  (today: `implement, test, review, review-fix, prove-finding` `[F SK/commit-and-pr-text/SKILL.md:88]`).
- Every specification note carries `run` and `authorship: agent | human`. The trailer does not list
  note ids: ids may still be provisional on a branch, the `run` field is not.
- A body may be corrected until the note lands on the default branch; from landing only link
  targets may change (2.7) `[F SK/config/SKILL.md:105; K/standards/agent-contributions.md]`.
- **Work machines.** The lean profile is the `work` profile, and on a work machine the vault is a
  directory outside the repository whose commits are left to its owner `[F SK/config/SKILL.md:43,
  :109-111]`. So on a lean machine a specification note is *not* in the branch's commit; "landed"
  means landed in the vault's own repository. Every candidate inherits this; it is the weakest
  point of S6 and is marked there.

### 2.6 Form lives in the vault; devbox-setup carries procedure (removes K1 at the root)

kadmos distributes, with each kind, a template (`templates/requirement_template.md`, …) and the
directory specification. The devbox-setup skill that tells a session how to write a note does not
restate field lists or section names: it tells the session to read `{VAULT}/templates/<kind>` and
to run the script, which reads `{VAULT}/<home>/.vault-spec.txtpb`. What `SK/config` got wrong
(homes and ids kadmos never accepted, the buried anchor form) was form restated in the wrong
repository `[F SK/config/SKILL.md:71-86 against K/standards/kadmos-links.md]`. *Fails if* the
descendant vault's templates lag kadmos's — then the vault is still self-consistent, which is the
property a writer needs.

### 2.7 Revalidation after supersession — the mechanism (S9; roles per candidate in 4.8, 5.8, 6.8)

Owner ruling `[O brief §7]`: a landed body stays immutable; the one admitted change is a link
repointed to the successor of a superseded note; repointing is a judgement on whether the note is
still valid. Today D-062 allows a link target to change only so that it keeps resolving to *the
same* note after a move, and forbids pointing it at a different note
`[F K/decisions/2026/11/D-062-…md, Decision 2–3]`. Every candidate therefore extends D-062 point 3
by one case.

1. **Trigger.** A change-set buries note P and lands successor S, which declares the sort of
   change in `change: reword | rename | meaning | split | merge | retire` (the trace G6 asks for;
   F.13 names five of these, OBO adds "exact replacement" against "candidate" `[R read/search]`).
2. **Finding the dependents.** The script (`kadmos_note.py dependents <P>`) lists every *live*
   note with a body link or a frontmatter relation to P, and every code anchor on P's path.
   Exempt, because pointing at a buried note is their purpose (D-064 point 3): `supersedes`
   fields, working records, and the bodies of `decision` notes (reported, never required).
3. **The state "not yet judged" is not written anywhere — it is the stale link itself.** A live
   note with a link to a buried, superseded note is *unconfirmed*. No status field is edited on
   the dependent (the ruling admits link changes only), and D-020 holds: the state is derived.
4. **Outcomes, per dependent N — one judgement per dependent even when several of its targets
   changed** (the owner's case: A and B revised, C links to both; C is judged once against A′ and
   B′ together):
   - **still valid** → N's link targets are repointed to the successors: in the body, the target
     only, display text and every other byte unchanged; in frontmatter, the relation value. Trace:
     one *revalidation record* per run (a working record: for each dependent the causes
     `P → S (change)`, the verdict, one sentence of reason, the role that judged), with an `about`
     list naming the dependents so that Obsidian's backlinks show a note's revalidation history;
     and the commit of that run, `Agent-Run: {"run":"<slug>/<n>","agent":"<role>","step":"revalidate"}`.
     The statement is not touched.
   - **no longer valid** → N's author role writes a successor N′ that links to S; N is buried;
     N's own dependents enter the same procedure. The cascade ends at a fixpoint or at an open
     question.
   - **undecided** → an `open-question` whose `blocks` names N is written; N keeps its stale link.
     A reader in Obsidian sees it two ways: the link opens a buried note whose frontmatter names
     its successor, and N's backlinks pane shows the question. A consuming session sees it because
     the brief is built through `kadmos_note.py show`, which prints
     `UNCONFIRMED: links superseded <P> (successor <S>, change: meaning); blocked by OQ-…` above
     the note.
5. **One change-set.** The supersession and the verdicts on its dependents land together, or the
   dependents left over are each covered by an open question. This copies the rule kadmos already
   has for a lock change: "The lock change and the answers to that report land in one change-set"
   `[F K/standards/kadmos-links.md, "Dependencies"]`. Consequence: on the default branch a live
   specification note is either confirmed or visibly blocked — never silently stale.
6. **Weight of the judgement follows the declared sort of change.** For `reword` and `rename` the
   successor's author has declared the meaning unchanged; the holder running the supersession may
   confirm all dependents in one pass, each still listed in the record. For `meaning`, `split`,
   `merge`, `retire` each dependent is judged by the role that authors the dependent's kind.
   After a `rename`, a dependent's display text still shows the old word (it is immutable); that
   is a *valid but dated wording* verdict, and the note is reworded only when it is next
   superseded for another reason.
7. **Prose link against frontmatter relation.** Both are repointed; they differ in what they
   oblige. A typed relation (uses a term, rests on a decision, serves a goal, bound by an
   invariant) is a dependency: its target's supersession *requires* a verdict. A body link whose
   target kind yields no relation (a sideways mention) is repointed in the same pass and listed in
   the record, with no separate judgement.
8. **What Lynkeus must detect and enforce.** (a) a diff of a landed body is admitted only if it
   changes link targets, each new target being a successor (through `superseded_by`, any number
   of steps) of the old one — an extension of the D-062 check `[needs something new]`; (b) every
   live note with a link or relation to a buried, superseded note is reported, and the landing
   fails unless an open question `blocks` that note `[new]`; (c) a relation and the body link it
   corresponds to point at the same revision `[new]`; (d) `change` is present whenever
   `supersedes` is non-empty `[an implication on a non-empty list — not seen in kadmos's specs]`.
   Before Lynkeus runs here: the script reports (b) and the write-time hook refuses (a).
9. **Code anchors.** Code is not a note; an anchor is repointed by whoever owns the file (an
   engineer or a test writer in the full profile, the main session in the lean one), the reviewer
   checks that no changed file keeps an anchor on a buried note, and an anchor left on purpose
   waits for kadmos's answer to CAD-FR-32, which is still open
   `[F K/standards/kadmos-links.md, "Resolution"]`. No candidate invents a pin syntax: D-065 fixed
   the anchor as marker plus one link.

### 2.8 Corrections that are not choices (migration step M0 in every candidate)

`SK/config` and `SK/tla-plus` still show `ariadne-kadmou[<slug>|implements|kadmos://…]`,
`tests`, `evidences` and `anchored_by` `[F SK/config/SKILL.md:84-86; SK/tla-plus/SKILL.md:42-50
via the note on agents]`; kadmos's form is `ariadne-kadmou[<kadmos-link>]` with no slug and no
relation `[F K/standards/kadmos-links.md, "Links from code"]`. Both skills are corrected to it,
`bdd-spec-writer` is removed from the table, and `SK/shared-utils` stops saying `PLANS_DIR` is
"configured in `config`". This step has no dependency on any other.

---
## 3. The candidates

### 3.0 Parity questions asked of each (C.38)

Who holds product judgement and how many relays lie between the owner and a landed note · who
puts a note on disk · where the method of writing a note is described and what checks it at write
time · who curates and what that role may do · who judges revalidation (S9) per kind and profile ·
what a reference refers to · how a domain is carried · what Lynkeus is asked for · what is deployed
on a lean machine · which files change and in what order.

---

## 4. Candidate D1 — Posture and skill

**In one paragraph.** The product-manager capability is a *skill* (`product-shaping`) that the main
session follows in both profiles, started by one command (`/techne-spec`); the session that talks
to the owner is the session that decides and writes requirements and goals. `domain_modeller`
owns the words and the rules (terms, invariants, bounded contexts) and is never skipped — it has a
light "vocabulary pass". `domain_expert` stops producing a model and becomes what its description
already says it is, an independent challenger whose output is a working record. Every writer
writes its own notes through one skill (`kadmos-notes`), one script and one write-time hook. A
read-only `spec_auditor` curates. Because many holders write in parallel, the vault form is built
so that an identifier needs no lookup: it is the file name and the link target, and it says which
revision of which item was meant.

### 4.1 First answers

- **What a reference refers to.** One landed note — a *revision* — and through its identifier the
  *item*: `REQ-42.2` is revision 2 of item `REQ-42`. A prose link, a relation field and a code
  anchor all name a revision (D-065's link by path is kept: the path is `requirements/REQ-42.2.md`).
  The item is reached without walking a chain: the one live file matching
  `requirements/REQ-42.*.md`. "Changed since referenced" is visible in the reference itself: it
  says `.1`, the live note says `.3`.
- **O2 (do anchors follow the item or stay on the revision).** They stay on the revision and are
  repointed by a judgement (2.7); nothing follows silently, which keeps D-065's reason for linking
  by path (T7).
- **U4 — a domain** is a note of kind `bounded-context` in the same vault; every specification
  note names it in a typed relation `bounded_context`. For terms the context is also the first
  segment of the identifier, because a concept-in-a-context *is* identified by its context
  (D-065 item 7: the same word in two contexts is two terms). For requirements, invariants and
  goals the context is a field only, so reclassifying one does not change its identity (T1).
- **U8.** As 2.2.

### 4.2 Vault-form side

**Identifiers and paths (G3).** The file basename is the identifier, with no slug; homes are flat.

| Kind | Grammar | Example → path | Who mints | Counter | On rename / re-domain / burial |
|---|---|---|---|---|---|
| `requirement` | `REQ-[1-9][0-9]*\.[1-9][0-9]*` | `REQ-42.2` → `requirements/REQ-42.2.md` | item number: Lynkeus at landing (interim: the script, against the default branch); revision: previous + 1, by the script | yes — requirements are cited by number in plans, commits, review findings and test names | title is not in the id, so renaming costs nothing; context is a field; burial moves the file to `graveyard/<yyyy>/<mm>/REQ-42.1.md` with `retained_from`, id unchanged |
| `invariant` | `INV-…\.…` | `INV-9.1` → `invariants/INV-9.1.md` | same | yes — joined on by `se_output` and TLA+ properties | same |
| `goal` | `GOAL-…\.…` | `GOAL-3.1` → `goals/GOAL-3.1.md` | same | yes, weakly — few notes; kept for uniformity of grammar | same |
| `term` | `[a-z][a-z0-9-]*\.[a-z][a-z0-9-]*\.[1-9][0-9]*` (context . key . revision) | `billing.account.2` → `vocabulary/billing.account.2.md` | the modeller names it; the script checks it is free | **no** — a concept's natural key is a name; a counter adds a lookup and no information `[O]` | a rename is a new revision; the key keeps the word chosen at birth and is documented as a key, not the term; a move to another context is a new item (`change: move`, added to the list of 2.7) |
| `bounded-context` | `CTX-[a-z][a-z0-9-]*\.[1-9][0-9]*` | `CTX-billing.1` → `contexts/CTX-billing.1.md` | modeller | no | as term |
| `decision`, `open-question`, requests, all landed notes | unchanged | `D-064` → lookup by handle in `decisions/<yyyy>/<mm>/` as today | unchanged | unchanged | untouched |

`note_id` stays the primary key in frontmatter (D-042, D-015's first clause). `aliases` holds the
identifier and the note's title, so that Obsidian's switcher finds a note by its title and inserts
a link with display text `[U — Obsidian's alias completion not tested here]`.

**Frontmatter and relations.** Relations are *derived*, not authored twice (T3): the writer writes
prose with links; the script fills each relation field from the body links by the kinds of the two
ends, and the hook (later Lynkeus) checks that field and body agree. This fits D-065's reason for
dropping relation words from links — the kinds of the two ends say the relation.

| From → to | Relation field | Authored |
|---|---|---|
| requirement → term / decision / goal / invariant | `uses` / `rests_on` / `serves` / `bound_by` | derived from body links |
| invariant → term / requirement | `uses` / `protects` | derived |
| any specification note → bounded-context | `bounded_context` | stated (one value) |
| open-question → requirement, invariant, term | `blocks` (exists today `[F K/open_questions/.vault-spec.txtpb]`) | by the question's author |
| term → term | `broader`, `part_of`, `same_as`, `overlaps`, `distinct_from` | stated, and each also linked in the body |
| successor → predecessor | `supersedes` / `superseded_by`, `change` | by the script |

The closed list for concepts is five relations: `broader` (generic; across contexts it is the
"narrower than" mapping), `part_of` (partitive), and three that exist only across contexts —
`same_as`, `overlaps`, `distinct_from` (the homonym guard). They are the relations ISO 1087, SKOS
and SBVR share plus the mapping predicates SSSOM requires `[R recall/read]`; "related" is left to
a plain prose link. Who asserted a mapping is the note's `run` and `authorship`.

Term notes carry `preferred`, `admitted`, `forbidden`, `former` (words dropped by a rename) and
`category` (`entity | value | event | command | actor | state | aggregate | role`). The preferred
term is a field, so it need not be Latin or English even though the identifier is (T13): bodies
stay English, `preferred: "лицевой счёт"` (Russian for "personal account") is possible, and that mismatch is where O10 hurts.

**Lifecycle.** D-064 as accepted: a change is a successor, the predecessor is buried in the same
change. `change` records the sort. Frontmatter fields that change after landing are lifecycle
state only (`status`, `retention`, `retained_from`, `superseded_by`) and link targets (2.7). The
derived relation fields change only as a consequence of a repointed body link.

**Decisions kept and revised (C6).**
- *Extended:* D-015's identifier clause — for the five kinds above the typed identifier may be
  composite (`PREFIX-n.r`, `context.key.r`), unpadded, and is the file basename; D-032's five-digit
  width is not applied to them. Landed `D-NNN`, `OQ-NNN`, `CAD-FR-NN` are untouched.
- *Extended by the owner ruling:* D-062 point 3 (a body link may be repointed to a successor).
- *Kept:* D-042 (no path is retaken: every revision has its own path), D-043/D-056 (one flat home
  per kind), D-054/D-064, D-065, D-020/D-022, D-061, D-006/D-013, D-046/D-057, D-003.
- *D-007:* `term`, `bounded-context` and `goal` go ahead of cases (2.2).
- The roadmap items that plan dated composite directories per requirement
  `[F K/roadmaps/note-kinds/requirement-and-adr-subtypes.md]` are answered differently (flat homes);
  the candidate says so rather than leaving both.
- U5/O1: closed by the ruling; nothing in D1 uses a mutation mode. D-003 is not touched.

**kadmos files that would change.** `.vault-spec.txtpb` (`admits`); new
`requirements/`, `invariants/`, `contexts/`, `goals/` each with a `.vault-spec.txtpb`;
`vocabulary/.vault-spec.txtpb`; five templates; `standards/landed-note-lifecycle.md`,
`note-mutation-and-retention.md`, `kadmos-links.md` (the sentence "A link in a landed body is not
edited to follow its target"), a new standard for links in prose and one for specification notes;
`distribution/`; three decisions (kinds and their boundary with `decision`; identifier clause;
link repointing and revalidation). CAD-FR-19, -21, -24 receive `resolved_by` in frontmatter; they
are answered by decisions, not worked as requests `[O]`.

### 4.3 Agent side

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

**Where the mechanics live and how they reach every writer.**
- *Procedure:* skill `kadmos-notes` (about 1.5k tokens `[I]`): read the kind's template in the
  vault; create through the script; the prose-link rule (2.4); supersede and revalidate through
  the script; how a holder without write tools returns a draft. Listed in `skills:` of every
  writer and of `architect`; not in the lean exclude list.
- *Form:* the vault's templates and directory specs (2.6).
- *Execution:* `kadmos_note.py` (`new`, `supersede`, `renumber`, `dependents`, `revalidate`,
  `show`, `vocab`, `check`) in `BIN/`; ids are produced by it, never typed.
- *Check at write time:* a `PostToolUse` hook on Write/Edit under `VAULT` runs `check` (frontmatter
  against the directory spec, id grammar, basename, links resolve, derived relations equal body
  links); a `PreToolUse` hook refuses an edit of a landed specification note that changes anything
  but link targets. Neither is a pipeline hook, so both stay on a lean machine.
- *The `Spec:` brief rule* is stated in `SK/config`, because `agent-communication` is not deployed
  on a lean machine `[F core.yml lean skills list]`.

**Curation under immutability.** The auditor reads and reports: contradictions between live notes,
two terms for one concept, a `forbidden` or `former` word used in a note of that context, a
requirement serving no goal, unconfirmed notes, questions long open. It may draft an open question
or name the note that needs a successor; the successor is written by the kind's author role.

**DE / DM duplication.** Removed by ownership per kind (P5): the expert no longer writes entities,
invariants, events, commands or constraints. A constraint that must hold is a `requirement` of
`kind: constraint` (product shaper) or an `invariant` (modeller); the expert's analysis record says
which assumption it rests on and whether evidence supports it.

**Hand-offs and what each carries.**

| From → to | Carrier | Question | Settled | Tentative | Locations | Returns |
|---|---|---|---|---|---|---|
| owner → main session | the conversation | — | — | — | — | — |
| main → modeller | brief | name and define the new words; bind the rules | owner statements, quoted; decisions landed in this branch | the draft requirement (not landed) | `Context:`, `Spec:`, `Domain:`, `New words:` | notes written; decisions made with reasons; stop-list items |
| main → expert | brief | which assumptions under these demands lack evidence | as above | the whole draft | `Spec:`, goal note | path of the analysis record; stop-list items with recommended answers |
| notes → planner, engineers, test writers, reviewer | `Spec:` line + `show` output | — | `status: accepted`, no banner | `UNCONFIRMED` / `blocked by OQ-…` banner | paths | — |
| auditor → main | audit record | — | — | findings | note ids | proposals per author role |

### 4.4 What is asked of Lynkeus (G8)

| Rule | Mark |
|---|---|
| required fields, closed field sets, memberships (`status`, `kind`, `change`, `category`) | declared today (same clauses as `K/decisions/.vault-spec.txtpb`) |
| `supersedes` / `superseded_by` as inverse, resolving edges; `status: superseded` ⇒ buried and names its successor | declared today |
| typed targets: `uses` → `term`, `serves` → `goal`, `bounded_context` → `bounded-context`, `blocks` → specification kinds | in the language, unused: every `target_kinds {}` read in kadmos is empty |
| closed, ordered sections `Demand`, `Acceptance`, `Boundary` | in the language, used once (katoptron) |
| identifier grammar with a revision suffix and unpadded numbers; basename equals identifier | new (the descriptor declares prefix and decimal width only) |
| at most one active note per item; revision *n*+1 supersedes revision *n* of the same item | new |
| minting item numbers at landing (provisional on the branch, final on landing, mentions in unlanded notes and code rewritten in a new commit) | new; the owner has assigned minting to Lynkeus `[O]` |
| relation fields equal the body links of the matching kinds | new |
| the four S9 checks of 2.7(8) | new, except that D-062 already asks for a body diff limited to link targets |
| `Acceptance` is not empty | new |

*Left to a named role, never to prose alone:* one demand per note and honesty of the declared
`change` (the author role; audited by `spec_auditor`); a `forbidden` word in code (reviewer C-10
from the vocabulary view); definition quality (modeller).
*Without Lynkeus:* the script and the two hooks cover grammar, basename, link resolution, derived
relations, the landed-body guard and the dependents report on any machine where the hooks are
deployed. Uniqueness across branches is then caught by Git itself: two branches that mint
`REQ-43.1` produce the same path and an add/add conflict at merge — loud, unlike the silent
`TASK-00080` double mint, which passed because slugs made the file names differ `[R read]`.

### 4.5 Files in devbox-setup and their order (G9)

| Step | Change | Files | After the step every consumer still has |
|---|---|---|---|
| M0 | corrections of 2.8 | `SK/config/SKILL.md`, `SK/tla-plus/SKILL.md`, `SK/shared-utils/SKILL.md` | everything as before |
| M1 | kadmos lands its decisions, kinds, templates, standards | (kadmos only) | as before |
| M2 | add the skill, script and hooks; commands pass `VAULT` and `Spec:` to agents (K13) | new `SK/kadmos-notes/`, `BIN/kadmos_note.py` + tests, two hook scripts, `settings.json.j2` + `settings.ai-config.json`, `CMD/techne-domain-analysis.md`, `techne-plan.md`, `techne-design.md`, `techne-api-design.md`, `techne-schema.md`, `SK/config` (Delivery Units table rewritten to point at the vault's templates; `Spec:` line) | legacy files; nothing reads the vault yet |
| M3 | consumers read the vault first and fall back to the legacy file — the shape `code_reviewer` already has, inverted `[F AG/code_reviewer.md:252]` | `AG/code_reviewer.md` (Step 2, C-10 source), `software_engineer_{go,python,frontend}.md`, `unit_tests_writer.md`, `integration_tests_writer_{go,python}.md`, `formal_model_writer.md`, `api_designer.md`, `database_designer.md`, `designer.md`, `observability_engineer.md`, `implementation_planner.md` (stops restating FR and AC), `SK/tla-plus`, `SK/go-observability`, `se_output.schema.json` (optional `concept`, vault ids) | either source |
| M4 | the modeller writes notes; `vocab --legacy` gives unswitched readers the old tables | `AG/domain_modeller.md` (modes, kinds, no `domain_model.md`), its Codex twin `dot_codex/agents/domain-modeller.toml` | notes, or the derived legacy view |
| M5 | the product side: skill, command, expert narrowed, TPM retired, auditor added | new `SK/product-shaping/`, `CMD/techne-spec.md`, `AG/spec_auditor.md`; `AG/domain_expert.md`; delete `AG/technical_product_manager.md`; `CMD/techne-think.md` (route), `techne-guide.md`, `techne-audit.md`, `techne-options.md`; `SK/agent-communication` (pipelines, registry), `SK/workflow` (roster, configuration), `SK/commit-and-pr-text` (`step` values); `CLAUDE_DELEGATION.md`, `CLAUDE_DELEGATION_LEAN.md` (one line each); `roles/devbox/defaults/main/core.yml` (drop the TPM entry; nothing added, the new parts deploy everywhere); `tests/deploy/test_lean_ai_mode.py`; `related:` lists in `designer`, `architect`, `adr_explorer`, `agent_builder` | notes |
| M6 | carry over existing artefacts (S8), one file at a time, by the modeller in an import run | none | notes with their old ids as aliases |
| M7 | remove fallbacks and make the schema fields required; forbid the old names | consumers of M3; `BIN/validate_config.py` `_STALE_PATTERNS` (`PLANS_DIR`, `PROJECT_DIR`, `domain_model.md`) `[F BIN/validate_config.py:632]` | notes only |
| M8 | followers (O12) | `dot_codex/agents/technical-product-manager.toml` removed with its name in `roles/devbox/defaults/main/codex.yml` and `tests/deploy/test_codex_assets.py`; `dot_codex/agents/spec-auditor.toml`; `dot_codex/AGENTS.md:54`; `dot_agy/bin/resolve_context.py` (still emits `PROJECT_DIR` `[R read]`); `dot_claude/README.md:14` | Codex and Antigravity keep working on the legacy view until here |

The steps can stop after any row. M3 before M4 is what keeps every reader of `domain_model.md`
fed; B3's derived legacy view is what lets M4 precede the followers.

### 4.6 Worked example — the full profile (S1), with complete notes

**Owner's words.** "I want a client with an overdue invoice to get a reminder, but without
flooding them with emails."

1. `/techne-spec` in the main session. Context resolves (`VAULT=<repo>/docs`). The session loads
   `product-shaping` and prints `vocab --context billing` (no "account" there; `identity` has one).
   It asks the owner three things in one message: who receives the reminder, how often, by which
   channel. Answers: the billing contact; once, then not again for a week; e-mail only. Asked about
   disputed invoices: "don't know yet".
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
   identity's (basis: owner said *client*, an organisation; identity's is one login)". Commit 2,
   `"agent":"domain-modeller","step":"model"`.
4. **Run `/3`, step `challenge`, `domain_expert`** (started because the demand rests on an
   unstated assumption). Returns an analysis record: *every account has a reachable billing
   contact* — unvalidated, evidence: 7% of rows in the sample export have none. The main session
   asks the owner; the answer becomes acceptance example `^a4`. Commit 3.
5. The owner reads `REQ-42.1` in Obsidian, says yes; `status: accepted`. PR; the merge is the
   landing.

Sessions: the main one and two subagents. Notes: 1 goal, 1 requirement, 2 terms, 1 invariant,
1 decision, 1 open question, 1 record. Relays for product questions: none.

```markdown
---
note_id: "20261206101512"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
aliases: ["REQ-42.1", "Overdue invoice reminder"]
kind: functional
status: accepted
bounded_context: "[[CTX-billing.1]]"
serves: ["[[GOAL-3.1]]"]
rests_on: ["[[D-012-reminders-go-by-email-only]]"]
uses: ["[[billing.account.1]]", "[[billing.overdue.1]]"]
bound_by: ["[[INV-9.1]]"]
supersedes: []
superseded_by: []
authorship: agent
run: "billing_reminders/1"
---
# Overdue invoice reminder

## Demand

When an invoice has been [[billing.overdue.1|overdue]] for three days, the system shall send one
reminder to the billing contact of the [[billing.account.1|account]] that owes it.

The reminder exists so that [[GOAL-3.1|invoices get paid without a person chasing them]]. It goes
by e-mail alone, because [[D-012-reminders-go-by-email-only|the owner ruled out SMS and in-app
notices]] for this piece of work. A customer must not be flooded:
[[INV-9.1|no invoice draws a second reminder within seven days]]. Whether a disputed invoice
counts as overdue is [[OQ-007-does-a-disputed-invoice-count-as-overdue|not yet settled]]; until it
is, a disputed invoice draws no reminder.

## Acceptance

- Given an invoice due on 1 March and unpaid, when 4 March begins, then one reminder e-mail has
  gone to the account's billing contact. ^a1
- Given a reminder sent on 4 March, when the invoice is still unpaid on 8 March, then no second
  reminder has been sent. ^a2
- Given an invoice paid on 3 March, when 4 March begins, then no reminder is sent. ^a3
- Given an account with no billing contact, when a reminder falls due, then none is sent and the
  account appears in the list of accounts that cannot be reached. ^a4

## Boundary

Late fees and suspension of service are not part of this demand.
```

```markdown
---
note_id: "20261206103007"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
aliases: ["billing.account.1", "Account (billing)"]
bounded_context: "[[CTX-billing.1]]"
preferred: "account"
admitted: ["billing account"]
forbidden: ["customer", "wallet"]
former: []
category: entity
distinct_from: ["[[identity.account.1]]"]
status: active
supersedes: []
superseded_by: []
authorship: agent
run: "billing_reminders/2"
---
# Account (billing)

An account is the running record of what one customer organisation owes and has paid. Every
invoice belongs to exactly one account, and the account names the billing contact who receives
notices about it. An account is opened by its first invoice and is closed, never deleted.

It is not what [[identity.account.1|the identity context calls an account]], which is one
person's sign-in: many sign-ins may act for one account here, and neither can stand in for the
other. In this context the words "customer" and "wallet" are not used for it.

Acme Ltd, with three unpaid invoices and one billing contact, is one account. Dana's login at
Acme is not.
```

Checks of G1 on these two notes: (a) with the brackets removed every sentence still reads; (b)
no link is in parentheses; (c) no section is only links; (d) one hop from `REQ-42.1` answers what
the system must do, what "account" means here, why, and what is open; (e) both fit one screen —
bound proposed: a body of at most about 250 words.

### 4.7 The same trace on a lean machine (S6)

What is deployed: `product-shaping`, `kadmos-notes`, `config`, the script and hooks,
`/techne-spec`, `domain_modeller`, `domain_expert`, `spec_auditor`; not the planner, the engineers
or `agent-communication` `[F core.yml:153-205]`. The kind × author table is the same as in the
full profile, so step 1–5 run unchanged. What differs:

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

### 4.8 Scenarios S2–S5, S7–S9

- **S2 — reworded, then changed in meaning.** `supersede REQ-42.1 --change reword` creates
  `REQ-42.2.md` with `supersedes`, copies the block ids, moves `REQ-42.1.md` to the graveyard and
  sets its `status` and `superseded_by`. Dependents: `INV-9.1` (body link and `protects`),
  `OQ-007` (`blocks`), the test anchored on `…/REQ-42.1.md#^a2`. Sort `reword` → one batch
  confirmation by the main session, each listed in the revalidation record. *Counts:* 2 files
  created (successor, record), 1 moved, 2 notes and 1 code file get a changed link target, 0
  counters minted. Later `REQ-42.3`, `change: meaning` ("three days" becomes "the day after the
  due date"): `INV-9.1` is judged by the modeller (still valid — the seven-day rule does not
  depend on the trigger), the test is judged by the test writer (not valid — `^a1` changed; the
  test is rewritten), `OQ-007` by the main session. Each reference type after each step: prose
  link and relation — *current* once repointed, *unconfirmed* while they still say `.2`,
  *deliberately pinned* only under an open question; code anchor — current once repointed,
  otherwise reported stale, with "on purpose" undecidable until CAD-FR-32 is answered.
- **S3 — homonym, rename, redefinition.** `identity.account.1` and `billing.account.1` cannot be
  taken for one note: different identifiers, different files, and `distinct_from` with the reason
  in the body (above). *Rename:* `billing.account.2` with `preferred: "ledger account"`,
  `former: ["account"]`, `change: rename`; the body is restated with the new word (allowed: the
  predecessor is buried). Dependents confirmed in one pass; their display text still says
  "account" — recorded as valid, dated wording. From then on the reviewer's C-10, reading the
  vocabulary view, flags a new `Account` type in billing code as a former term. *Redefinition:*
  `billing.account.3`, `change: meaning` (an account may now hold invoices of several
  organisations): every requirement using it is judged by the main session, every invariant and
  term by the modeller. The two events differ in `change`, in whether `preferred` moved, and in
  the weight of the judgement they trigger. *Counts per event:* 2 files created, 1 moved, *k*
  link targets changed (*k* = live notes that use the term), 0 counters.
- **S4 — split with a test still pointing at the original.** `REQ-57.1` and `REQ-58.1` both
  `supersedes: REQ-42.3`, `change: split`; item `REQ-42` now has no live revision, and
  `REQ-42.3` in the graveyard names both successors. The test's anchor cannot be repointed
  mechanically: the test writer decides which successor's block it exercises. Until then Lynkeus
  reports the anchor as stale; it does not fail (kadmos's rule for `stale`). *Counts:* 3 files
  created, 1 moved, 2 counters minted.
- **S5 — two branches, same day.** Interim: both scripts mint `REQ-43.1`; the second merge hits
  an add/add conflict on `requirements/REQ-43.1.md`; `renumber REQ-43 REQ-44` rewrites the second
  branch's unlanded notes and anchors in a new commit (no pushed history is rewritten). Target:
  Lynkeus assigns the number at landing. Two different new terms never collide; the same key
  written twice collides on the path, which is right — two definitions of one concept must be
  reconciled by the modeller. No landed text is rewritten in either case.
- **S7 — only an identifier.** `REQ-42.1` → open `requirements/REQ-42.1.md`; if absent, the live
  revision is the file matching `requirements/REQ-42.*.md` and the cited one is
  `graveyard/*/*/REQ-42.1.md`. No index, no chain to walk. `D-012` → today's lookup by handle.
- **S8 — one `domain_model.md` carried over.** Import run by the modeller: each glossary row → a
  term note; each `INV-n` → an invariant note whose `aliases` include the old `INV-1`; the state
  machine → the body of the aggregate's term note (a Mermaid block); "Decisions Made" rows →
  decision notes; "Blockers for the user" → open questions. Until M7 `tla-plus`, C-10 and
  `se_output` read either the notes or `vocab --legacy`; the old file is left where it is.
- **S9 — two of three linked notes revised.** `billing.account.1 → .2` (`meaning`) and
  `D-012 → D-019` (SMS is now allowed) in one branch; `REQ-42.1` links both.
  *Found by* `dependents` run by the session that supersedes, and again by the auditor before the
  PR. *Who judges:*

  | Dependent's kind | Judge (full and lean) | When the judgement is a product one |
  |---|---|---|
  | `requirement`, `goal` | main session under `product-shaping` | it asks the owner in the same conversation; if he cannot answer now, an open question |
  | `term`, `bounded-context` | `domain_modeller` | — |
  | `invariant` | `domain_modeller`; a verdict "the rule is no longer wanted" needs the main session's confirmation | through the main session |
  | `open-question` (`blocks`) | main session | directly |
  | code anchor | owner of the file (test writer or engineer; main session when lean); reviewer checks | — |

  `REQ-42.1` is judged once against both successors. *Still valid* → both link targets and the
  derived `uses` / `rests_on` are repointed in one commit, `step: revalidate`, with a record note.
  *Not valid* (the demand should now also send SMS) → `REQ-42.2`, `change: meaning`, and its own
  dependents follow. *Undecided* → `OQ-008` with `blocks: ["[[REQ-42.1]]"]`; the engineer's brief
  shows the banner.

### 4.9 Strengths, costs, failure conditions

**Strongest advantages.** No relay between the owner and the note. One arrangement for both
profiles, so S6 is S1. Identifiers a session can turn into a path and a link without a lookup, and
that Git itself keeps unique. The glossary has an owner that is never skipped.
**Real drawbacks.** The main session judges its own framing: independence now rests on the expert
and the auditor being started (T11 resolved toward directness). Product judgement loads into the
main context (skill plus interview) instead of an isolated one. Bare-identifier file names are
mute in Obsidian's file explorer. Every supersession obliges a repoint of every dependent — for a
term used by forty notes, forty link targets in one commit. Three kinds ahead of cases.
**It fails if** a skill held by the main session yields weaker requirements than the 630-line
agent did `[U — no measurement either way]`; if hooks cannot guard a vault outside the repository
`[U]`; if Obsidian mishandles a dot inside a basename (`REQ-42.2`) — then the separator changes to
`~` or `r`, the design does not `[U, same class as U6]`.
**Cost, roughly `[I]`.** S1: one main session plus one to three subagent runs; about 3k tokens of
skills in the main session; an engineer reads about 350 + 30·*n* tokens for a requirement and a
vocabulary of *n* concepts, against several thousand for three monolith files today.
**Tentative.** Derived relations as a rule Lynkeus can check; the 250-word bound; `goal` as a
kind; the change-class shortcut for `reword` and `rename`.

### 4.10 Against the characteristics and the goals

| C | Observation |
|---|---|
| C1 | example notes pass (a)–(e); 0 parenthesised and 0 list-only links |
| C2 | prose link, relation, anchor: revision named in the reference; current / unconfirmed / blocked distinguishable for notes; for code anchors "on purpose" stays open (CAD-FR-32) |
| C3 | grammar regular per kind; minted by script or Lynkeus; counters on three kinds, names on two; id = path = link target; landed ids untouched |
| C4 | S2 reword: 2 created, 1 moved, 3 link targets, 0 counters; the sort of change recorded; current state = live files |
| C5 | S3 worked; forbidden and former words reach the reviewer through the vocabulary view |
| C6 | extends D-015 (identifier clause) and D-062 point 3; nothing else |
| C7 | 6 new capabilities, 2 barely-used ones; all have a script or hook stand-in |
| C8 | 4 new kinds + 1 extended; 2 skills, 1 agent, 1 command, 1 script, 2 hooks; 1 agent retired |
| C9 | table without empty or doubled cells; holder of judgement = main session; 0 relays; auditor owns consistency |
| C10 | 9 steps, each stoppable; about 45 files |
| C11 | four `[U]`: skill-held judgement quality, hooks on an external vault, dotted basenames, Obsidian alias completion |
| C12 | parallel writers need lookup-free ids → flat homes and id basenames; derived relations need the script every writer already runs; direct interview needs the form outside the agent file → skill |
| C13 | S1: 1 main + 1–3 subagents; G1(d): 1 note + 1 hop |

G1 reached · G2 reached for notes, partly for code anchors · G3 reached (path derivation
included) · G4 reached · G5 reached; T13 flagged · G6 reached; small change costs one command
plus a repoint per dependent · G7 reached, T11 traded toward directness · G8 reached with
stand-ins · G9 reached · G10 reached minimally (one kind).

---
## 5. Candidate D2 — Product manager and desk

**In one paragraph.** The product-manager capability stays an *agent*, renamed and broadened
(`product_manager`: goals, measures, priority, requirements), in its own context, accountable for
content. No author puts a specification note on disk: authors return *drafts*, and one new agent,
the `spec_steward` ("the desk"), lands every note — it mints the handle, resolves the words an
author marked into links, refuses a duplicate concept or a note with two demands, does the burial
bookkeeping, runs revalidation and audits. Because one hand handles identifiers, kadmos's
identifier scheme is left exactly as it is: mute counters in dated homes, hidden from authors.

### 5.1 First answers

- **What a reference refers to.** One landed note, by today's handle and path
  (`requirements/2026/12/REQ-00042-overdue-invoice-reminder.md`). The item is the chain of
  successors, made findable by one new field, `origin` — the `note_id` of the first statement,
  copied to every successor by the steward. The current statement of an item is the one live note
  with that `origin` (a search of frontmatter, done by the script). The handle changes with every
  successor; the origin does not.
- **O2.** Anchors and relations stay on the note they were written against; the steward lists
  them at each supersession and they are repointed by judgement (2.7).
- **U4.** A domain is a `bounded-context` note; `bounded_context` is a typed relation to it.
  Nothing about the domain enters a handle or a path, as OBO, SNOMED and SysML v2 keep it out
  `[R read/search]`.
- **U8.** As 2.2.

### 5.2 Vault-form side

**Identifiers and paths.**

| Kind | Grammar (today's descriptor: prefix + fixed width) | Example → path | Who mints | Counter | On rename / re-domain / burial |
|---|---|---|---|---|---|
| `requirement` | `REQ-[0-9]{5}` | `REQ-00042` → lookup `requirements/*/*/REQ-00042-*.md` (year, month and slug are not in the handle) | the steward on the branch; Lynkeus at landing | yes | title is frozen in the slug: a rename is a successor with a new handle; context is a field (a change of context is a successor too, since only links may change after landing); burial as today |
| `invariant` | `INV-[0-9]{5}` | `INV-00009` | same | yes | same |
| `goal` | `GOAL-[0-9]{3}` | `GOAL-003` | same | yes | same |
| `term` | `TERM-[0-9]{3}` (declared today `[F K/vocabulary/.vault-spec.txtpb]`) | `TERM-014` → `vocabulary/TERM-014-account-billing.md` | same | **yes — against the owner's stated discomfort.** Argued: a mute key never lies after a rename or a re-cut of contexts; the cost of muteness is paid by the steward alone, because authors write the *word* and never the number | a rename is a successor (`TERM-022-ledger-account-billing`) |
| `bounded-context` | `CTX-[0-9]{3}` | `CTX-001` → `contexts/CTX-001-billing.md` | same | yes | same |
| landed kinds | unchanged | | | | |

**Frontmatter and relations.** The same relation names as D1's table, but *stated* by the
steward from the draft's header, and each must also appear as a woven body link (checked by the
steward, later by Lynkeus as presence, not equality). Term notes carry `preferred`, `admitted`,
`forbidden`, `former`, `category` and the five concept relations of D1. Every specification note
carries `origin` and `author_role` (which role is accountable for the statement).

**Lifecycle.** D-064 as accepted; `change` on every successor; S9 as 2.7.

**Decisions kept and revised (C6).** D-015 is kept whole — new prefixes are an addition, not a
revision; this candidate does **not** use the opening the owner gave on identifiers, and says so.
D-062 point 3 is extended by the owner ruling. Everything else is kept. D-007 as in 2.2. U5/O1
closed; no mutation mode.

**kadmos files that would change.** `.vault-spec.txtpb` (`admits`); four new homes with dated
layout and descriptors; `vocabulary/.vault-spec.txtpb` (fields added, descriptor unchanged); five
templates; the same standards as D1 minus the identifier text; `distribution/`; two decisions
(kinds and boundary — CAD-FR-19 without scenario and work stream; link repointing).

### 5.3 Agent side

| Role | Holder | Decides | Writes | Reads | Reaches the owner | Tools | Lean |
|---|---|---|---|---|---|---|---|
| `product_manager` (the TPM renamed and broadened) | subagent — or, optionally, the main thread started as this agent, which would remove the relay `[U: that Claude Code can run the main thread under an agent definition was not checked here]` | problem, goals and their measures, priority, scope, the wording of each demand and its acceptance | drafts of `goal`, `requirement`, product `decision`; a research record | owner's words quoted in the brief; vocabulary view | as a subagent: one question report, relayed by the main session — **1 relay each way per round**, two rounds by rule (problem space; review of the drafts) instead of today's three pauses `[F AG/technical_product_manager.md:176-178]` | as today | **deployed** (removed from the exclude list) |
| `domain_expert` | subagent | verdict per assumption | an analysis record | drafts and landed notes named in the brief | stop-list items through the main session | as today | deployed |
| `domain_modeller` | subagent | words, definitions, boundaries, invariants | drafts of `term`, `invariant`, `bounded-context` | as D1 | as D1 | as today | deployed |
| **`spec_steward`** (new) | subagent | form and admission: handle, placement, link resolution, duplicate or two-in-one refusal, burial, which dependents are affected. **Never the statement**: a draft it will not land goes back to its author with the reason | every note in the specification homes, and the `decision` and `open-question` notes a specification run produces; revalidation and audit records | drafts; the whole of a context when auditing | through the main session | Read, Write, Edit, Grep, Glob, Bash; `globs:` over the vault's specification homes, so the ownership hook denies any other writer `[F CLAUDE_DELEGATION.md:3-11]` `[U for a vault outside the repository]` | **deployed** |
| `architect`, planner, designers | subagents | their choices | decision drafts — the no-write-tool case is the normal case here | `Spec:` | — | as today | not deployed |

**Kind × author × profile** (author of the statement / hand that lands it; identical in both
profiles because all four agents are deployed in both):

| Kind | Author | Lands |
|---|---|---|
| `goal`, `requirement` | `product_manager` | `spec_steward` |
| `term`, `invariant`, `bounded-context` | `domain_modeller` | `spec_steward` |
| `open-question` | main session | `spec_steward` |
| `decision` | by subject, as D1 (product: `product_manager`) | `spec_steward` |
| working records | the run's holder | main session, as today |

**Where the mechanics live.** Described once, in two places with different readers: the *draft
format* (about 600 tokens `[I]`) in skill `kadmos-notes`, loaded by every author — one fenced
block per note with `kind`, `title`, `context`, relations by plain name, and a body in which a word
to be linked is written `[[?account|account]]`; and *everything else* (templates, handles, burial,
repointing, checks) in the steward's own agent file, its only reader. The steward uses the same
script as D1 (`kadmos_note.py`), so identifiers are still produced, not typed.

**Curation.** The steward in audit mode: the same findings as D1's auditor, but it can also carry
out what an author decides (create the successor skeleton, repoint, bury).

**DE / DM duplication.** Removed as in D1 (ownership per kind).

**Hand-offs.** One more than D1 on every path: author → steward. It carries the draft blocks, the
owner statements they rest on (quoted), what is settled against tentative (`status` per draft),
the question ("land these; refuse what breaks the form") and returns the landed paths and any
refusals. This is the hand-off the research prices highest `[R the note on roles, option c1]`.

### 5.4 What is asked of Lynkeus

| Rule | Mark |
|---|---|
| fields, memberships, closed sets, inverse `supersedes` edges, burial implication, **descriptors (prefix + width)**, dated layout | declared today |
| typed targets; closed ordered sections | in the language, barely used |
| duplicate-handle check and minting at landing | new; the owner assigned it `[O]` — and here it is **load-bearing**: two branches minting `REQ-00043` with different slugs merge silently, exactly the recorded `TASK-00080` case `[R read]` |
| `origin` copied unchanged along `supersedes`; at most one live note per `origin` unless `change` is `split` | new |
| every stated relation has a body link to the same note | new |
| the S9 checks of 2.7(8) | new |

*Left to a named role:* everything about content (authors); link placement and one demand per
note (the steward — a session's judgement, not a deterministic check).
*Without Lynkeus:* form holds as far as the steward follows its file and the script's `check`;
uniqueness across branches does not hold.

### 5.5 Files and order

M0–M4 and M6–M8 as D1 (the hooks of M2 reduce to the ownership guard plus `check`). M5 differs:
rename `AG/technical_product_manager.md` → `product_manager.md` (broadened, draft output, two
rounds); new `AG/spec_steward.md`; `SK/kadmos-notes` (draft format only); `CMD/techne-spec.md`
(start the manager, relay, start the modeller, start the steward); `AG/domain_expert.md`,
`domain_modeller.md` (drafts); `step` gains `land` besides those of 2.5;
`roles/devbox/defaults/main/core.yml` (the manager and the steward must not be in the exclude
list); `tests/deploy/test_lean_ai_mode.py`; `CLAUDE_DELEGATION_LEAN.md`; Codex:
`dot_codex/agents/technical-product-manager.toml` → `product-manager.toml`, new
`spec-steward.toml`, `codex.yml`, `tests/deploy/test_codex_assets.py`; `related:` lists that name
`technical_product_manager` (`designer`, `architect`, `domain_expert`); `CMD/techne-think.md`.
Roughly 50 files.

### 5.6 Worked example — the full profile (S1)

1. `/techne-spec`: the main session resolves the context and starts `product-manager` with the
   owner's sentence quoted and the billing vocabulary view.
2. The manager researches, then returns one report with three questions (recipient, cadence,
   channel), each with a recommended answer. The main session relays them; the owner answers and
   adds that he does not know about disputed invoices. The manager is resumed. *(Round 1.)*
3. The manager returns drafts: a goal, a requirement, a decision, an open question;
   `New words: account, overdue`.
4. `domain-modeller` returns drafts for the two terms and one invariant, with "billing's account
   is distinct from identity's `TERM-006`".
5. **Run `billing_reminders/3`, step `land`, `spec_steward`.** Mints `GOAL-003`, `REQ-00042`,
   `TERM-014`, `TERM-015`, `INV-00009`, `D-012`, `OQ-007`; resolves each `[[?word|…]]`; checks;
   writes seven files. Returns the paths; no refusals. The main session commits that run:
   `Agent-Run: {"run":"billing_reminders/3","agent":"spec-steward","step":"land"}`. The author
   runs changed no file and therefore have no commit of their own; the notes name them in
   `author_role`.
6. The main session shows the owner the landed requirement; he approves *(round 2)*; the steward
   sets `status: accepted`.

Sessions: the main one and three subagents (four with the expert). Relays: two rounds.

```markdown
---
note_id: "20261206101512"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
aliases: ["REQ-00042"]
origin: "20261206101512"
kind: functional
status: accepted
bounded_context: "[[CTX-001-billing]]"
serves: ["[[GOAL-003-invoices-paid-without-chasing]]"]
rests_on: ["[[D-012-reminders-go-by-email-only]]"]
uses: ["[[TERM-014-account-billing]]", "[[TERM-015-overdue-billing]]"]
bound_by: ["[[INV-00009-one-reminder-per-invoice-per-week]]"]
supersedes: []
superseded_by: []
author_role: product-manager
authorship: agent
run: "billing_reminders/3"
---
# REQ-00042: Overdue invoice reminder

## Demand

When an invoice has been [[TERM-015-overdue-billing|overdue]] for three days, the system shall
send one reminder to the billing contact of the [[TERM-014-account-billing|account]] that owes it.

The reminder exists so that
[[GOAL-003-invoices-paid-without-chasing|invoices get paid without a person chasing them]]. It
goes by e-mail alone, because
[[D-012-reminders-go-by-email-only|the owner ruled out SMS and in-app notices]] for this piece of
work. A customer must not be flooded:
[[INV-00009-one-reminder-per-invoice-per-week|no invoice draws a second reminder within seven days]].
Whether a disputed invoice counts as overdue is
[[OQ-007-does-a-disputed-invoice-count-as-overdue|not yet settled]]; until it is, a disputed
invoice draws no reminder.

## Acceptance

- Given an invoice due on 1 March and unpaid, when 4 March begins, then one reminder e-mail has
  gone to the account's billing contact. ^a1
- Given a reminder sent on 4 March, when the invoice is still unpaid on 8 March, then no second
  reminder has been sent. ^a2
- Given an invoice paid on 3 March, when 4 March begins, then no reminder is sent. ^a3

## Boundary

Late fees and suspension of service are not part of this demand.
```

```markdown
---
note_id: "20261206103007"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
aliases: ["TERM-014"]
origin: "20261206103007"
bounded_context: "[[CTX-001-billing]]"
preferred: "account"
admitted: ["billing account"]
forbidden: ["customer", "wallet"]
former: []
category: entity
distinct_from: ["[[TERM-006-account-identity]]"]
status: active
supersedes: []
superseded_by: []
author_role: domain-modeller
authorship: agent
run: "billing_reminders/3"
---
# TERM-014: Account (billing)

An account is the running record of what one customer organisation owes and has paid. Every
invoice belongs to exactly one account, and the account names the billing contact who receives
notices about it. An account is opened by its first invoice and is closed, never deleted.

It is not what [[TERM-006-account-identity|the identity context calls an account]], which is one
person's sign-in: many sign-ins may act for one account here, and neither can stand in for the
other. In this context the words "customer" and "wallet" are not used for it.

Acme Ltd, with three unpaid invoices and one billing contact, is one account. Dana's login at
Acme is not.
```

The prose is the same as D1's on purpose; what differs is visible in the raw text a session reads:
link targets three to four times longer, and a slug in each that freezes the title.

### 5.7 The same trace on a lean machine (S6)

All four agents are deployed, so the trace is the one above, with three differences. The vault is
outside the repository, so the steward writes there and the main session reports the paths; no
branch commit carries the notes (2.5), and whether the ownership hook can guard that directory is
unverified `[U]`. The planner and engineers are absent: the main session builds from
`show REQ-00042` and the vocabulary view, under Superpowers' `writing-plans` and
`test-driven-development`. And the lean set grows by two agents and keeps the relay — on the
profile that exists because "the agent pipeline is too slow or too costly"
`[F devbox-setup CLAUDE.md, "Lean AI mode"]`. D2 offers no lighter lean path without giving up its
one rule (one author per kind, one landing hand); that is its cost on C9 and C13.

### 5.8 Scenarios S2–S5, S7–S9

- **S2.** Reword: the manager returns a draft marked `supersedes REQ-00042, change: reword`; the
  steward lands `REQ-00051` (same `origin`), buries `REQ-00042`, lists dependents, confirms them
  in one pass and repoints. *Counts:* 2 created, 1 moved, 3 link targets, **1 counter**. The
  number people cite has changed for a rewording. Meaning change: `REQ-00060`, per-dependent
  judgement routed by the steward. Reference states as D1, except that "changed since referenced"
  is not readable from the reference: `REQ-00042` and `REQ-00060` look unrelated until a tool
  compares `origin`.
- **S3.** `TERM-006-account-identity` and `TERM-014-account-billing`: two notes, told apart by
  slug and `bounded_context`; `distinct_from` and the sentence in the body carry the mapping.
  Rename: `TERM-022-ledger-account-billing`, `change: rename`, `former: ["account"]`. Redefinition:
  `TERM-029-…`, `change: meaning`. Both cost a counter; the handle people learned for "account"
  is gone after the rename.
- **S4.** `REQ-00070` and `REQ-00071` supersede `REQ-00060`, each with its own new `origin`
  (a split starts two items). The test's anchor waits for the test writer; reported stale.
- **S5.** Each branch's steward mints `REQ-00043`; slugs differ, the merge is silent. Until
  Lynkeus (or a CI check on handles) runs, the duplicate is found only at the next audit. With it:
  the later branch is renumbered before landing and its unlanded notes rewritten.
- **S7.** `REQ-00042` → `requirements/*/*/REQ-00042-*.md`; if absent,
  `graveyard/*/*/REQ-00042-*.md`, whose frontmatter names the successor; one or two lookups, as
  for every kadmos handle today.
- **S8.** The modeller reads the old file and returns drafts; the steward lands them with the old
  `INV-1` in `aliases`. Otherwise as D1.
- **S9.** The steward finds the dependents and routes them:

  | Dependent's kind | Judge (both profiles) | Executes the outcome | Product judgement reaches the owner by |
  |---|---|---|---|
  | `requirement`, `goal` | `product_manager` | `spec_steward` | the manager's stop-list item → main session → owner (one relay), or an open question |
  | `term`, `invariant`, `bounded-context` | `domain_modeller` | `spec_steward` | — (a "rule no longer wanted" verdict goes to the manager) |
  | `open-question` | main session | `spec_steward` | directly |
  | code anchor | owner of the file | that owner | — |

  Outcomes and trace as 2.7; the revalidation record is the steward's, and one commit
  (`step: revalidate`, `agent: spec-steward`) carries the repoints. The judge and the hand are
  different sessions, so each verdict crosses one hand-off.

### 5.9 Strengths, costs, failure conditions

**Strongest advantages.** Form is uniform because one hand produces it, with no reliance on six
writers each following a skill. The smallest change to kadmos (no identifier decision revised, no
assumption about Obsidian beyond today's basenames). The product role keeps an isolated context
and an accountable name; the challenger stays independent. Ownership of the specification homes
can be enforced by the existing `globs` mechanism.
**Real drawbacks.** A run and a hand-off added to every batch; the relay to the owner stays; the
handle of a requirement or term changes at every successor; mute term handles, which the owner
called inconvenient; a silent double mint until Lynkeus checks handles; author runs leave no
commit, so `Agent-Run` mining sees the steward, not the author; the lean set grows.
**It fails if** the steward starts repairing statements instead of refusing drafts (the proxy
pattern the product literature warns of `[R recall]`); if it becomes the queue everything waits
in; if a session cannot be trusted to apply form as reliably as a script — then D2 needs D1's
hooks anyway and the steward's advantage shrinks to bookkeeping.
**Cost `[I]`.** S1: main + 3–4 subagent runs, two owner rounds; each subagent run carries its
agent file (the TPM's is about 5.5k tokens today) plus skills.
**Tentative.** `origin` as the item carrier; `author_role`; the two-round rule; the main-thread
agent mode.

### 5.10 Against the characteristics and the goals

| C | Observation |
|---|---|
| C1 | example notes pass (a)–(e); 0 parenthesised links; raw link targets are long |
| C2 | item recoverable through `origin` by tool only; the reference does not show that it is old |
| C3 | grammar is today's; minted by one hand; counters on every kind, argued for terms against the owner's remark; path needs a lookup; landed ids untouched |
| C4 | S2 reword: 2 created, 1 moved, 3 link targets, 1 counter |
| C5 | S3 worked; rename and redefinition differ in `change`; both lose the handle |
| C6 | extends D-062 point 3 only |
| C7 | 4 new capabilities; one (duplicate handles) is load-bearing and has no stand-in |
| C8 | 4 new kinds + 1 extended; 1 skill, 1 agent added, 1 renamed, 1 command, 1 script |
| C9 | no empty or doubled cell (author and lander are distinct columns); 1 relay per round; steward owns consistency; lean heavier |
| C10 | as D1 in order; about 50 files |
| C11 | `[U]`: main-thread agent mode, globs over an external vault, a session's reliability as checker |
| C12 | mute handles are tolerable only because authors never type them; that needs the draft placeholder, which needs the single lander |
| C13 | S1: 1 main + 3–4 subagents; G1(d): 1 note + 1 hop |

G1 reached · G2 partly (by tool, not by reading) · G3 partly (no path derivation; counter kept
where the owner doubts it) · G4 reached · G5 reached · G6 reached at a higher cost per change ·
G7 reached, T11 toward independence, T6 by deploying more on lean · G8 partly (one unguarded
rule before Lynkeus) · G9 reached · G10 reached minimally.

---
## 6. Candidate D3 — Analyst and ontologist, domain first

**In one paragraph.** The owner's "more general agent": `technical_product_manager` and
`domain_expert` are merged into one `product_analyst`, which frames, researches, validates its own
assumptions against evidence and writes requirements and goals in one context, returning one
consolidated question report. `domain_modeller` becomes the standing owner *and curator* of each
domain's vocabulary and rules. There is no steward and no auditor: curation is an author's duty
plus the gate of 2.7. The vault is organised the way these two roles work — by domain: a domain
is a directory level under each kind's home and the first segment of every identifier, so an
identifier reads as a name, shows its domain and is the path.

### 6.1 First answers

- **What a reference refers to.** One landed note, and nothing else. There is no item identifier
  and no item field. Continuity is obtained by the owner's rule itself: every supersession settles
  its dependents in the same change-set (2.7), so on the default branch no live note points at a
  buried one unless an open question says why. "The current statement" is whatever live notes
  link to. A reference held *outside* the notes (a commit message, a chat, an unrevised anchor)
  reaches the current statement by following `superseded_by` from the buried note — a walk, done
  by `show --current`.
- **O2.** Anchors stay on the note and are repointed by judgement.
- **U4.** A domain is a directory under each home (`requirements/billing/`,
  `vocabulary/billing/`), a `bounded-context` note (`contexts/billing.md`) and the first segment
  of identifiers. D-043 holds: each kind still has one home; the domain is a level below it.
  A folder is then the reading unit of a domain (T5) without any hand-kept index.
- **U8.** As 2.2.

### 6.2 Vault-form side

**Identifiers and paths.**

| Kind | Grammar | Example → path | Who mints | Counter | On rename / re-domain / burial |
|---|---|---|---|---|---|
| `requirement` | `<ctx>\.R[1-9][0-9]*` | `billing.R12` → `requirements/billing/billing.R12.md` | number: Lynkeus at landing, per domain and kind (interim: the script) | yes, per domain — numbers stay small and two teams in two domains never collide | title not in the id; **a move to another domain is a new identity** (successor, `change: move`); burial moves the file, id unchanged |
| `invariant` | `<ctx>\.I[1-9][0-9]*` | `billing.I4` → `invariants/billing/billing.I4.md` | same | yes | same |
| `goal` | `G[1-9][0-9]*` | `G3` → `goals/G3.md` | same, vault-wide | yes, weakly | goals are stated for the product, not for a domain |
| `term` | `<ctx>\.<key>(~[1-9][0-9]*)?` | `billing.account` → `vocabulary/billing/billing.account.md` | the modeller names it | **no** | **a rename is a new identifier** (`billing.ledger-account` supersedes `billing.account`), so the identifier always shows the current word; a new meaning under the same word is `billing.account~2` |
| `bounded-context` | `<ctx>(~[1-9][0-9]*)?` | `billing` → `contexts/billing.md` | the modeller | no | the directory name is the key and never changes; a re-cut of domains creates new directories and new identities for what moves |
| landed kinds | unchanged | | | | |

`<ctx>` and `<key>` are `[a-z][a-z0-9-]*`. Basename equals identifier, unique in the vault
because of the domain segment. T1 is resolved toward sayable identifiers; the price is that
reclassification changes identity — the opposite choice from D2 and from the practice the
research cites.

**Frontmatter and relations.** Derived from body links by the kinds of the two ends, as D1
(same table). `bounded_context` is stated and must equal the directory and the identifier's first
segment. Term fields as D1.

**Lifecycle.** D-064 as accepted. An earlier draft of this candidate proposed a bounded "amend in
place for rewording" mode; the owner ruling of brief §7 closes that, and it is removed — a
rewording is a successor with `change: reword`.

**Decisions kept and revised (C6).** *Extended:* D-015's identifier clause (domain-qualified
names and per-domain counters as typed identifiers; basename is the identifier); D-062 point 3.
*Kept:* all others, including D-043. *Touched but not revised:* D-065 item 7 says the same word in
two vaults is two terms; this candidate applies the same reading inside one vault. Whether D-005's
`vocabulary/<context>/` layout is still live was not checked `[U]`. D-007 as 2.2.

**kadmos files that would change.** As D1, with homes that declare a domain level and per-domain
counters, and an identifier decision of a different content.

### 6.3 Agent side

| Role | Holder | Decides | Writes | Reads | Reaches the owner | Tools | Lean |
|---|---|---|---|---|---|---|---|
| **`product_analyst`** (new; replaces `technical_product_manager` and `domain_expert`) | subagent | problem, goals and measures, scope, wording of demands and acceptance; and the verdict on each of its own assumptions, with evidence | `goal`, `requirement`, product `decision`s; one analysis record per run (research, assumptions with verdicts, what was not validated) | owner's words quoted; the domain's vocabulary view; sibling requirements of the domain by title | one consolidated report — every question with context, consequence and a recommended answer `[F AG/domain_expert.md:218 — the expert's rule, kept]`; the main session resolves what it can and relays the rest: **1 relay per round, normally one round** | as the TPM today | deployed (it takes the slot `domain_expert` has) |
| `domain_modeller` | subagent | words, definitions, boundaries, invariants; in a *domain sweep*, which terms duplicate or contradict each other | `term`, `invariant`, `bounded-context`; modelling `decision`s; a sweep record | the domain's folder, which is small enough to read whole | stop-list items through the main session | as today | deployed |
| independent check (no new role) | `statement_checker`, started by `/techne-spec` on the drafted notes when the analyst's record lists unvalidated assumptions; the advocate round the commands already run for competing interpretations `[F CMD/techne-domain-analysis.md:34-62 via the note on agents]` | nothing | returns findings | the drafted notes and the analysis record | — | as today | `statement_checker` is deployed `[F CLAUDE_DELEGATION_LEAN.md:17-19]` |
| `architect`, planner, designers | as D1 | | decision notes (architect by draft through the main session) | | | | not deployed |

**Kind × author × profile** (the same in both profiles):

| Kind | Author |
|---|---|
| `goal`, `requirement` | `product_analyst` |
| `term`, `invariant`, `bounded-context` | `domain_modeller` |
| `open-question` | main session |
| `decision` | by subject; product: `product_analyst` |
| working records | the run's holder |

**Where the mechanics live.** As D1: skill `kadmos-notes`, the script, the two hooks, form in the
vault. No second description anywhere.

**Curation.** No curating agent. The modeller sweeps a domain's vocabulary when asked and at each
vocabulary pass (the folder is its unit). The analyst reads the titles of the domain's live
requirements before writing a new one. The landing gate of 2.7 keeps supersessions from leaving
stale dependents. What nobody does: look for a contradiction between two requirements of
*different* domains — that is left to review at each change, and is this candidate's gap on K11.

**DE / DM duplication.** The expert's discovery model disappears with the expert: the analyst
writes demands and assumptions, the modeller writes every entity, event, command and rule, once.

**Hand-offs.** One fewer than today (TPM → expert is gone). Main → analyst carries the owner's
words quoted, the domain, the vocabulary view, the question; it returns notes written, the
analysis record, questions. Main → modeller as D1.

### 6.4 What is asked of Lynkeus

| Rule | Mark |
|---|---|
| fields, memberships, closed sets, inverse `supersedes`, burial implication | declared today |
| typed targets; closed ordered sections | in the language, barely used |
| identifier grammar with a domain segment; basename equals identifier; identifier segment = directory = `bounded_context` | new |
| counters per domain and kind, minted at landing | new, and beyond what the owner promised ("counters") `[O]` — a per-directory scope is this candidate's own demand |
| relation fields equal body links by kind | new |
| the S9 checks of 2.7(8) — here they carry continuity of reference alone, with no item key behind them | new, **load-bearing** |

*Left to a named role:* duplicates and contradictions inside a domain (modeller, analyst);
across domains — nobody (stated above). *Without Lynkeus:* the script and hooks as D1; same-path
conflict in Git catches a double mint.

### 6.5 Files and order

M0–M4 and M6–M8 as D1. M5 differs and is the largest of the three: new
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

### 6.6 Worked example — the full profile (S1)

1. `/techne-spec`: the main session starts `product-analyst` with the owner's sentence quoted,
   `Domain: billing`, the vocabulary view.
2. The analyst researches, samples the export (7% of accounts have no billing contact) and
   returns one report: recipient, cadence, channel, disputed invoices, and what to do without a
   contact — five questions, each with a recommended answer. The main session relays; the owner
   answers four and leaves disputed invoices open. *(One round.)*
3. **Run `billing_reminders/1`, step `specify`, the analyst resumed.** Writes `goals/G3.md`,
   `requirements/billing/billing.R12.md`, `decisions/2026/12/D-012-…`, an analysis record; returns
   a draft open question, which the main session lands as `OQ-007`. Commit 1.
4. **Run `/2`, step `model`, `domain_modeller`.** Writes `vocabulary/billing/billing.account.md`,
   `billing.overdue.md`, `invariants/billing/billing.I4.md`; weaves the links into the unlanded
   requirement. Commit 2.
5. The record lists no unvalidated assumption, so `statement_checker` is not started. The owner
   reads the note and approves through the main session.

Sessions: the main one and two subagents. Relays: one round.

```markdown
---
note_id: "20261206101512"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
aliases: ["billing.R12", "Overdue invoice reminder"]
kind: functional
status: accepted
bounded_context: "[[billing]]"
serves: ["[[G3]]"]
rests_on: ["[[D-012-reminders-go-by-email-only]]"]
uses: ["[[billing.account]]", "[[billing.overdue]]"]
bound_by: ["[[billing.I4]]"]
supersedes: []
superseded_by: []
authorship: agent
run: "billing_reminders/1"
---
# Overdue invoice reminder

## Demand

When an invoice has been [[billing.overdue|overdue]] for three days, the system shall send one
reminder to the billing contact of the [[billing.account|account]] that owes it.

The reminder exists so that [[G3|invoices get paid without a person chasing them]]. It goes by
e-mail alone, because [[D-012-reminders-go-by-email-only|the owner ruled out SMS and in-app
notices]] for this piece of work. A customer must not be flooded:
[[billing.I4|no invoice draws a second reminder within seven days]]. Whether a disputed invoice
counts as overdue is [[OQ-007-does-a-disputed-invoice-count-as-overdue|not yet settled]]; until it
is, a disputed invoice draws no reminder.

## Acceptance

- Given an invoice due on 1 March and unpaid, when 4 March begins, then one reminder e-mail has
  gone to the account's billing contact. ^a1
- Given a reminder sent on 4 March, when the invoice is still unpaid on 8 March, then no second
  reminder has been sent. ^a2
- Given an invoice paid on 3 March, when 4 March begins, then no reminder is sent. ^a3
- Given an account with no billing contact, when a reminder falls due, then none is sent and the
  account appears in the list of accounts that cannot be reached. ^a4

## Boundary

Late fees and suspension of service are not part of this demand.
```

```markdown
---
note_id: "20261206103007"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
aliases: ["billing.account", "Account (billing)"]
bounded_context: "[[billing]]"
preferred: "account"
admitted: ["billing account"]
forbidden: ["customer", "wallet"]
former: []
category: entity
distinct_from: ["[[identity.account]]"]
status: active
supersedes: []
superseded_by: []
authorship: agent
run: "billing_reminders/2"
---
# Account (billing)

An account is the running record of what one customer organisation owes and has paid. Every
invoice belongs to exactly one account, and the account names the billing contact who receives
notices about it. An account is opened by its first invoice and is closed, never deleted.

It is not what [[identity.account|the identity context calls an account]], which is one person's
sign-in: many sign-ins may act for one account here, and neither can stand in for the other. In
this context the words "customer" and "wallet" are not used for it.

Acme Ltd, with three unpaid invoices and one billing contact, is one account. Dana's login at
Acme is not.
```

### 6.7 The same trace on a lean machine (S6)

Deployed: `product_analyst`, `domain_modeller`, `statement_checker`, the skill, script, hooks and
command. The trace is the one above. Differences: the vault is outside the repository (2.5), with
the same unverified guard `[U]`; the main session is the engineer and builds from
`show billing.R12` and the vocabulary view under Superpowers' skills; and the relay stays — on a
lean machine the owner still answers a subagent's report through the main session, once. The lean
set is the same size as today's (one agent leaves the exclude list, one deployed agent is merged
away).

### 6.8 Scenarios S2–S5, S7–S9

- **S2.** Reword: `billing.R19` supersedes `billing.R12`, `change: reword`; dependents confirmed
  in one pass. *Counts:* 2 created, 1 moved, 3 link targets, **1 counter** — the number changes
  with every successor. Meaning change: `billing.R23`. Reference states: a repointed link is
  current; a link still on `billing.R12` is unconfirmed; nothing in `billing.R12` against
  `billing.R23` says they are one item — only the buried note's `superseded_by`.
- **S3.** `identity.account` and `billing.account`: the homonym is visible in the identifiers
  themselves and in the folders. Rename: `billing.ledger-account` supersedes `billing.account`,
  `change: rename`; after the dependents are repointed their raw text reads
  `[[billing.ledger-account|account]]` — the dated wording is visible to any session reading the
  note, without a tool. Redefinition: `billing.ledger-account~2`, `change: meaning`. The two
  events differ in whether the key changed and in `change`. *Counts per event:* 2 created, 1
  moved, *k* link targets, 0 counters.
- **S4.** `billing.R27` and `billing.R28` supersede `billing.R23`; the test's anchor waits for
  the test writer; reported stale.
- **S5.** Counters are per domain; two branches adding to `billing` both mint `billing.R13` and
  meet as an add/add conflict on one path; `renumber` on the later branch. Branches in different
  domains never meet. The same new term key twice is a path conflict for the modeller.
- **S7.** `billing.R12` → `requirements/billing/billing.R12.md`, no lookup. If absent,
  `graveyard/*/*/billing.R12.md`, then follow `superseded_by` — one step per successor.
- **S8.** As D1; the import creates the domain's folders; `INV-1` stays as an alias.
- **S9.**

  | Dependent's kind | Judge (both profiles) | Product judgement reaches the owner by |
  |---|---|---|
  | `requirement`, `goal` | `product_analyst` | its report → main session → owner (one relay), or an open question |
  | `term`, `invariant`, `bounded-context` | `domain_modeller` (a "rule no longer wanted" verdict goes to the analyst) | — |
  | `open-question` | main session | directly |
  | code anchor | owner of the file | — |

  Dependents are found by the script in the superseding run; nobody sweeps afterwards except the
  gate. Outcomes and trace as 2.7. Because there is no item key, a dependent left unrepointed is
  the *only* sign that something changed — which is why the gate is load-bearing here.

### 6.9 Strengths, costs, failure conditions

**Strongest advantages.** Fewest roles and the fewest runs that still keep product judgement in
an isolated context; one question round instead of today's two agents each pausing. Identifiers
that read as names, carry the domain, are the path, and after a rename show the current word.
A domain is something one can open as a folder. No item machinery at all.
**Real drawbacks.** The independent challenger is gone: the analyst validates its own framing,
and `statement_checker` checks claims against evidence, not whether the right question was asked.
The relay to the owner stays. A re-cut of domains re-identifies every note that moves. Numbers
change at every successor. Nobody looks across domains. The domain in the identifier goes against
the practice the research found `[R read/search]`.
**It fails if** domains are re-cut often in a young product; if the merged agent passes its own
assumptions; if supersessions are frequent and wide, since every one of them must be settled
before landing with no item key to fall back on.
**Cost `[I]`.** S1: main + 2 subagent runs, one owner round.
**Tentative.** Per-domain counters; `~n`; goals outside domains; `statement_checker` as a
sufficient substitute.

### 6.10 Against the characteristics and the goals

| C | Observation |
|---|---|
| C1 | example notes pass (a)–(e); 0 parenthesised links; raw link targets are short and readable |
| C2 | current / unconfirmed / blocked for notes after the gate; no item behind a reference; external references need a walk |
| C3 | grammar regular; names for terms and contexts, per-domain counters elsewhere; id = path; re-domain changes identity; landed ids untouched |
| C4 | S2 reword: 2 created, 1 moved, 3 link targets, 1 counter |
| C5 | S3 worked; homonym visible in the id; rename changes the id, redefinition adds `~n` |
| C6 | extends D-015 (identifier clause) and D-062 point 3 |
| C7 | 5 new capabilities; S9 gate load-bearing, with a script stand-in |
| C8 | 4 new kinds + 1 extended; 1 skill, 1 agent added, 2 removed, 1 command, 1 script, 2 hooks |
| C9 | no empty or doubled cell; 1 relay; consistency owned inside a domain, not across |
| C10 | as D1 in order; about 50 files; the M5 step is the widest |
| C11 | `[U]`: dotted and `~` basenames in Obsidian, hooks on an external vault, D-005's status, self-validation quality |
| C12 | a merged analyst and a sweeping modeller both work a domain as a unit → domain folders; no curator → the gate must hold → the S9 demand on Lynkeus is essential |
| C13 | S1: 1 main + 2 subagents; G1(d): 1 note + 1 hop |

G1 reached · G2 partly (the gate, not an identity) · G3 reached, T1 traded toward sayable ·
G4 reached · G5 reached inside a domain; cross-domain mapping stated but unowned · G6 reached ·
G7 reached without an independent challenger (T11 partly given up) · G8 reached with stand-ins ·
G9 reached · G10 reached minimally.

---
## 7. The candidates side by side (no ranking)

| Parity question | D1 Posture and skill | D2 Product manager and desk | D3 Analyst and ontologist |
|---|---|---|---|
| Holder of product judgement | main session following a skill | `product_manager` subagent | `product_analyst` subagent (TPM + expert) |
| Relays owner ↔ note | 0 | 1 per round, 2 rounds | 1 per round, normally 1 round |
| Independent challenger | `domain_expert`, kept | `domain_expert`, kept | none; `statement_checker` on claims |
| Who puts a note on disk | each author, through script and hooks | the steward only | each author, through script and hooks |
| Write-time check | deterministic (hooks) | a session (steward) + script | deterministic (hooks) |
| Curator | read-only `spec_auditor` | `spec_steward` | authors + landing gate |
| S9 judge for requirements | main session, asks the owner directly | manager judges, steward executes | analyst, relayed |
| S9 judge for terms and invariants | modeller | modeller, steward executes | modeller |
| A reference refers to | a revision; the item is in the id (`REQ-42.2`) | a note; the item is a field (`origin`) | a note; no item |
| Domain carrier | context note + field; id segment for terms only | context note + field | directory level + id segment for all |
| Term identifier | `billing.account.2` (key frozen at birth) | `TERM-014` (mute) | `billing.account` (changes on rename) |
| Id → path | exact | lookup | exact |
| kadmos decisions extended | D-015 clause, D-062 pt 3 | D-062 pt 3 | D-015 clause, D-062 pt 3 |
| Agents: added / removed / lean set | +1 / −1 / same size | +1 (+1 renamed) / 0 / +2 | +1 / −2 / same size |
| S1 sessions | main + 1–3 | main + 3–4 | main + 2 |

**Main trade-off between them.** Where independence and uniformity come from. D1 buys directness
(no relay, one arrangement for both profiles) and gets uniform form from scripts and hooks, at the
price of the main session judging its own framing. D2 buys an accountable product agent and a
single landing hand, at the price of a relay, an extra hand-off and run on every batch, and a
heavier lean set. D3 buys the fewest roles and name-like identifiers, at the price of the
independent challenger and of identities that move when domains are re-cut.

**What would flip a comparison (PSDA.9).** Each is an observation someone could make:

1. *A skill-held product posture produces weaker requirements than an isolated agent.* Test: the
   same three demands run through `/techne-spec` (D1) and through an agent (D2/D3), judged blind
   by the owner. If true, D1's chief advantage is paid for in content quality.
2. *Hooks cannot guard a vault outside the repository.* Then on work machines D1 and D3 lose their
   deterministic check and fall back to the script being run voluntarily; D2's steward is
   unaffected but its `globs` guard is also lost.
3. *Obsidian mishandles a dot or `~` inside a basename, or does not offer alias completion.* D1
   and D3 change separator; D2 is unaffected.
4. *Lynkeus cannot check a body diff limited to link targets, or cannot mint at landing.* S9's
   enforcement then rests on the hook in all three; D2's double-mint exposure stays open; D3,
   whose continuity rests on the gate alone, is hit hardest.
5. *Landed statements are superseded often and the changed notes have many dependents.* Repoint
   volume and the number of judgements grow in all three; D2 adds a hand-off to each; D3 has no
   item key to fall back on when a dependent is left behind an open question for long.
6. *Domains are re-cut.* D3 re-identifies notes; D1 re-identifies terms only; D2 nothing.
7. *The main thread can be started under an agent definition.* Then D2 can drop its relay and
   moves toward D1 on directness while keeping the agent file as the role's carrier.

## 8. Synergies found, and elements worth combining

**Inside the candidates — one choice paying for several goals.**

- *Basename = identifier, no slug* (D1, D3): the identifier is the path (G3, S7), is the link
  target a session can write without a lookup (G7's "handed locations, not recomputing them"),
  makes display text obligatory so links are woven by construction (G1), and turns a double mint
  into a Git path conflict (K7) before Lynkeus exists (G8). Its drawback — mute file names in
  Obsidian — is closed by putting the title in `aliases`.
- *Relations derived from body links by the kinds of the two ends* (D1, D3): one authoring
  surface (T3), no field-against-prose disagreement (K10), consistent with D-065's reason for
  dropping relation words, and — because a landed body is immutable — the derived fields can only
  change through a repoint, which is exactly the one change the owner admits.
- *The stale link as the "not yet judged" state* (base): no status field to keep, D-020 holds,
  the owner's ruling is implemented by the thing it names, and Obsidian already shows it. Its
  drawback — invisible to a session that only reads the note — is closed by building briefs
  through `show`.
- *"The supersession and its dependents' verdicts land in one change-set"* (base): reuses a rule
  kadmos already wrote for lock changes, gives the default branch only two states (confirmed,
  blocked by an open question), and gives the curator a finite job.
- *Form in the vault, procedure in the skill* (base): removes the cause of the stale `config`
  (K1), makes the lean profile work without any agent file (K12), and lets descendants extend a
  kind without a devbox-setup change.
- *The derived vocabulary view* (base): replaces `domain_model.md` for ten readers (G9), costs
  tens of tokens per concept (C13), gives C-10 the forbidden and former words (G5), and — with
  `--legacy` — is the migration bridge that lets writers switch before readers.
- *Notes carry `run`, trailers do not list note ids* (base): ties notes to commits by the
  branch's existing convention and survives renumbering at landing.
- *Posture as a skill* (D1): removes the relay (K14), makes S6 identical to S1 (K12), and frees
  the TPM's template half to become kadmos templates (K1). Its drawback — no independent view —
  is closed only partly, by keeping the expert as a separate holder.
- *Draft placeholders `[[?word|word]]`* (D2): hide mute handles from authors, make the
  no-write-tool agent the normal case, and give the steward the one place to refuse a word that
  has no concept.
- *Domain as folder* (D3): a reading unit without an index (T5), a unit for the modeller's
  sweep, per-domain counters that parallel teams do not share, and homonyms that cannot be
  confused.

**Elements I think are worth combining with other planners' candidates** (offered as parts; I do
not rank the wholes):

1. The S9 role rule — *the judge is the role that authors the dependent's kind; the weight of the
   judgement follows the declared sort of change; a product verdict reaches the owner through
   whichever holder talks to him, otherwise as an open question* — is independent of the
   identifier scheme and fits any vault form.
2. The stale-link-as-state and one-change-set rules (2.7).
3. `kadmos_note.py vocab` and `vocab --legacy`, for any design that replaces `domain_model.md`.
4. Ownership per kind instead of per phase, which removes the expert/modeller duplication under
   every role arrangement.
5. The `Spec:` brief line and the placement of that rule in `SK/config` (deployed on lean).
6. D2's draft block for holders without write tools — usable inside D1 or D3 for `architect`.
7. D1's read-only auditor can be added to D3 to close its cross-domain gap; D3's domain sweep can
   be given to D1's modeller.
8. D1's posture skill and D2's agent file are two carriers of the same role description; if
   observation 7 above holds, one text could serve both holders.

## 9. A marked remark on the goals (not a change to them)

`[I]` Characteristic C4 counts "file operations and minted ids per small change". After the owner
ruling, a small change also obliges link repoints and one judgement per dependent. I have counted
repointed link targets in every S2/S3 line, but C4's wording does not ask for the number of
*judgements*, which is the larger cost for a meaning change. Reviewers may want to read C4 as
including it. I report against C4 as written.

## 10. A.7 review of this file

1. **Acting subject.** Every action is given to a session holding a role, the owner, Lynkeus,
   Obsidian, Git, or a script run by a session. Repaired while writing: "the skill writes the
   note" (a skill is a description; the main session following it writes); "the hook checks"
   is kept only where a deployed hook script is actually executed by Claude Code; "kadmos
   distributes templates" means kadmos's `distribution/` holds them — carrying them into a
   descendant vault is Pinax's or the materialiser's work, outside both repositories.
2. **Distinctions named where used.** Role against holder carries the candidates: D1 gives the
   product role to the main session, D2 and D3 to a subagent; D2's optional mode gives the same
   description to a different holder. Author of a statement against the hand that lands the note
   is used only in D2, where they differ.
3. **Description boundary.** Three descriptions stay apart: the product's specification (the
   example notes), the vault form (kinds, grammars — sections x.2), the role and method
   descriptions (sections x.3). The script and hooks are executable artefacts in devbox-setup,
   not part of kadmos, which ships declarations only.
4. **Method and work.** The skill `kadmos-notes` is a method description; a run is work; the
   revalidation record is a record of work, and the verdict in it is a judgement made by a holder,
   not a property the note has.
5. **Episteme and carrier.** Note, statement, item, concept, term, identifier and path are kept
   apart: a term note states a *concept* of one context; `preferred`, `admitted`, `forbidden`,
   `former` are *terms*; the identifier `billing.account.2` (D1) is a key that keeps a word
   chosen at birth and is said not to be the term; "id → path" is always a relation between two
   things. Repaired: "the requirement changes" became "a successor note states the changed
   demand"; "links follow the item" became "a link is repointed to a successor by a judgement".
6. **Grouping.** "The agents", "the consumers" and "authors" are never actors; tables name which
   role-holder acts.

## 11. What is tentative, and what I could not do

**Tentative or unverified, across candidates.** That hooks can guard a vault outside the
repository on a work machine. That Obsidian resolves basenames containing `.` or `~`, and that
alias completion inserts display text. Everything asked of Lynkeus beyond the clauses kadmos's
own specs already use — its repository was not read (U2). Token figures are estimates; no real
`spec.md`, `domain_analysis.md` or `domain_model.md` was measured (U7). The D-007 cases in
daidalos, apme and nomos were not read (U3). Where Superpowers' `brainstorming` writes its design
document. That Claude Code can run the main thread under an agent definition (D2's optional
mode). The status of D-005's `vocabulary/<context>/` layout (D3). That a skill followed by the
main session preserves the quality of the TPM agent's requirements. The frequency of supersession
in a real project, on which the cost of S9 depends.

**Not done.** The full research report was read only in parts (sections 4–6 and the matrices);
`implementation_planner.md`, `code_reviewer.md`, the engineer agents, `formal_model_writer.md`,
`api_designer.md`, `database_designer.md` and `unit_tests_writer.md` were consulted through the
line-cited note on agents and spot-checked (`code_reviewer.md:244-254`,
`se_output.schema.json:110-193`), not re-read in full; `workflow` and `agent-communication` were
read in the parts cited. FPF patterns were applied from their Solution and checklist sections
(PSDA.1, PSDA.5, PSDA.9, A.7:14) or from their checklists only (C.38, C.39, C.40, B.5.2.1, C.32,
A.15.10); C.32.MWA was not opened. No candidate was tried on a real vault. I did not rank the
candidates.

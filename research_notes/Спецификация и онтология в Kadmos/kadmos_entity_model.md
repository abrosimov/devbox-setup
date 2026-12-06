# Kadmos entity model: inventory of what exists today

Source: local repository `/home/user/kadmos` (shallow clone, HEAD `408316f` "CAD-FR-34: one note per review round"), 309 tracked files. All paths below are relative to that repository. "Adopted" = stated in a live `.vault-spec.txtpb`, an `active` standard or an `accepted` decision. "Planned" = a `roadmap-item` with `status: planned`/`spike` or a request with `status: proposed`. "Buried" = lies under `graveyard/`.

Kind: research finding — a reading of the kadmos repository at the commit above; nothing here is an owner decision. It answers "what does kadmos hold and what has it decided today" for whoever implements the chosen option or checks a claim about kadmos. Shortened; the fuller text is `git show 6800482:"research_notes/Спецификация и онтология в Kadmos/kadmos_entity_model.md"`.

## 1. What note kinds/subtypes exist today

### Cited Findings

**Schema carrier and universal frontmatter**
- Schema: `.vault-spec.txtpb` files in the Lynkeus language `vault.v0` — a root `RootSpec` plus per-directory `DirectorySpec` deltas; a kind's contract is declared in its one home directory, never at the root — `.vault-spec.txtpb` lines 1-4; D-051; D-043.
- Registry (`admits`): the 17 kinds of the table below — `.vault-spec.txtpb` lines 5-25. Roles (`roles {}`): identity = `note_id`; kind claim = `subtype`; typed id = `aliases`.
- Baseline every note carries: `note_id` (required, unique vault-wide, quoted string of 14 or 17 ASCII digits), `type` (required, non-empty; values in use are `meta` and `note`), `subtype` (required), `created` (required date), `language` (required, `ru`|`en` in the source vault; `en` only in the descendant spec), `gov_self_evolvement` (required boolean), `aliases` (optional), `retention` (optional), `retained_from` (optional) — `.vault-spec.txtpb` `baseline {}`; `distribution/vault_spec.txtpb` line 55.
- Root field set OPEN, each kind's CLOSED; property names lower snake_case — `.vault-spec.txtpb` and every directory spec.
- "Lynkeus has no two-level kind (gap G-1): the kind is `subtype`; what the two levels mean is the ontology work" — `.vault-spec.txtpb` lines 50-51; `roadmaps/lynkeus-schema-migration/09-type-and-subtype.md`.
- `tags` is removed and not declared — D-061 (`templates/note_template.md` still carries `tags: []` — stale).
- `note_id` and typed-handle allocation, widths and the identifier census: `identifier_schemes.md § A1`.
- An undeclared kind is an error, not an exemption — D-056.

**Kind-by-kind table** (home, id, fields beyond baseline, status values, body, census at HEAD)

| Kind | Home / path pattern | Typed handle | Kind-specific frontmatter | Status vocabulary | Body contract | Notes at HEAD |
|---|---|---|---|---|---|---|
| `decision` | `decisions/<yyyy>/<mm>/D-NNN-<slug>.md` | `D`, width 3, in `aliases` | `status`, `supersedes` (required edge list, inverse `superseded_by`), `superseded_by` (required edge list), `authorship` (opt `agent`\|`human`), historical `conversation`, `adopted_in_kadmus` | `proposed`, `accepted`, `superseded` | Template sections Decision / Rationale / Consequences / Sources ("none is optional" per skill); not machine-checked (no `sections` clause) | 65 (incl. 6 under `graveyard/`) |
| `open-question` | `open_questions/<yyyy>/<mm>/OQ-NNN-<slug>.md` | `OQ`, width 3 | `status`, `resolved_by` (edge list), `superseded_by`, `blocks` (edge list) | `open`, `resolved`, `superseded` | Template: `**Question.**`, `**What will resolve it.**`; no answer section | 5 (3 live, 2 archived) |
| `deliberation` | `deliberations/<yyyy>/<mm>/DELIBERATION-NNN-<slug>/` (root note same name) | `DELIBERATION`, width 3 | `status`, `move_budget` (required integer, template default 12), `about`, `interim_rule`, `resolved_by`, `superseded_by`, `escalated_to` | `open`, `converged`, `exhausted`, `dissolved`, `superseded` | `**Subject.**`, `**Out of scope.**`; no log/verdict | 1 |
| `position` | beside its deliberation, `POSITION-NNN-<slug>.md` | `POSITION`, width 3 | `deliberation` (required edge 1..1), `status`, `authorship` (required), `assistant`, `eliminated_by`, `adopted_by`, `supersedes`, `superseded_by` | `standing`, `eliminated`, `superseded`, `adopted` | `**Claim.**`, `**Grounds.**`, `**Eliminated if.**` | 4 |
| `objection` | beside its deliberation, `OBJECTION-NNN-<slug>.md` | `OBJECTION`, width 3 | `deliberation`, `against` (required edge 1..1), `grounds` (`rule`\|`evidence`\|`none`), `cites`, `status`, `authorship`, `assistant`, `overruled_by`, `gap_question` | `open`, `sustained`, `overruled`, `withdrawn`, `gap` | `**Objection.**`, `**Grounds.**`, `**Answered when.**` | 3 |
| `standard` | `standards/` (flat, linked by file name) | none | `status`, `superseded_by` (scalar edge) | `draft`, `active`, `superseded` | free | 22 |
| `interaction-rule` | `interaction/` | none | `status`, `superseded_by` | `draft`, `active`, `superseded` | free | 4 |
| `principle` | `interaction/principles/` | `PRINCIPLE`, width 3 | `origin` (required edge 1..1), `status`, `superseded_by` | `active`, `superseded` | free | 2 |
| `changelog-entry` | `changelog/<yyyy>/<mm>/<yyyy-mm-dd>-<slug>.md` | none | `status` | `immutable` only | generated lines `Added:`/`Edited:`/`Archived:`/`Buried:` of Wikilinks | 23 |
| `roadmap-item` | `roadmaps/<initiative>/...` (not dated) | none ("linked by filename") | `status`, `priority` (`low`\|`medium`\|`high`\|`top-3`), historical `conversation` | `planned`, `in-progress`, `done`, `dropped`, `spike` | free; no template | 73 |
| `state-snapshot` | `state/<yyyy>/<mm>/` | none | `event`, `previous_snapshot` | — | retirement debt, no new note (D-020) | 8 |
| `harvest-candidate` | `harvest_insights/` | none | nothing beyond baseline | — | free | 1 |
| `katoptron-case` | `katoptron/<yyyy>/<mm>/<slug>/` | none | `note_role: artifact`, `artifact_kind: retrospective`, `publication_status`, `authorship: agent`, `assistant`, `verification`, `related`, `evolved_from` | — | closed legacy corpus | 4 |
| `katoptron-behaviour-case` | `katoptron/<year>/<mm>/` | none | `note_role`, `artifact_kind`, `publication_status: published`, `published_at`, `status`, `superseded_by`, `authorship: agent`, `assistant`, `session_id`, model metadata, `source_refs`, `related`, `evolved_from` | `active`, `superseded` | **the only kind with a machine `sections` clause**: closed, ordered `What Happened`, `Why`, `Prevention Options`, `Self-Reflection`, `Lessons Learned` | 0 |
| `external-feature-requirement` | `requests/<yyyy>/<mm>/<dd>/<from>/<requirement_id>-<slug>.md` | **not** a typed handle: `requirement_id` field, pattern "upper-case words joined by `-`, last word digits" (e.g. `CAD-FR-18`) | `requirement_id`, `from`, `to`, `co_requesters`, `blocked_by` (string lists), `status`, `resolved_by`, `supersedes` (both plain, not edges), `authorship` (required) | `proposed`, `accepted`, `deferred`, `rejected`, `done`, `superseded` | Template sections Need / Requirement / Acceptance / Anchors (not machine-checked) | 34 |
| `term` | `vocabulary/` | `TERM`, width 3 | `bounded_context` (required, untyped) — nothing else | none declared | none; no template | **0** |
| `agent-artifact` | no home; "placed by the adopting project" | none | no contract; templates carry `note_role`, `artifact_kind` (`research`\|`proposal`\|`review`\|`retrospective`), `publication_status`, `status`, `authorship: agent`, `assistant`, `source_refs`, `related` | (templates: `active`) | Templates: Objective / Output / Sources And Limits | 0 |

Sources for the table: the `.vault-spec.txtpb` of each home directory and of the root (lines 26-29); `templates/*.md`; `standards/deliberation.md`; `standards/changelog-imprint.md`; `standards/agent-contributions.md`. Census: `type:`/`subtype:` frontmatter of all tracked `.md` notes at HEAD.

- A 16th in-use subtype `plan` (one note, `roadmaps/cadmus-iwe-split/plan.md`) is declared nowhere — a known finding (`roadmaps/.vault-spec.txtpb` comment; D-048 clause 8).
- No index notes, Maps of Content, `rule` notes or state snapshots: subtypes `rule` and `moc` are removed — D-051 clause 3; D-020; `AGENTS.md` § Notes. No session logs (`conversations/` deleted) — D-022.
- A descendant vault receives four registered kinds: `standard`, `changelog-entry`, `agent-artifact`, `katoptron-behaviour-case` — `distribution/vault_spec.txtpb` lines 5-12. apme declared its own `decision` kind "because the distributed specification declares none" — `requests/2026/11/29/apme/CAD-FR-31-...md`.
- `templates/` holds 14 templates (five `ai_*`, `decision`, `deliberation`, `external_feature_requirement`, `katoptron_case`, `note`, `objection`, `open_question`, `open_question_answer`, `position`); none for specification, requirement, term, roadmap item or standard.
- Authoring skills (5): `scoped-agent-markdown`, `vault-scaffold-engineering`, `write-decision-or-open-question`, `write-deliberation`, `write-katoptron-case` — `.agents/skills/`.
- An answer to an open question is a `decision` written from `templates/open_question_answer_template.md`, whose Decision section opens "Answers [[OQ-NNN-slug]]." — not a kind of its own.

**Who may write what**
- An agent-drafted decision carries `authorship: agent` and `status: proposed`; `accepted` only on the owner's explicit approval words ("silence is not approval") — `.agents/skills/write-decision-or-open-question/SKILL.md`; `interaction/approval-gates.md`; D-034.
- An open question is "a question that only the owner can settle"; what the agent can settle from the repository is research — same skill § Choose the record.
- A request in `requests/` is filed by another repository; "the requester never edits a landed body; the receiver answers through status and resolved_by", by a decision — `requests/.vault-spec.txtpb` comment; skill.
- In a deliberation each move has one author; only a human raises `move_budget`; an agent does not paraphrase a human move — `standards/deliberation.md` §§ The root note, Authorship.
- Agents do not author human assessment or rewrite human prose; the adopting project places agent artefacts — `standards/agent-contributions.md`.
- Katoptron retention is initiated only by the observer — D-044.

### Inferences
- `type` is `meta` for the vault's own governance (decision, standard, roadmap-item, changelog-entry, principle…) and `note` for content (open-question, deliberation, request, katoptron); the split is declared but undefined ("ontology work"), so no rule tells a new specification or term kind which `type` to take.
- `standard` is the closest existing form to a specification note (normative prose, flat directory, file-name links, `draft|active|superseded`), but it is kadmos's own form standard, not a project's product specification.
- Typed handles exist for 7 kinds (D, OQ, DELIBERATION, POSITION, OBJECTION, PRINCIPLE, TERM). `CAD-FR-NN` is a pattern-checked field, not a handle in `aliases`, so `REQ-NNNNN` or `INV-NNNNN` would be a new descriptor.

### Gaps
- The `vault.v0` language definition (`contract.proto`) is not in this repository (D-063 places it with Praetor/Lynkeus); the primitives open to a new kind (e.g. typed `target_kinds` on an edge, which every existing edge leaves empty) are inferred from usage.
- Lynkeus was not run; the repository does not say whether the vault validates.

## 2. What link/relation types exist

### Cited Findings
- Wikilinks stay the form between notes of one vault; the kadmos link is used from one vault into another, into the referring vault from outside a note body, and from code — `standards/kadmos-links.md` intro; `decisions/2026/11/D-065-one-kadmos-link-format-and-code-links-without-slugs.md` clause 1.
- Grammar `kadmos://<authority>/<path>[#<fragment>]`; authority = `oikos` (reserved for the referring vault; for code, the vault of the code's own repository) or the local name of a **direct** dependency from the vault's Pinax manifest; path = target's active path relative to vault root with `.md`, never a retention root; fragment = `#<heading>` or `#^<block-id>`; line numbers are not addresses — `standards/kadmos-links.md` § Grammar.
- In a note body it is a Markdown link with free text; in frontmatter a plain string (declared as string until `vault.v0` has a field kind that checks the grammar) — `standards/kadmos-links.md` § Where a link stands in a note.
- Code link: a comment `ariadne-kadmou[<kadmos-link>]`, e.g. `// ariadne-kadmou[kadmos://oikos/decisions/2026/11/x.md#Decision]`; "The link carries no slug and no relation… A note does not link into code" — `standards/kadmos-links.md` § Links from code; D-065 clause 5 ("slugs and relations carry no meaning… `anchored_by` does not return").
- Resolution outcomes: `resolved` (passes), `stale` (target under `archive/`/`graveyard/`; reported, does not fail), `renamed` (reported), `missing` (fails), `not a direct dependency` (fails) — `standards/kadmos-links.md` § Resolution; enum `ResolutionOutcome` in `proto/cadmus/v1/conformance.proto`; vectors in `standards/kadmos_links_vectors.txtpb` (which use the example `kadmos://nomos/invariants/INV-00007-single-writer.md#Statement` and `#^single-writer`).
- A link to a buried/archived note stays valid and is expected; a link in a landed body is not edited to follow a *replaced* target (only a *moved* one) — `standards/kadmos-links.md` § Resolution; `decisions/2026/11/D-062-links-in-a-landed-body-follow-a-moved-target.md`. This is kadmos's rule today; the owner has since ruled that links to other notes may change (`../Kadmos spec design/00_owner_brief.md § 7`), and the candidate rule that would replace it is `../Kadmos spec design/05_revised_candidates.md § 2.2`.
- Dependencies: declared by hand in the Pinax manifest; lock = OCI index; "Pinax moves bytes and Lynkeus judges state"; a vault with no manifest links only to `oikos` — `standards/kadmos-links.md` § Dependencies.
- Frontmatter edge fields in force (all `target_kinds {}` empty, i.e. untyped targets; `must_resolve: true` unless noted): `supersedes`/`superseded_by` (decision, declared as inverses; also position, deliberation, standard, interaction-rule, principle, open-question, katoptron-behaviour-case), `resolved_by` (open-question, deliberation), `blocks` (open-question), `about`, `interim_rule`, `escalated_to` (deliberation), `deliberation`, `eliminated_by`, `adopted_by` (position), `against`, `cites`, `overruled_by`, `gap_question` (objection), `origin` (principle), `related`, `evolved_from`, `source_refs` (katoptron), `previous_snapshot` (state-snapshot), `conversation` (historical, `must_resolve: false`) — the directory `.vault-spec.txtpb` files listed in §1.
- On `external-feature-requirement`, `resolved_by`, `supersedes`, `blocked_by`, `co_requesters` are plain strings/lists, not edges (values in use: `"D-065"`, `"[[D-064-...]]"`, `[J-4]`, `[OQ-001]`) — `requests/.vault-spec.txtpb`; e.g. `requests/2026/09/26/nomos/CAD-FR-05-typed-relation-kind.md`, `CAD-FR-03-...md`.
- State implications tie status to edges: `superseded` requires `superseded_by` and `retention: buried`; `resolved` open question requires `resolved_by` and `archived`; `eliminated` position requires `eliminated_by`; `gap` objection requires `gap_question`; etc. — `.vault-spec.txtpb` `implications {}` blocks.
- No live note is unreachable; links from `archive/` and `graveyard/` give no reachability; Obsidian backlinks make a link bidirectional for navigation — `decisions/2026/10/D-057-no-live-note-is-unreachable.md`.
- Link to other notes; never copy, quote or rephrase their prose — `AGENTS.md` § Notes; `standards/landed-note-lifecycle.md` § Content of other notes. Exception: a successor may restate a buried/archived predecessor — `decisions/2026/11/D-064-a-landed-note-changes-through-a-successor.md` clause 1.
- CAD-FR-05 (typed relation kind) is `accepted` only "in the form of point 4" of D-065: the target grammar is the kadmos link and the field kind is to be declared in the Lynkeus language; "A non-note artefact is not a target" — D-065 clause 8.
- Planned, not adopted: links to a paragraph via Obsidian `^id` inside a vault (`roadmaps/references/paragraph-links.md`, planned; D-065 clause 3 already admits `#^block` in a kadmos link); frontmatter declaring that code is expected to point at a note (`roadmaps/references/code-expected-for-a-block.md`, planned); Lynkeus resolving code links and emitting an LLM agreement-check prompt (`roadmaps/tooling/lynkeus-resolves-and-checks-code-links.md`, planned); how a heading with a space is written in a link is open (same item).
- Buried predecessors: `graveyard/2026/12/D-036-cross-instance-references.md`, `D-037-dependencies-through-pinax.md`, `D-038-code-anchors.md` (three-field anchor `ariadne-kadmou[<slug>|<relation>|<reference>]`, closed relation vocabulary `implements`, `tests`, `evidences`, frontmatter `anchored_by`), `graveyard/2026/12/code-anchors.md`, `cross-instance-references.md` — all superseded by D-065.

### Inferences
- "Typed relation" in kadmos today means "a named frontmatter field on the source kind"; the relation name is the field name, the target type is unconstrained in the schema. An ontology (typed relations between concepts) would be expressed as new edge fields on a `term`/spec kind, or needs a new language feature — no generic `relation:` carrier exists.
- Because relations on code links were deliberately deleted (D-065 rationale: "A slug and a relation said nothing that the link itself does not say, while each needed a check of its own"), a design that reintroduces relation words on links (`implements`, `verifies`…) runs against a fresh owner decision (2026-11-26); relation words in **frontmatter** fields are still the house style.
- Heading/block fragments are stable addresses only because bodies are immutable; a spec note's `## Statement` heading can therefore be a durable link target (the vectors already assume `invariants/INV-00007-...md#Statement`).

### Gaps
- `standards/kadmos-links.md` leaves open: text after the closing bracket in a code comment; headings with non-URI characters; resolution of a link whose target was evicted; how a stale link in code is answered (awaits CAD-FR-32).
- Pinax manifest format/dependency root are "declared once Pinax fixes its directory and manifest format" — not yet declared in `.vault-spec.txtpb`.

## 3. Does a "requirement" entity exist, and in what form

### Cited Findings
- `external-feature-requirement`: path `requests/<yyyy>/<mm>/<dd>/<from>/<requirement_id>-<slug>.md`; sections Need ("what the requester cannot do today"), Requirement ("One testable statement of the capability"), Acceptance (observable checks), Anchors (path or id in the receiving repository) — `requests/.vault-spec.txtpb`; `templates/external_feature_requirement_template.md` (which still says `to: cadmus`).
- Its lifecycle: `proposed|accepted|deferred|rejected|done|superseded`; a superseded one is buried but, unlike other kinds, "the requirement kind has no such field [`superseded_by`] and is buried only" — `.vault-spec.txtpb` comment before `implications` and the second `implications` block.
- Requesters seen in `requests/`: `nomos`, `agents-hooks-guard`, `warp-and-weft`, `apme`, `daidalos`, `devbox-setup`. Status census: CAD-FR-03 `rejected` (by D-064), CAD-FR-05 `accepted` (D-065), CAD-FR-14 `rejected` (D-065); all other 31 `proposed`.
- `REQ-`, `SC-`, `WS-` ids appear nowhere as kadmos notes; `INV-`/`SC-` appear only as examples from other repositories (`nomos` vector `INV-00007-single-writer`; daidalos `INV-00017`, `INV-00035`, `SC-00014`…`SC-00052`) — `standards/kadmos_links_vectors.txtpb`; `requests/2026/11/29/daidalos/CAD-FR-32-...md`. Inference: daidalos keeps invariant and scenario notes with 5-digit handles (its own request says so); the `nomos` identifier is an illustration in a conformance-vector file, not an observation of that vault (`../Kadmos spec design/06_acceptance.md § 1.3`).

**Planned roadmap items (`roadmaps/note-kinds/`, all `status: planned`, `priority: medium`, created 2026-10-04 except frontmatter-trim)**
- `requirement-and-adr-subtypes.md`: "Composite subtypes for functional requirements, non-functional requirements and architecture decision records, each a dated directory of notes, for example `functional-requirements/YYYY/MM/<slug>/`." Open: relation of an ADR to `decision`; shared structure with the specification subtype.
- `specification-subtype.md`: "A composite specification subtype: a directory that is the specification, with its related notes living beside it." Open: "The root note of the directory and the roles of the notes around it"; "Lifecycle of the whole versus its parts."
- `research-subtype.md`: "A composite, AI-assisted research subtype: a directory of linked notes that separates what an agent produced from what a human assessed or wrote. Open questions link to it for their findings." Open: layout; relation to the existing `agent-artifact` research kind.
- `work-item-synergy.md`: "One model for recording intended work and its outcome: tasks, roadmap items, open questions and decisions linked into a single chain, or one work-item subtype at several scales." Open: whether a task is a separate subtype or a small `roadmap-item`; which links connect a work item to the question it answers and the decision it produces.
- `frontmatter-trim.md` (2026-11-18): remove properties that carry no information — candidates `gov_self_evolvement`, `type`, `retention`; one-valued `to`, `note_role`, `artifact_kind`; path-derivable `requirement_id`, `from`, `deliberation`, `created`; empty placeholders; declared-but-unused properties.

**Requests that touch requirements / specifications / vocabulary / ontology / kinds / work items**
- CAD-FR-02 (nomos, proposed): a normative-specification subtype family with six states (accepted, drafting, research note, parked, superseded, non-normative working note) and stated transitions.
- CAD-FR-03 (nomos, **rejected** by D-064): per-subtype mutation policy (mutable-under-version-bump, fact-correction-with-record).
- CAD-FR-04 (nomos, proposed, blocked by OQ-001): addressable in-body claim atoms (e.g. `IDEM3`) with a prefix registry, one owner note per prefix.
- CAD-FR-05 (nomos, **accepted** in narrowed form by D-065): typed relation kind.
- CAD-FR-06 (nomos, proposed, blocked by OQ-001): governed non-note artefacts with owner note and SHA-256 digest.
- CAD-FR-07 (nomos, proposed): family-version field and family-changelog subtype beside the change-set imprint.
- CAD-FR-09 (nomos, proposed): a section contract any subtype may declare (partly delivered in Lynkeus as the `sections` clause — `roadmaps/lynkeus-schema-migration/12c-kind-sections.md`, done — but used only by Katoptron).
- CAD-FR-10 (nomos, proposed): prose budgets (words per note/section/paragraph) as schema data.
- CAD-FR-11 (nomos, proposed): placement rule for agent output.
- CAD-FR-14 (warp-and-weft, **rejected** by D-065 clause 7/9): cross-level term manifest (term, owner level, status, bridge references) with undeclared collisions as findings.
- CAD-FR-19 (devbox-setup, proposed): four delivery-unit subtypes each with a home, delta, template, standard: **requirement** (`REQ`, `kind: functional|quality`, `serves`, `status`), **invariant** (`INV`, `predicate`, `severity`, `status: prose|formal|checked`, body heading `Statement`), **scenario** (`SC`, `covers` ≥1 requirement, `exercises` invariants, one Given/When/Then), **work stream** (`WS`, `implements` ≥1 requirement, `verifies`, `depends_on`, `agent`); homes `requirements/`, `invariants/`, `scenarios/`, `workstreams/` with dated layout; coverage derived by following links, hand-written coverage tables forbidden. D-065 Consequences: it "relies on the relations `evidences` and `tests`, which no longer exist; it will be answered by a decision of its own."
- CAD-FR-20 (devbox-setup, proposed): `.vault-root` may name a directory outside the repository, which is then `oikos` for that repo's links/anchors. (Note: D-032/D-061 dropped `.vault-root`/`.vault-profile`; D-065 lists "whether `oikos` may be a vault outside the code's repository" as awaiting its own answer.)
- CAD-FR-21 (apme, proposed): an inline link carries its claim as Wikilink display text.
- CAD-FR-22 (apme, proposed): a decision has "what was tried and did not work" and "the options" sections and no evidence-of-assent section.
- CAD-FR-23 (apme, proposed): an open question has a place for its options.
- CAD-FR-24 (apme, proposed): "Kadmos provides a template for a specification, with a structure Kadmos has chosen among the known ones [req42, arc42, Diátaxis named as candidates] and rubrics for each of its parts"; acceptance asks for "A standard [that] says how a specification stands to the delivery units and to the lifecycle of a normative specification".
- CAD-FR-25 (apme, proposed): an ADR is a kind apart from a decision.
- CAD-FR-26 (apme, proposed): roadmap templates (plan and part). CAD-FR-27 (apme, proposed): a work-slice template ("one piece of work that one session can take and finish"), with its relation to CAD-FR-19's work stream to be stated.
- CAD-FR-28 (apme, proposed): an authoring skill per templated kind. CAD-FR-29 (apme, proposed): eval instructions per kind.
- CAD-FR-30 (apme, proposed): for each frontmatter key, who sets it, from what, when it may change; observation: apme's `docs/names/glossary.md` has a `defined_in` key formed inconsistently.
- CAD-FR-31 (apme, proposed): "Kadmos states how an instance creates its own ontology of kinds, fields and relations, and how it changes that ontology afterwards", incl. "what happens to the notes of a kind when the kind changes or goes".
- CAD-FR-32 (daidalos, proposed): tell a code anchor left on a replaced note on purpose from one left by oversight (real case: tests still exercising superseded `INV-00017`, `SC-00014/15`).
- CAD-FR-33 (daidalos, proposed): where attachments a note shows are kept.
- CAD-FR-34 (devbox-setup, proposed, 2026-12-06): home/kind/format for agent working records (review-loop rounds, one note per round linked by `follows`; decision log of an autonomous run); interim layout `agent_artifacts/<yyyy>/<mm>/review-<slug>-r<N>.md` under `agent-artifact`; asks how a record relates to CAD-FR-19 units; must not become a conversation log (D-022).

### Inferences
- The two requests the owner singled out bracket the design space: CAD-FR-19 asks for atomic typed delivery units linked by frontmatter edges; CAD-FR-24 asks for a specification *structure*; `specification-subtype.md` says "a directory that is the specification". These are compatible (directory = spec, atomic notes inside) but nobody has decided it; the stated open point is precisely "lifecycle of the whole versus its parts".
- "Rework the requirement entity": the existing `external-feature-requirement` shape (Need / Requirement / Acceptance / Anchors) is what CAD-FR-19 proposes to generalise ("the requirement subtype generalises its shape"). `frontmatter-trim.md` already flags `requirement_id`, `from`, `to` as redundant, so a rework has prior owner-side intent behind it.
- Inferred from the requests of daidalos and apme and from illustrative link vectors, not from the descendants' vaults (`../Kadmos spec design/06_acceptance.md § 1.3`): descendants appear to have run ahead of kadmos — daidalos has `INV-`/`SC-` notes with supersession chains, apme has a `glossary.md` and `docs/concepts/…` notes, nomos has claim atoms and a versioned spec family. These are the "3–5 concrete cases" D-007 demands before synthesis; but their schemas are not in this repo.

### Gaps
- No decision answers CAD-FR-19, -24, -25, -27, -31, -34; no deliberation exists on them (the only deliberation is `DELIBERATION-001-agent-cross-review-carrier`).

## 4. What is in `vocabulary/` and what rules govern it

### Cited Findings
- `vocabulary/.vault-spec.txtpb` (27 lines, the only file in the directory): "Vocabulary terms, one atomic note per term (D-005, D-043). Not yet materialised: the directory holds only this declaration… No term note exists yet (pending adopt-vocabulary-directory); the declaration lets the first one validate without a schema edit." Kind `term`, `canonical_prefix: "TERM"`, `decimal_width: 3`, closed field set with the single field `bounded_context` (required, no pattern/membership).
- D-005 (accepted 2026-06-24, Russian): `vocabulary/` at the repo root for bounded-context dictionaries; "one file — one term (atomicity), or a folder per bounded context with term files inside"; term frontmatter `note-id`, `aliases: [TERM-NNNN-...]`, `subtype: term`, `bounded_context: <name>`, `language`; with bounded contexts, sub-directories `vocabulary/<context>/` — `decisions/2026/06/D-005-vocabulary-directory-adopted.md`.
- `roadmaps/kadmus-reframing/layer-1/adopt-vocabulary-directory.md` (`planned`, medium): migrate terms into atomic term notes; open questions: which bounded contexts ("possibly `vault-structure`, `frontmatter`, `lifecycle`, `automation`"), and "term-note format: definition only, or with usage examples, related terms? — per the 3–5 rule, do not norm in advance". Its definition of done refers to `~specs/03`, a MoC `vocabulary/VOCABULARY.md` and an in-repo validator — all since retired (D-020 index retirement; `standards/tooling-boundary.md`), so the item is partly obsolete as written.
- D-048 clause 5: "The `term` subtype keeps its name and fields and is declared in `vocabulary/…`, the home that D-005 names. No term note exists yet." — `decisions/2026/10/D-048-ontology-follows-one-home-per-subtype.md`. Its title uses "ontology"/"subtype vocabulary" for the set of note kinds.
- Terms across vaults: "The same word in two vaults is two terms in two bounded contexts, as the `term` subtype's `bounded_context` states. A link names the vault, so no registry of terms across vaults exists, and a word reused by two vaults is not a finding. A vault that holds that its term equals or differs from another vault's term writes a note of its own that links to the other term; nothing is copied." — `standards/kadmos-links.md` § Terms across vaults; D-065 clause 7.
- Rejected: CAD-FR-14 cross-level term registry (D-065 clause 9). Its roadmap item `roadmaps/cadmus-gather/wave-3/cross-level-term-registry.md` is still `status: planned` in frontmatter (contradiction with the rejection); it proposed a term manifest modelled on FPF F.17 `UnifiedTermRow` (GovernedValueRef, NameCardRef, SenseCellRefs, BridgeRefs, admissible/blocked use, edition), bridge notes for declared duality, and cites the live collision "invariant" (W&W structural law vs praetor domain note type) and "decision".
- `roadmaps/kadmus-reframing/layer-4/excalibrain-ontology.md` (`status: spike`, low): spike to use the ExcaliBrain Obsidian plugin as an ontology layer over meta-notes; open: plugin-specific frontmatter fields, whether it works for agents reading notes without UI. Not adopted. (A Katoptron report records an agent having flipped it to `dropped` without authority — `katoptron/2026/08/review-normalised-unrequested-scope-expansion/scope-expansion-report.md` line 60/76; the file at HEAD says `spike`.) `AGENTS.md` also forbids adding "the Obsidian application, a Node toolchain or a TypeScript layer".
- `roadmaps/kadmus-reframing/layer-1/adopt-entity-schemas.md` (planned, high) and `entity-schemas-bootstrap.md` (in-progress): per-subtype schemas derived from 3–5 existing notes; open question "How to connect with the `vocabulary/` dictionary? Possibly terms and schemas are linked both ways"; typed ids only for `decision`, `principle`, `term` at that time. Their mechanics (JSON schema, Python validator, `make schema`) were removed by `decisions/2026/08/D-021-…` and replaced by Lynkeus specs (D-051); the items remain as historical roadmap notes.
- `roadmaps/kadmus-reframing/layer-2/dissolve-specs.md` (planned, high): the hand-written chapter-spec genre (`~specs/`, 13 chapters) is dissolved and gets no successor directory: "truth lives in machine contracts…, atomic norm notes and templates"; chapter `07-domain-model-and-data-flow` → "living entities/contexts → TERM notes in vocabulary/ and schema subtypes"; chapter 03 tags → vocabulary. It is the origin of `standards/` and of the supersession lifecycle.
- Cyrillic is banned in `aliases` (entity ids such as `PRINCIPLE-001`, `D-005`, `INVARIANT-007` are Latin only) — `decisions/2026/06/D-006-cyrillic-aliases-banned.md`; all documents English only — `decisions/2026/07/D-013-documents-english-only.md`, `interaction/language-policy-english-only.md`.

### Inferences
- How a term is "defined, versioned, deprecated today": it is not. By the general rules a term note would (a) have an immutable body once landed, so a changed definition = a successor term note with a new `TERM-NNN` and new path, the old one buried (D-064, D-042); but (b) the `term` kind declares neither `status` nor `supersedes`/`superseded_by`, so the supersession implication in the root spec (which lists kinds explicitly and does not list `term`) does not apply to it — the kind's contract must be extended before the first redefinition.
- `bounded_context` is a free string, not an edge to a context note and not a closed vocabulary; nothing models a bounded context/domain as an entity. D-005 offers directories `vocabulary/<context>/` as the alternative carrier.
- Kadmos's stance on cross-context semantics is DDD-like and deliberately registry-free: same word in two contexts = two terms, relation between them = an explicit note linking both ("bridge" in the rejected proposal's words). That gives a sanctioned pattern for term-to-term relations (a linking note) but no schema for it.
- Two different things are called "ontology" in the repo: (1) the set of kinds/fields/relations of a vault (`.vault-spec.txtpb` comments, D-043, D-048, CAD-FR-31) and (2) a domain ontology over notes (ExcaliBrain spike). The owner's new request concerns (2) plus glossary; the pending "ontology work" in specs is (1).

### Gaps
- No file states what a term note's body contains (definition, examples, synonyms, related terms).
- FPF F.17 and W&W norms referenced by the term-registry item are outside this repository.

## 5. Mutation / retention / lifecycle rules for landed notes

### Cited Findings
- Immutability starts at first landing on the default branch; on the authoring branch the note changes freely — `standards/landed-note-lifecycle.md` § When a body becomes immutable.
- Exactly three things may change in a landed note: frontmatter (under its directory spec), location on a retention change, and link targets that follow a *moved* note (target only; text and every other byte stay) — `standards/landed-note-lifecycle.md` § What may change; D-062.
- "Every other change to a landed body, a correction of fact included, is a successor note… A body has no append-only section. An answer to an open question, a reply and a review are notes of their own" — `standards/landed-note-lifecycle.md` § Every other change; `decisions/2026/10/D-054-every-body-is-immutable.md`.
- Supersession procedure: successor written, links predecessor, does not reproduce its prose unless the predecessor is buried/archived; predecessor gets `status: superseded`, `superseded_by`, `retention: buried`, moves below `graveyard/`; successor names it in `supersedes`; burial happens in the same change that lands the successor — D-064; `standards/note-mutation-and-retention.md` § Retention states.
- Rejected explicitly: per-subtype mutation policy, in-place correction with a record, mutation under a version bump (CAD-FR-03). "A versioned family in a descendant is a chain of successor notes… a version bump is a new note, not an edited one… A descendant extends kadmos and cannot redefine this rule." — D-064 Decision and Consequences.
- Why burial is mandatory: a superseded note left among live neighbours "competes with its successor, pollutes the context and leads to decisions made on retired text"; "No live note, skill, template or instruction file asks a reader to read anything below `graveyard/` or `archive/`" — D-064 Rationale/Consequences.
- Mutation mode is a directory property (`immutable`, `append-only`, `mutable`), default `immutable`; kadmos's root grants no weaker mode; "A descendant that needs a weaker mode grants it in its own root specification, naming the mode and the subtree it covers" — `decisions/2026/10/D-040-mutation-mode-is-a-directory-property.md`; `standards/note-mutation-and-retention.md`. **Contradiction to note:** the descendant root spec's comment says "immutable, and no weaker mode is granted, so no directory of a descendant may declare one" (`distribution/vault_spec.txtpb` lines 114-115), and D-064 says a descendant "cannot redefine this rule"; the standard says a descendant may grant one in its own root.
- Retention: `retention` field `active|archived|buried` is authority, directory is its validated projection, orthogonal to `status` — `decisions/2026/09/D-028-retention-is-orthogonal-to-document-state.md`. Layout `archive/<yyyy>/<mm>/` / `graveyard/<yyyy>/<mm>/` (year/month of the day it entered the state), file name kept, former directory not mirrored, `retained_from` = former vault-relative path — `decisions/2026/10/D-041-retention-uses-a-dated-layout.md`; `.vault-spec.txtpb` `retention {}`.
- Transitions: active → archived or buried; archived → buried; return to active only from archived, to the path in `retained_from`; `buried` is terminal ("An idea that comes back is a new note") — `decisions/2026/10/D-046-...md`; graveyard holds only what will never be actual again — `decisions/2026/10/D-059-...md`.
- Identity and paths are permanent: `note_id` never changes; a note never leaves its live directory by deletion; a vacated path is never taken by another identity (checked over the whole history) — `decisions/2026/10/D-042-identity-and-paths-are-permanent.md`.
- A resolved open question is archived (not buried) with `resolved_by` — D-034; root spec implication.
- Retained parts of `archive/`/`graveyard/` may be evicted into external OCI artefacts, as a declared dependency whose inventory lists each `note_id` and `retained_from` — `decisions/2026/10/D-047-...md`, `D-055-...md`.
- One-time body edits need the operator's consent, per edit; two have happened — `standards/landed-note-lifecycle.md` § One-time exceptions.
- Changelog: one generated, immutable `changelog-entry` per change-set that changes a governed note, listing only Wikilinks under `Added`, `Edited`, `Archived`, `Buried`; no rationale or restatement; derivation is external tooling — `standards/changelog-imprint.md`. The older hand-written `standards/changelog.md` is `superseded`.
- An empty frontmatter value (`key:`) is an absent key; a written `""`, `[]`, `null` is a present value — `decisions/2026/10/D-058-...md`.
- Everything is v0: no version raises, compatibility shims, deprecation paths or extension-contract rules until the owner declares v1 — `decisions/2026/10/D-050-everything-is-v0-while-unpublished.md`; `AGENTS.md` § State of the project.
- The burial cost per round was the reason a "successor chain of landed review artefacts" lost in DELIBERATION-001 — `decisions/2026/10/D-035-deliberations-directory.md` Rationale; `deliberations/2026/10/DELIBERATION-001-agent-cross-review-carrier/OBJECTION-002-burial-per-round.md`.

**Documents that contradict the current rules (stale but live)**
- `standards/note-editing-rules.md` (`superseded`, still in `standards/`, lists append-only exceptions and `superseded_by: [[note-lifecycle]]`, itself buried at `graveyard/2026/11/note-lifecycle.md`).
- 11 decisions with `status: superseded` still lie in `decisions/` rather than `graveyard/` (D-004, D-008, D-016, D-018, D-019, D-021, D-023, D-024, D-025, D-026, D-027), as do 7 superseded standards and 2 superseded interaction notes — contrary to D-064's mandatory burial; presumably pre-D-041/D-064 debt ("Notes retained before D-041 was accepted keep their place" covers retained notes only).
- `standards/validation.md` and `standards/distribution.md` (both `active`) still describe `vault-tool`, `.vault-profile`, `.vault-root`, `distribution/manifest.json`, `cadmus.v1` — all removed by D-032/D-039/D-051/D-061. `standards/tooling-boundary.md` (active) still names `vault-tool`; `roadmaps/kadmos-system-move/06-write-the-successor-notes.md` (planned) lists it for a successor.
- `standards/deliberation.md` (active) says converged deliberations move to `archive/deliberations/` and refers to `.vault-schema.txtpb` and D-033 — pre-D-041/D-051/D-064 wording.
- `standards/agent-contributions.md` (active) still admits "an append-only event… when the subtype declares and validates that event", against D-054.
- `open_questions/2026/10/OQ-001…`, `OQ-002…`, `OQ-005…` bodies contain `## Answered so far`/`## Context` sections written under the old rule (kept as landed).

### Inferences
- "Evolves over time" under kadmos rules means: (1) atomic notes so that a change replaces one small note, not a document; (2) supersession chains (`supersedes`/`superseded_by`) as the version history; (3) the current state = the set of live (non-buried) notes; (4) history = `graveyard/` + changelog + Git. No "edition"/"valid_from" field exists; time is carried by `created`, the dated directory, and the changelog entry date.
- Burial cost scales with churn: every redefinition of a term or requirement costs a new id, a new file, a frontmatter edit and a move of the old file, plus a stale-link report for every referrer (today links in landed bodies are *not* repointed to the successor — D-062 clause 3; the owner's later ruling admits changing them, `../Kadmos spec design/00_owner_brief.md § 7`; the candidate rule is `../Kadmos spec design/05_revised_candidates.md § 2.2`). Under today's rule high-churn glossary/requirement notes accumulate `stale` links; CAD-FR-32 documents that this is already a pain point for invariants and scenarios in daidalos.
- Mutable state has exactly one sanctioned home: frontmatter. Status, links (`superseded_by`, `resolved_by`, edge lists) and retention can change without a successor. A design may therefore keep slow-changing prose in the body and fast-changing relations/status in frontmatter.
- A composite "specification" root note that enumerates its parts in its body would be frozen at landing; D-020 (no manual indexes) and D-057 (reachability) push toward derived views and frontmatter/backlink-based membership instead.

### Gaps
- No rule says what happens to notes of a kind when the kind's schema changes (asked by CAD-FR-31, unanswered).

## 6. Decisions and open questions that constrain a specification / glossary / ontology design

### Cited Findings (one-line gist each; path under `decisions/` unless noted)
- D-001 (accepted): kadmos is a template repository for project specs and docs used by humans and agents equally; deterministic machine validation is the priority; its content list includes "Vocabulary directory for bounded-context dictionaries".
- D-002 (accepted): frontmatter is the truth of what a note is, folder is routing — re-read by D-043: the directory's spec defines what a note may carry.
- D-003 (accepted): no numeric directory prefixes. `AGENTS.md`: never PARA; `Inbox/`, `Daily/`, `Projects/`, `Notes/`, `Ideas/`, `Work/`, `Dashboards/`… are forbidden.
- D-005 (accepted): § 4.
- D-006 (accepted): Latin only in `aliases` (D-006 limits only `aliases`).
- D-007 (accepted) + `interaction/three-to-five-rule.md` (active): no universal abstraction before 3–5 concrete use cases, synthesis only after; applied explicitly to frontmatter schema, lifecycle and validators.
- D-009 (accepted) + `interaction/principles/witness-discrepancy-before-repair.md` (active): pin a discrepancy as a visible finding before fixing it.
- D-010 (accepted, amended by D-020): the meta layer of root directories.
- D-012 (accepted): two-level typed id (`note_id` + handle in `aliases`); distributed schema with per-folder deltas.
- D-013 (accepted): documents English only (written artefacts British English per `AGENTS.md`).
- D-014 (accepted): frontmatter keys are proto identifiers (underscores); the identifier field is `note_id`, a bare `id` key is banned; descendants extend, never override.
- Gist given where the decision is used: D-020, D-044, D-051, D-056, D-061 (§ 1); D-057 (§ 2); D-048 (§ 4); D-028, D-034, D-050, D-058 (§ 5).
- D-022 (accepted): no session logs and no "hand-authored retelling of a session"; authority lives in decisions (CAD-FR-34 and D-035: "the moves are recorded, the conversation is not").
- D-031 (accepted): open question as typed subtype `OQ`; its append-only "Answered so far" clause is overridden by D-054.
- D-032 (accepted via D-061): kadmos ships through Pinax as two OCI artefacts — `kadmos` (a dependency whose notes a project may reference) and a template unpacked once into `docs/` or the repo root and then owned. Template handles are five-digit; migrating kadmos's own three-digit handles is planned (`roadmaps/identifiers/handle-width-migration.md`).
- D-035 (**status: proposed**; its directory, spec, standard and one deliberation exist): deliberations, positions, objections; introduced "ahead of the three to five cases… on the owner's direction".
- D-039 (**status: proposed**): validator is `lynkeus-kadmou` (Lynkeus); Obsidian companion is `ariadne-kadmou`.
- D-040, D-041, D-042, D-046, D-047, D-054, D-055, D-059, D-062, D-064 (accepted): see §5.
- D-043 (accepted): one home directory per kind; a directory declares the kinds it admits; multi-kind directories only until separated (today `deliberations/` holds 3 kinds, `interaction/` 2, `katoptron/` 2).
- D-051 residue: `proto/cadmus/v1/conformance.proto` remains and the link vectors use `cadmus.v1.ConformanceVectors` — `standards/kadmos-links.md` § Conformance vectors.
- D-052 (accepted): entry names permissive printable; a descendant may narrow. D-053 (accepted): `AGENTS.md`, `CLAUDE.md`, `PROJECT_AGENTS.md`, `README.md` and dot entries are a closed non-note population.
- D-060 (accepted): Obsidian `%%` comments are forbidden outside code but not checked.
- D-063 (accepted): kadmos moves into the monorepo `kadmos-system` with Lynkeus, the Obsidian plugins, proto definitions and integration tests; a project's own kadmos instance lives in its `docs/` and belongs to the project; Pinax carries read-only dependencies only (stages planned: `roadmaps/kadmos-system-move/01…06`).
- D-065 (accepted): § 2 (one link format, `oikos`, no slugs or relations on code links), § 4 (no cross-vault term registry); CAD-FR-19 to get its own decision.
- Buried, not in force: D-033 (→ D-064), D-045 (→ D-053), D-049 (→ D-051), D-036/037/038 (→ D-065) — under `graveyard/`.

**Open questions**
- OQ-001 `open_questions/2026/10/OQ-001-evidence-and-causality-for-records.md` (open): where the evidence behind a decision lives and how the chain observation → claim → decision → consequence is recorded. The owner directed that **no unified carrier is designed yet** (collect 3–5 cases first); interim rule: non-note artefacts go under `artifacts/` (outside the note population) with a commit-pinned locator; blocks CAD-FR-04, -05, -06. Its body still describes the removed slug form.
- OQ-002 `…/OQ-002-converged-deliberation-landing.md` (open): whether a converged deliberation lands without owner acceptance.
- OQ-005 (open): what Obsidian 1.12.7 treats as a heading and its text — bears on any kind with required level-two sections and on `#Heading` link targets.
- OQ-003, OQ-004 (resolved, `archive/2026/10/`): append-only granularity (moot); eviction vs deletion (→ D-055).

**Other standing constraints from instruction files**
- "A descendant extends what kadmos defines and does not redefine it" — `AGENTS.md`; `README.md`.
- Obsidian is ground truth for what a note may contain — `AGENTS.md` intro.
- Descendant instruction: "Do not create a task system, state snapshot, index note, Map of Content, `rule` note or additional content hierarchy unless this project defines and validates one" — `distribution/AGENTS.md`.
- Owner direction 2026-10-19: one package with every kind; a project extends a kind by a txtpb delta declared as `extends`; the schema language must be able to reserve names; after v1 every change is backward compatible or ships a migration; open: "How gather handles two descendants that added the same name with different meanings" — `roadmaps/distribution/kind-package-and-extensions.md` (planned).

### Inferences
- D-007: a universal spec or ontology model "ahead of cases" needs explicit owner direction (as D-035 had); the cases exist in descendants (daidalos, apme, nomos, devbox-setup), so a synthesis can cite them.
- D-043 forces one directory per new kind — or the composite precedent of `deliberations/` (several kinds beside a root note), the only existing model for "a directory that is the specification".
- D-022 + D-064: the why and how of a changed term or requirement is carried by decisions and successor notes, not by narrative history sections.

### Gaps
- D-035 and D-039 are `proposed` yet in force in specs and standards; the repository records no acceptance (`AGENTS.md` lists D-040–D-048 as accepted and is silent on both).

## 7. What kadmos explicitly does NOT do / defers

### Cited Findings
- "Kadmos contains no validator, materialiser, generator, installer, language toolchain, implementation tests, or CI wrapper… Missing executable checks are reported as implementation gaps, not prototyped here" — `README.md` § Tooling boundary; `standards/tooling-boundary.md`.
- CI runs only `actionlint` — `.github/workflows/ci.yml`; the build-check-publish of D-032 is not implemented at HEAD (`roadmaps/distribution/pinax-adoption.md`, planned).
- Lynkeus is external, unreleased, not pinned — `AGENTS.md`; D-061.
- Lynkeus, Pinax and ariadne-kadmou: § 2 "Dependencies"; the connectivity tool and the code-link check are planned — `roadmaps/tooling/ariadne-kadmou-connectivity-tool.md`, `roadmaps/tooling/lynkeus-resolves-and-checks-code-links.md`.
- "Machine validation proves structure and declared relationships, not the truth or quality of prose" — `standards/agent-contributions.md`. "A claim that cannot be checked deterministically remains prose or a separately labelled advisory"; cross-note prose similarity is a "future surface" with no hard gate — `standards/validation.md`.
- Listed gaps of the language: two-level kind (G-1); `null` against a required edge (G-13); a field kind that checks the kadmos-link grammar (`standards/kadmos-links.md`); for Katoptron, numbered elements and counts, parent headings, labelled fields, local links, non-empty bodies, path pattern (`katoptron/.vault-spec.txtpb` comment); cross-note rules of deliberations, "reported as implementation gaps until the validator checks them" (`standards/deliberation.md` § Validation).
- Not done, beyond § 6: no `init` command (`README.md`); no personal-life entities, Obsidian application layer or community-plugin list (`AGENTS.md`; `standards/distribution.md`); non-note artefacts ungoverned (`artifacts/` and `templates/` are `excluded_entries`; CAD-FR-06/-33 proposed).

### Inferences
- A spec, glossary or ontology feature has two halves: declarations that belong in kadmos (kind specs, standards, templates, skills) and checks requested from Lynkeus (typed edge targets, "a term used but not defined", derived coverage views). Derived views have no home in kadmos: hand-written ones are disfavoured (D-020), generated ones are tooling.

## 8. Gaps for the intended extension

### Cited Findings and Inferences (each gap: fact, then inference)

The inferences are research-stage; the design run's answers are `../Kadmos spec design/05_revised_candidates.md § 2` and `../Kadmos spec design/06_acceptance.md § 2`.

**(a) Atomic specification notes**
- Fact: § 1 (no specification kind, home, template, standard or skill; only Katoptron declares machine-checked `sections`; descendants receive 4 kinds), § 3 (CAD-FR-02, -10, -21, -24 proposed), § 4 (the chapter-spec genre was dissolved in kadmos itself).
- Inference: missing decisions — what the atom is (requirement, invariant, scenario, concept, rule); the composite root ("directory that is the specification") and its lifecycle against its parts; id width (3 in kadmos, 5 in the template); `type` value; link fields to `decision` and `open-question`; how a spec note differs from a `standard` and from a `decision`, which "records a change of rule, vocabulary, boundary, name or schema" (skill § Choose the record).

**(b) Glossary terms with definitions per domain / bounded context**
- Fact: § 4. D-006 constrains `aliases` only (`../Kadmos spec design/04_review_1_distinctions_and_facts.md § 1` E7), so it settles nothing about a label or synonym held in another field.
- Inference: missing — a context entity or closed vocabulary; a definition body contract (a stable `#Definition` heading would be linkable); status and supersession fields on `term`, and `term` in the root supersession implication; a rule for same word, different context inside *one* vault (the standard settles only the cross-vault case); a `defined_in`/`decided_by` link to decisions (apme's ad-hoc `defined_in`, CAD-FR-30).

**(c) Ontology (typed relations between concepts)**
- Fact: § 2 (edge fields with untyped targets; no relation vocabulary, relation-as-note or term-to-term field), § 4 (ExcaliBrain is an unadopted spike), § 3 (CAD-FR-31 and the residue of CAD-FR-05 unanswered).
- Inference: missing — concept-level relation fields (broader, narrower, part-of, related, contrasts-with: all names would be new); typed `target_kinds`; inverse declarations (only `supersedes`↔`superseded_by` uses `inverse`); a rule for who edits the reverse end (CAD-FR-30 asks to declare derived keys).

**(d) Temporal evolution of terms and requirements**
- Fact: § 5 — no validity interval, edition field or in-place versioning (D-064, D-050). Kadmos today does not repoint links in landed bodies and reports `stale` (D-062); the owner's later ruling admits changing them (`../Kadmos spec design/00_owner_brief.md § 7`), candidate rule `../Kadmos spec design/05_revised_candidates.md § 2.2`. The intentional-stale case is unresolved (CAD-FR-32); `term` and `external-feature-requirement` lack `superseded_by`.
- Inference: missing — reading "the definition as of date X" without tooling; a low-cost path for small corrections (each costs a new id and a burial); a lifecycle status vocabulary for a requirement or term (on file: CAD-FR-02's six states; CAD-FR-19's `prose|formal|checked`); which facts go to frontmatter (mutable) and which to the body (frozen).

**(e) Multi-domain projects**
- Fact: one vault per repository, others only as read-only Pinax dependencies (§ 2); inside a vault a domain is a `bounded_context` value or a `vocabulary/<context>/` sub-directory (§ 4); D-043's one home per kind conflicts with "one directory per domain containing all kinds" unless each domain is a separate vault or the composite-directory pattern is used; a vault outside the repo is unanswered (CAD-FR-20); the Pinax manifest format is undeclared.
- Inference: missing — the choice among domain = `bounded_context` value, domain = sub-tree under each kind's home, domain = separate vault linked by `kadmos://`; a context map; a rule for shared-kernel terms.

### Gaps
- Not read: how apme (`docs/names/glossary.md`, `docs/concepts/…`), daidalos (`INV-`, `SC-`, `WS-` notes) and nomos (claim atoms, spec family) modelled these; they are the cases a synthesis would rest on.
- Not read: what `vault.v0`/Lynkeus can state beyond what kadmos's own spec files exercise (typed edge targets, reserved names, `extends`; sections for arbitrary kinds are available per step 12c).

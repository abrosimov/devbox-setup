# Requirements/specifications as small, identified, linked text items under version control — data models and lifecycle (state: December 2026)

Kind: research finding; nothing here is a decision. It answers "how do plain-text requirement tools model an item, its links, its change over time, its checks and its code anchors" for whoever implements the chosen option or checks a claim about such a tool. Shortened; the fuller text is `git show 6800482:"research_notes/Спецификация и онтология в Kadmos/requirements_as_linked_notes.md"`.

Evidence: a finding marked "(search excerpt)" rests on a search-result excerpt because the primary page could not be fetched; an unmarked finding was read at the link it gives. Network limits: `../../reports/Спецификация и онтология в Kadmos.md § 8` "Что не удалось проверить".

## 1. Plain-text requirements tools: schemas, ids, link semantics

### Cited Findings

**Doorstop** (YAML or Markdown file per item, document tree)
- Item attributes: `active` (only active items are published; inactive items are excluded from validation), `derived` (no parent link expected), `normative`, `level` (presentation order; a non-normative item whose level ends in `.0` is a heading), `header`, `text` (Markdown body), `ref` (deprecated single file/keyword reference), `references` (array of `path`, `type`, optional `keyword`), `links` (list of parent UIDs, each with a fingerprint), `reviewed` (item fingerprint at last review, `null` if never reviewed), plus arbitrary extended attributes — [Doorstop item reference](https://raw.githubusercontent.com/doorstop-dev/doorstop/develop/docs/reference/item.md)
- Link storage is `- REQ001: <base64 sha256>`; "If the link has not yet been reviewed, the fingerprint is set to null or omitted"; "The link fingerprint is used by Doorstop to detect when a parent item is changed" — [Doorstop item reference](https://raw.githubusercontent.com/doorstop-dev/doorstop/develop/docs/reference/item.md)
- Fingerprint = SHA256 in URL-safe Base64 over the item's UID, `text`, `ref`, `references` and the UIDs in `links`; excluded are `active`, `derived`, `normative`, `level`, `header` and the link fingerprints. Extended attributes join the fingerprint only if listed under `attributes.reviewed` in `.doorstop.yml`, and the order of that list changes the hash — [Doorstop item reference](https://raw.githubusercontent.com/doorstop-dev/doorstop/develop/docs/reference/item.md)
- Document settings in `.doorstop.yml`: `prefix` (read-only after creation), `sep` (default empty), `digits` (default 3), `parent` (parent document prefix), `itemformat` (`yaml` or `markdown`); `attributes.defaults` and `attributes.reviewed` — [Doorstop document reference](https://raw.githubusercontent.com/doorstop-dev/doorstop/develop/docs/reference/document.md)

**StrictDoc** (`.sdoc` text grammar)
- Reserved requirement fields: MID, UID, LEVEL, STATUS, TAGS, TITLE, STATEMENT, RATIONALE, COMMENT (repeatable), RELATIONS (must be last). Every node needs at least STATEMENT or TITLE. UID has no enforced format and is optional. STATUS only feeds the project statistics screen — [StrictDoc user guide source](https://raw.githubusercontent.com/strictdoc-project/strictdoc/main/docs/strictdoc_01_user_guide.sdoc)
- MID ("machine identifier", enabled per document with `ENABLE_MID: True`) is separate from the human UID and exists so the diff/changelog can match nodes across moves and renames — [StrictDoc user guide source](https://raw.githubusercontent.com/strictdoc-project/strictdoc/main/docs/strictdoc_01_user_guide.sdoc)
- Relation types: `Parent`, `Child`, `File`; the default grammar registers only Parent and File. A relation may carry a `ROLE` (e.g. `Refines`); `REVERSE_ROLE` is declared only in the grammar and names the opposite direction. The guide recommends Parent relations for most projects and Child only for cases such as compliance matrices — [StrictDoc user guide source](https://raw.githubusercontent.com/strictdoc-project/strictdoc/main/docs/strictdoc_01_user_guide.sdoc)

**OpenFastTrace (OFT)** (items embedded in Markdown/RST; release 4.12.1 seen in the repository)
- ID grammar: `requirement-id = artifact-type "~" name revision-separator revision`; `artifact-type = 1*ALPHA`; revision is `1*DIGIT`; the separator may be `~` or `#` (so Markdown does not render two tildes as strikethrough) — [OFT design spec](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/spec/design.md)
- Item fields named in the design: Title, Status, Description, Rationale, Comment, plus `Covers:`, `Depends:`, `Needs:` (list of artifact types that must cover this item) and `Tags:` — [OFT design spec](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/spec/design.md)
- Outgoing link statuses: Covers; Outdated (target has a higher revision); Predated (target has a lower revision); Ambiguous (target has duplicates); Orphaned (no matching requester); Unwanted (artifact type not asked for). Incoming: Covered shallow, Covered unwanted, Covered predated, Covered outdated — [OFT design spec](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/spec/design.md)
- Deep coverage: an item is "covered deeply" if it and all items it needs coverage from are covered recursively. Defect rule: `has duplicates or (not rejected and (any outgoing coverage link has a different status than "Covers" or not covered deeply))`. Link cycles are detected. Rejected items are exempt — [OFT design spec](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/spec/design.md)
- A real failure mode: the Markdown importer silently dropped all requirements after a fenced code block following a heading, which surfaced only as orphaned coverage tags (search excerpt) — [OFT issue 582](https://github.com/itsallcode/openfasttrace/issues/582); version — [OFT PR 658](https://github.com/itsallcode/openfasttrace/pull/658)

**TRLC + LOBSTER (BMW)**
- TRLC separates schema (`.rsl`: `type Requirement { description String  critical Boolean }`, `extends`, `optional`, defaults, `freeze critical = true` in a subtype) from data (`.trlc`: `Requirement shape { description = "..." }`); built-in types Boolean, Integer, Decimal, String, Markup_String; files start with `package X` — [TRLC basic tutorial](https://raw.githubusercontent.com/bmw-software-engineering/trlc/main/documentation/TUTORIAL-BASIC.md)
- Validation is user-written `checks` blocks with severities `warning` (exit 0), `error` (exit 1), `fatal` (stops checking that record); expressions use `implies`, `forall`, `len`, `startswith`, `endswith`, `matches`; checks can follow record references (`next.value > value`), and a static analyser flags possible null dereferences — [TRLC checks tutorial](https://raw.githubusercontent.com/bmw-software-engineering/trlc/main/documentation/TUTORIAL-CHECKS.md)
- LOBSTER normalises every source into a common `.lobster` interchange file, then applies a tracing policy. Level kinds: `requirements`, `implementation`, `activity` (tests, proofs, argumentation). `trace-to:` says which level a level's items must link to; `requires:` is a list of AND-groups of OR-alternatives, e.g. `- ["Code"]` and `- ["Unit Test", "Formal Proof"]` — [LOBSTER config files](https://raw.githubusercontent.com/bmw-software-engineering/lobster/main/documentation/config_files.md)
- Item statuses in the report: OK, Missing, Partial, Justified ("A traceability expectation is not fulfilled, but a justification has been provided"), Warning — [LOBSTER user manual](https://raw.githubusercontent.com/bmw-software-engineering/lobster/main/documentation/user-manual.md)

**Sphinx-Needs** (docs for 8.5.0 seen in search)
- Link types are configured per type with `incoming`/`outgoing` labels and flags `copy` and `allow_dead_links`; 7.0 renamed `needs_extra_options` → `needs_fields` and `needs_extra_links` → `needs_links` (search excerpt) — [Sphinx-Needs 7.0 changelog](https://sphinx-needs.readthedocs.io/en/7.0.0/changelog.html)
- A JSON-Schema-based validation (`needs_schema_definitions`, `needs_schema_definitions_from_json`) is described as the intended replacement for the legacy `needs_constraints` and `needs_warnings`; a link type can carry its own schema (e.g. `maxItems = 1`); `network` validates outgoing links and `network_back` validates incoming links, which is how link coverage is expressed (search excerpt) — [Sphinx-Needs schema validation](https://sphinx-needs.readthedocs.io/en/8.5.0/schema/index.html)

### Inferences
- Proven minimal item schema: id, kind, title, statement, rationale, status, tags, outgoing links. Everything else (level, header, style) is presentation.
- Two id layers appear independently in StrictDoc (MID vs UID) and Dendron (`id` vs title/path): a never-changing machine id plus a readable label. For immutable notes a single typed id is enough, since nothing gets renamed — an inference the research contests: `../../reports/Спецификация и онтология в Kadmos.md § 5` sets it against the finding that no key is shared by a chain of successors.
- Links are stored once, on the dependent item, pointing "up". StrictDoc explicitly discourages the opposite direction. This matches "code anchor points at note" and "new note points at the note it supersedes".
- LOBSTER's `requires` (AND of ORs over levels) and OFT's `Needs:` are the two working models for "what must cover this item": policy per level versus declaration per item. Per-item `Needs` suits a vault where a requirement may legitimately need no test.
- Doorstop's exclusion of presentation attributes from the fingerprint is the lesson for any content hash: hash only the normative fields.

### Gaps
- Doorstop behaviours not on the fetched pages and unverified here: the term "suspect link" and the commands `doorstop review` / `doorstop clear`; the single-root document tree rule.
- OFT: status enum (approved/proposed/draft/rejected) is used by the design spec but its full definition was not on the fetched pages; standard artifact type names `feat`, `req`, `dsn`, `impl`, `utest`, `itest` are convention, only `feat/req/dsn/impl/doc/arch/itest` were seen in examples.

## 2. Interchange and modelling standards: which relation types recur

### Cited Findings
- OSLC RM vocabulary classes: Requirement ("Statement of need") and RequirementCollection. Properties (each with an inverse where listed): `elaboratedBy`/`elaborates` (object adds detail, e.g. a model element), `specifiedBy`/`specifies` (object clarifies further), `affectedBy` (e.g. a defect affects a requirement), `trackedBy` (e.g. a change request governs the requirement's change), `implementedBy`, `validatedBy` (e.g. a test plan), `satisfiedBy`/`satisfies` ("a user requirement is satisfied by a system requirement"), `decomposedBy`/`decomposes`, `constrainedBy`/`constrains` (e.g. a safety requirement limits a functional one), `uses` (collection uses requirement) — [OSLC RM vocabulary (Turtle)](https://raw.githubusercontent.com/oslc-op/oslc-specs/master/specs/rm/requirements-management-vocab.ttl)
- SysML v1: `deriveReqt` (a kind of Trace relating a derived requirement to its source), `satisfy` (element satisfies requirement), `verify` (element, typically a test case, verifies requirement), `refine`, `trace` (general purpose), `copy` (master/slave read-only copy), and namespace containment for nesting (search excerpt) — [PTC SysML derive relationship](https://support.ptc.com/help/modeler/r10.1/en/Modeler/sysml/SysML_Derive_relationship.html); [Requirement diagram](https://en.wikipedia.org/wiki/Requirement_diagram)
- SysML v2: a requirement definition is a specialised constraint definition with text, a `subject`, actors and stakeholders as parameters, and `assume constraint` / `require constraint` members; the requirement holds when its assumptions hold. `satisfy` asserts that a subject meets the requirement; a verification case has the requirement as its objective and yields a verdict. Stakeholders, concerns and viewpoints follow ISO 42010 (search excerpt, vendor and secondary sources) — [PTC SysML v2 requirements](https://support.ptc.com/help/modeler/r10.3/en/Modeler/sysml2/requirements.html); [SysML v2 cheatsheet, No Magic docs](https://docs.nomagic.com/SYSML2P/files/2026x/272740940/272740957/1/1764162723088/2025-10+SysMLv2+Cheatsheet.pdf); [Towards Formalising Stakeholder Context using SysML v2](https://arxiv.org/pdf/2604.19390)
- ReqIF: SpecObject (one requirement, with attribute values) typed by a SpecObjectType (the attribute list); SpecRelation (link between two SpecObjects) typed by a SpecRelationType that can itself carry attributes; Specification holds a tree of SpecHierarchy nodes, each referring to exactly one SpecObject, so one object can sit in several hierarchies; datatypes Integer, Real, Boolean, Date, String, Enumeration, XHTML (search excerpt) — [Requirements Interchange Format](https://en.wikipedia.org/wiki/Requirements_Interchange_Format); [Eclipse RMF tutorial](https://eclipse.googlesource.com/rmf/org.eclipse.rmf.documentation/+/0fdeb2eb686afd1d9cf132036ddb5be5dac01892/org.eclipse.rmf.documentation/rmf-latex/tutorial.tex); [What is ReqIF](https://microtool.de/en/knowledge-base/what-is-reqif)
- DO-178C requires bidirectional traces: system ↔ high-level requirements, high-level ↔ low-level, low-level ↔ source code, and requirements ↔ test cases; code tracing to no requirement is treated as extraneous; trace data is a named lifecycle output (search excerpt, vendor source) — [Parasoft DO-178C traceability](https://www.parasoft.com/learning-center/do-178c/requirements-traceability/)

### Inferences
- Minimal recurring relation set, with the name each standard uses:

| Meaning | OSLC RM | SysML | Plain-text tools |
|---|---|---|---|
| part of / breaks down | decomposes | containment | Doorstop parent, StrictDoc Parent |
| more detailed restatement | elaborates, specifies | deriveReqt, refine | OFT Covers, StrictDoc role Refines |
| design/code realises it | implementedBy, satisfiedBy | satisfy | OFT impl→dsn, File relation |
| evidence it holds | validatedBy | verify | OFT utest/itest, LOBSTER activity |
| limits another item | constrainedBy | (v2) assume/require constraint | — |
| change is governed by | trackedBy, affectedBy | — | supersedes in ADRs |

- ReqIF's separation of the item (SpecObject) from its position in a document (SpecHierarchy) is the standard precedent for "notes are flat, index notes/MOCs are views".
- SysML v2's assumed constraint is the modelling-standard counterpart of an "assumption" note linked to a requirement: the requirement is conditional on it.

### Gaps
- OSLC property comments are paraphrased beyond the first clause because the fetch tool shortened long quotations.

## 3. Decision records and their links to requirements, questions, assumptions, risks

### Cited Findings
- Nygard's 2011 format has title, status, context, decision, consequences; status is proposed, accepted, later deprecated or superseded with a reference to the replacement (search excerpt via secondary summaries) — [arc42 FAQ C-9-3](https://faq.arc42.org/questions/C-9-3/); [Fowler, Architecture Decision Record](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html)
- Fowler: once accepted an ADR "should never be reopened or changed - instead it should be superseded", with a link to the superseding ADR (search excerpt) — [Fowler, Architecture Decision Record](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html)
- MADR template: optional YAML front matter `status` (proposed, rejected, accepted, deprecated, superseded by another ADR), `date` (last updated), `decision-makers`, `consulted`, `informed`; sections Context and Problem Statement, Decision Drivers (optional), Considered Options, Decision Outcome, Consequences (optional), Confirmation (optional: how compliance is verified, e.g. review, fitness function, architecture test), Pros and Cons of the Options (optional), More Information (optional: revisit criteria, links) — [MADR template](https://raw.githubusercontent.com/adr/madr/develop/template/adr-template.md)
- Y-statement: "In the context of <use case/user story u>, facing <concern c> we decided for <option o> to achieve <quality q>, accepting <downside d>" — one sentence carrying context, requirement, outcome and consequence; lineage from Fairbanks's Architecture Haikus (search excerpt) — [DPR Y-form ADR](https://socadk.github.io/design-practice-repository/artifact-templates/DPR-ArchitecturalDecisionRecordYForm); [Zimmermann, Architectural Decisions — The Making Of](https://www.ozimmer.ch/practices/2020/04/27/ArchitectureDecisionMaking.html)
- AWS guidance: a rejected ADR keeps its reason "to prevent future discussions on the same topic" (search excerpt) — [AWS ADR process](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html)
- Volere shell fields, `Conflicts` among them: `req42_and_requirements_templates.md § 2`. OpenSpec's per-change `design.md`: `req42_and_requirements_templates.md § 6`.

### Inferences
- Proven decision-record statuses: proposed, accepted, rejected, deprecated, superseded (by X). "Rejected" is worth keeping as a terminal state with a reason; it is the cheapest defence against re-litigating.
- MADR's `Confirmation` section is the decision-side equivalent of a requirement's verification link; in a typed vault it can be a link to an invariant or test note.
- Volere's explicit `Conflicts` field is the only mainstream precedent found for a first-class "conflicts with" relation between requirements.
- Established practice gives open questions no formal type: MADR phrases the problem statement as a question, so an answered open question naturally becomes the context of a decision note (OQ → answered by → D).

### Gaps
- No evidence found of any ADR tool that validates decision → requirement links.

## 4. Atomic-note methods applied to engineering knowledge

### Cited Findings
- zettelkasten.de: atomicity is "a processing direction ... aiming for one knowledge building block per note. It is not a rigid law, but a guiding compass" (search excerpt) — [The Principle of Atomicity](https://zettelkasten.de/atomicity/)
- Matuschak: evergreen notes should be atomic, concept-oriented (not organised by source or project) and densely linked; over-fragmenting weakens the link network; "Evergreen note titles are like APIs" (search excerpt) — [Evergreen notes should be atomic](https://notes.andymatuschak.org/zNUaiGAXp21eorsER1Jm9yU); [Evergreen notes should be concept-oriented](https://notes.andymatuschak.org/z2hQEhqWkdRLL9JUwfawZZx); [Evergreen notes](https://notes.andymatuschak.org/z4SDCZQeRo4xFEQ8H4qrSqd68ucpgE6LU155C)
- Breadcrumbs builds a directed typed graph from frontmatter properties, inline `field:: [[note]]`, tags and lists; it derives implied edges (A up B ⇒ B down A) and user-defined transitive rules such as `[parent, parent] -> grandparent`; each edge records `field`, `explicit`, `source`, `implied_kind`, `round` (search excerpt) — [Breadcrumbs docs: typed links](https://publish.obsidian.md/breadcrumbs-docs/Explicit+Edge+Builders/Typed+Links); [transitive implied relations](https://publish.obsidian.md/breadcrumbs-docs/Implied+Edge+Builders/Transitive+Implied+Relations)
- Obsidian Bases reads note properties from YAML frontmatter only, plus file properties (`file.links`, `file.backlinks`) and formulas; a request to read body/inline properties is open (search excerpt) — [Obsidian Bases syntax](https://obsidian.md/help/bases/syntax); [forum request](https://forum.obsidian.md/t/allow-bases-to-see-properties-generated-by-plugins/108079.md)
- Obsidian Properties does not support nested YAML (search excerpt, secondary) — [frontmatter schemas for extraction](https://laoujin.github.io/Atlas/research/2026-04-30-upgrading-a-personal-obsidian-workflow-in-2026/frontmatter-tagging-schemas-for-extraction/)

### Inferences
- Typed links belong in flat frontmatter keys, one key per relation type with a list of wikilinks or ids (`refines: [REQ-00012]`). Nested YAML and inline fields each lose at least one consumer.
- Breadcrumbs' explicit/implied distinction is the PKM precedent for "store one direction, derive the reverse and the transitive closure".
- Index notes: the tools in section 1 generate all tables and matrices, while Zettelkasten structure notes are hand-curated. For a spec vault the generated form is the proven one for anything that can be computed from links; hand-written structure notes are justified only for narrative ordering.

### Gaps
- No documented Obsidian-based requirements-management setup with validation was found.

## 5. Change over time: versions, suspect links, state machines, deltas, supersession

### Cited Findings
- Doorstop: a link stores the parent's fingerprint as of the child's last review; a mismatch signals that the parent changed. `reviewed` stores the item's own fingerprint at last review — [Doorstop item reference](https://raw.githubusercontent.com/doorstop-dev/doorstop/develop/docs/reference/item.md)
- OFT: revision is part of the id; a link to a higher revision is Outdated, to a lower one Predated; either makes the item a defect unless it is rejected — [OFT design spec](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/spec/design.md)
- DOORS Next marks links suspect when a ReqIF re-import detects partner changes; from 7.0.x "Link Validity" is described as an expansion of suspect links for propagating changes through a graph (search excerpt) — [Sodius Willert on DOORS Next](https://www.sodiuswillert.com/en/ibm-elm/doors-next); [jazz.net forum](https://jazz.net/forum/questions/277872/suspect-links-for-doors-7)
- OpenSpec delta specs: `## ADDED Requirements` (appended on archive), `## MODIFIED Requirements` (replaces the requirement of the same name; may note "(Previously: 30 minutes)"), `## REMOVED Requirements` (deleted; reason in parentheses; removing the last requirement retires the capability only with `retire_capabilities: true`). On archive the deltas are applied to `openspec/specs/` and the change folder moves to `changes/archive/YYYY-MM-DD-name/` with all artifacts kept — [OpenSpec concepts](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md); [OpenSpec README](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/README.md)
- OpenSpec requirement identity is the heading text (`### Requirement: <name>`), with `#### Scenario:` blocks in GIVEN/WHEN/THEN and RFC 2119 keywords — [OpenSpec concepts](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md)
- Status enums seen: OFT approved/proposed/draft/rejected (rejected exempt from defect rule) — [OFT design spec](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/spec/design.md); MADR proposed/rejected/accepted/deprecated/superseded — [MADR template](https://raw.githubusercontent.com/adr/madr/develop/template/adr-template.md); GitLab open/archived(closed) with a separate computed Satisfied — [GitLab requirements docs](https://docs.gitlab.com/user/project/requirements)
- Gotel & Finkelstein (ICRE 1994, pp. 94–101), based on empirical studies with over 100 practitioners, split the problem into pre-requirements-specification and post-requirements-specification traceability — [UCL Discovery record](https://discovery.ucl.ac.uk/749/); a secondary summary reports their conclusion that most problems attributed to poor traceability stem from inadequate pre-RS traceability, i.e. not tracing requirements back to their origin (unverified against the paper) — [secondary summary](https://unpkg.com/aiwg@2026.2.11/docs/references/REF-011-requirements-traceability.md)
- Mäder & Egyed (Empirical Software Engineering 20(2):413–441, 2015): controlled experiment, 71 subjects, real maintenance tasks; with traceability subjects were about 24% faster and produced about 50% more correct solutions (search excerpt of the abstract) — [GI digital library record](https://dl.gi.de/items/690677a5-bbad-45af-8843-2380ea5ee92f/full); [DBLP](https://dblp.uni-trier.de/rec/journals/ese/MaderE15.html)
- Cleland-Huang, Gotel, Hayes, Mäder, Zisman, "Software Traceability: Trends and Future Directions" (FOSE 2014, pp. 55–69) organises open problems around stakeholder needs, strategizing, link creation, maintenance, integrity, querying and visualisation (search excerpt) — [DOI 10.1145/2593882.2593891](https://www.doi.org/10.1145/2593882.2593891); [Grand Challenges of Traceability: The Next Ten Years](https://arxiv.org/pdf/1710.03129)
- Trace Link Evolver work: links "degrade over time as the system continually evolves"; applied across 27 releases of Apache Cassandra, evolved links were significantly more accurate than IR-only regeneration (search excerpt) — [Empirical Software Engineering, s10664-017-9561-x](https://link.springer.com/10.1007/s10664-017-9561-x)
- ReqToCode (arXiv 2603.13999, March 2026) argues that degradation happens because links are metadata that can silently fall out of sync, and proposes embedding requirement identities in the type system so traceability is compile-time verifiable (search excerpt) — [ReqToCode](https://arxiv.org/pdf/2603.13999)
- Deploying live traceability commercially is hindered by missing data, need for domain knowledge, poor dataset quality and engineers expecting immediate results (search excerpt) — [Understanding the Challenges of Deploying Live-Traceability Solutions](https://arxiv.org/abs/2306.10972v1)
- A study of 9.6 million links in source-code comments examined their decay; over 80% of repositories contained at least one such link (search excerpt) — [9.6 Million Links in Source Code Comments](https://arxiv.org/pdf/1901.07440)

### Inferences
- With immutable notes, "revision" collapses into identity: a changed requirement is a new id with `supersedes: REQ-old`. Then OFT's Outdated status = "link target has a successor", and no fingerprints are needed. Doorstop-style fingerprints are needed only if merged notes can still be edited.
- Supersession creates the reciprocal-edit problem ADR tools have (old record gets "superseded by"). Storing only `supersedes` on the new note and deriving "superseded by" keeps old notes byte-identical. This collides with kadmos D-064, which writes `status: superseded` and `superseded_by` into the predecessor's frontmatter and moves the note to `graveyard/` (`kadmos_entity_model.md § 5`; `../../reports/Спецификация и онтология в Kadmos.md § 5`).
- OpenSpec's name-as-identity means a rename is a remove plus add and history is lost unless a rename operation exists; typed numeric ids avoid this.
- Status should separate what a human asserts (proposed/accepted/rejected/superseded) from what is computed (covered, verified, satisfied). GitLab and OFT both compute the second kind; storing "implemented" or "verified" by hand is the stale-coverage pitfall.
- Documented pitfalls to design against: silent link decay; ids embedded in mutable text; silent parser drops that show only as orphans (OFT issue 582); generic `trace` links; reverse links stored by hand; presentation fields in hashes; float-like ids or levels in YAML.

### Gaps
- No primary sources retrieved for DOORS classic baselines, Polarion revisions, or Jama baselines; the claim that baselines are immutable snapshots is unverified here.
- Nothing found on bitemporal ("valid from / recorded at") modelling of requirement statements or on event-sourced specification logs in any requirements tool; this appears to be unoccupied ground, but absence of search hits is weak evidence.
- "When Traceability Goes Awry: an Industrial Experience Report" (arXiv 2206.04462) surfaced but its findings were not read.
- No quantified cost figures for manual trace maintenance were retrieved. The FOSE 2014 grand-challenge goal list was not confirmed verbatim.
- The complete lifecycle draft → proposed → approved → implemented → verified → deprecated is common in commercial tools from memory, but no primary source was retrieved for it.

## 6. Coverage, derived views, checks, and LLM-assisted traceability

### Cited Findings
- OFT computes per-item shallow/deep coverage, duplicates, cycles and transitive defects from `Covers`/`Needs` — [OFT design spec](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/spec/design.md)
- LOBSTER evaluates a declarative policy over extracted items and allows an explicit justification in place of a missing link (status Justified) — [LOBSTER user manual](https://raw.githubusercontent.com/bmw-software-engineering/lobster/main/documentation/user-manual.md); [config files](https://raw.githubusercontent.com/bmw-software-engineering/lobster/main/documentation/config_files.md)
- Sphinx-Needs schema validation checks fields and link networks declaratively, including incoming-link requirements via `network_back`, and per-link cardinality (search excerpt) — [Sphinx-Needs schema validation](https://sphinx-needs.readthedocs.io/en/8.5.0/schema/index.html)
- TRLC expresses "definition of ready" rules as checks, e.g. `functional implies integrity != null, error "a functional requirement requires an integrity"` — [TRLC checks tutorial](https://raw.githubusercontent.com/bmw-software-engineering/trlc/main/documentation/TUTORIAL-CHECKS.md)
- StrictDoc offers a query language over nodes (`node.is_requirement`, `"text" in node["FIELD"]`) for filtered views — [StrictDoc user guide source](https://raw.githubusercontent.com/strictdoc-project/strictdoc/main/docs/strictdoc_01_user_guide.sdoc)
- LLM documentation-to-code link recovery: best model reached F1 79.4% and 80.4% on two open-source datasets (Crawl4AI, Unity Catalog) (search excerpt) — [arXiv 2506.16440](https://arxiv.org/abs/2506.16440v1)
- LiSSA (KIT) combines embedding retrieval with LLM classification for generic link recovery; a later paper notes it was evaluated on five small handcrafted systems (search excerpt) — [LiSSA, KIT](https://publikationen.bibliothek.kit.edu/1000179816/164563088); [arXiv 2606.11834](https://arxiv.org/pdf/2606.11834)
- TraceLLM separates trace link completion from trace link expansion (links for new artifacts) (search excerpt) — [arXiv 2602.01253](https://arxiv.org/html/2602.01253)
- Requirement quality affects automated recovery in both directions: some properties classed as defects in RE literature help recovery, others hinder it (search excerpt) — [How Requirements Quality Makes (or Breaks) Traceability Link Recovery](https://arxiv.org/pdf/2606.11834)
- A November 2026 preprint compares single-agent and multi-agent LLM approaches for requirement-to-code traceability against retrieval baselines; results not retrieved — [arXiv 2611.09162](https://arxiv.org/pdf/2611.09162)
- The vocabulary gap between natural-language requirements and code is named as the core difficulty of requirement-to-code recovery (search excerpt) — [arXiv 2509.20149](https://arxiv.org/pdf/2509.20149)

### Inferences
- The check set that every tool implements, and a vault validator should too (input to the `vault_auditor` of `../Kadmos spec design/05_revised_candidates.md § 2.7`): unique ids; link target exists; link type allowed between these two kinds; no cycles in hierarchy-type links; each item of kind K has the coverage its kind or its own `needs` demands; link to a superseded item flagged; code anchor points at an existing, non-superseded id.
- LOBSTER's Justified status is the practical answer to over-linking pressure: allow a recorded waiver instead of forcing a meaningless link.
- Given ~80% F1 for recovery, LLM-inferred links are not a substitute for explicit ones; the evidence supports having agents write explicit links at creation time and using a deterministic validator, with LLM recovery only as a suggestion pass.

### Gaps
- No empirical evidence found (2023–2026) on LLM agents maintaining a requirement graph across evolution; this is a real gap in the literature as far as this search reached.
- arXiv was unreachable, so no abstract or number above was checked against the paper itself.

## 7. Code-to-spec anchors

### Cited Findings
- OFT full tag: `[ <covering-type> -> <item-id>[, <item-id>...] ]`, e.g. `// [impl->dsn~validate-authentication-request~1]`; the code side gets a generated id unless given as `[impl~name~rev -> ...]`; `>> utest, itest` appended makes the code tag itself demand further coverage. Spaces optional — [OFT input format support](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/user_guide/reference/input_format_support.md); [OFT design spec](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/spec/design.md)
- OFT short tag `[[name:revision]]` needs per-path configuration of the tag's artifact type, the covered type and a name prefix — [OFT design spec](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/spec/design.md)
- OFT scans about 30 languages by file extension with one generic tag importer; in Markdown only a standalone HTML comment `<!-- [doc->req~user-guide~1] -->` is recognised — [OFT input format support](https://raw.githubusercontent.com/itsallcode/openfasttrace/main/doc/user_guide/reference/input_format_support.md)
- StrictDoc: `@relation(REQ-1, scope=file|class|function|line|range_start|range_end)` with optional `role=Implementation`; both `()` and `{}` accepted. Language-aware parsing for functions/classes (Python, C/C++, Rust, Ada, others) and a language-agnostic fallback. The reverse direction is also possible from the requirement: `TYPE: File`, `VALUE: file.py`, optional `FUNCTION:`, `CLASS:`, `LINE_RANGE: 2, 4`, `ROLE:` — [StrictDoc user guide source](https://raw.githubusercontent.com/strictdoc-project/strictdoc/main/docs/strictdoc_01_user_guide.sdoc)
- StrictDoc parser edge cases documented: in Ada a marker must start the comment line, so `-- Implements @relation(REQ-1, scope=file)` is ignored; Rust doc comments do not support line/range markers — [StrictDoc user guide source](https://raw.githubusercontent.com/strictdoc-project/strictdoc/main/docs/strictdoc_01_user_guide.sdoc)
- Doorstop goes from item to code: `references: [{path: tests/test1.cpp, type: file, keyword: ...}]`; a missing reference is an error unless reference checking is disabled; references are part of the fingerprint — [Doorstop item reference](https://raw.githubusercontent.com/doorstop-dev/doorstop/develop/docs/reference/item.md)
- LOBSTER: `// lobster-trace: my.requirement` in C++; Codebeamer ids in test comments as `@requirement CB-#0815 CB-#0816` — [LOBSTER user manual](https://raw.githubusercontent.com/bmw-software-engineering/lobster/main/documentation/user-manual.md)
- sphinx-codelinks (useblocks, 1.2.0 on PyPI): extracts need-id references and one-line need definitions from comments (configured start sequence `@need:`), rendered with a `src-trace` directive (search excerpt) — [x-as-code: trace code](https://x-as-code.useblocks.com/how-to-guides/trace-code/index.html); [sphinx-codelinks on PyPI](https://pypi.org/project/sphinx-codelinks/)
- Eclipse S-CORE's source code linker uses `# req-Id:` comment tags (search excerpt) — [S-CORE source code linker](https://eclipse-score.github.io/docs-as-code/main/internals/extensions/source_code_linker.html)

### Inferences
- A robust anchor has: a fixed delimiter that cannot occur by accident, the relation or role, and the full typed id; one tag per line; recognised only in a strict position (StrictDoc's Ada rule and OFT's standalone-comment rule exist because lenient matching produced false tags).
- Storing the link on the code side only (OFT, StrictDoc markers, LOBSTER) keeps notes immutable; Doorstop's item → file reference would force note edits when files move, and puts file paths into the fingerprint.
- With immutable superseded notes, anchor verification has three outcomes mirroring OFT: resolves to a live note (OK), resolves to a superseded note (outdated, must be re-pointed or re-confirmed), resolves to nothing (orphaned).
- Scope granularity beyond "this line/this function" (ranges with start/end markers) doubles the number of tags to keep in sync; none of the sources reports evidence that range scopes pay off.

### Gaps
- LOBSTER's Python tag form and `lobster-exclude` justification syntax were not confirmed (manual page 404).
- No source was retrieved on plain `// REQ-123` conventions or on how commit-message trailers (e.g. issue keys) compare with in-code anchors.
- Whether StrictDoc reports an unknown UID in a marker as an error or a warning was not on the fetched part of the guide.

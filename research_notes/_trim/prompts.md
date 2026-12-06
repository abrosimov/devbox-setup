# Prompts the orchestrator sent to agents (verbatim, in order)

## 1. Agent: Kadmos entity model inventory

- time: 2026-12-06T13:20:03.218Z

````text
Research the internal data model of the kadmos vault system as it exists in the local repository /home/user/kadmos (a shallow git clone; read-only — do NOT modify anything in it). This is a local-repository study, not a web study: the source of truth is the files in that repo.

Context: kadmos is a markdown "vault" system (Obsidian-compatible notes with typed frontmatter, typed ids like D-NNN / OQ-NNN / REQ-NNNNN / INV-NNNNN, link format `kadmos://...`, code anchors `ariadne-kadmou[...]`, a root `.vault-spec.txtpb` read by a tool called Lynkeus). The owner now wants to extend kadmos so that a project's specification (possibly multi-domain) can be kept as short notes, linked to the existing kadmos entities (decisions, open questions, etc.), with a glossary and ontology that evolve over time, and possibly rework the "requirement" entity if one exists. Before designing anything we need a complete, exact inventory of what kadmos has today.

Objective: Produce a dense, exact inventory of kadmos's current entity kinds, their schemas, link types, lifecycle rules, and every existing plan/request/decision that touches requirements, specifications, vocabulary/glossary, ontology, note kinds/subtypes, or work items. Quote file paths (relative to /home/user/kadmos) and ids for every claim.

Key questions:
- What note kinds/subtypes exist today (decision, open question, deliberation, position, objection, request/CAD-FR, katoptron case, changelog, agent-artifact, requirement, invariant, specification, research, etc.)? For each: home directory, id scheme, frontmatter fields, required sections, status/lifecycle values, who may write it. Read `.vault-spec.txtpb`, `templates/*`, `standards/*`, `proto/cadmus/v1/*`, `AGENTS.md`, `README.md`.
- What link/relation types exist (frontmatter link fields such as follows/supersedes/implements/evidences, `kadmos://` link grammar, cross-instance references like `kadmos://oikos/...`, code anchors)? Read `standards/kadmos-links.md`, `standards/kadmos_links_vectors.txtpb`, and anything on code anchors and cross-instance references.
- Does a "requirement" entity exist, in what form? Read everything in `roadmaps/note-kinds/` (requirement-and-adr-subtypes.md, specification-subtype.md, research-subtype.md, work-item-synergy.md, frontmatter-trim.md), all `requests/**` (CAD-FR-NN feature requests, especially CAD-FR-19 and CAD-FR-34 and any from devbox-setup), and grep the whole repo for "requirement", "REQ-", "specification", "spec", "invariant", "INV-", "glossary", "vocabulary", "ontology", "term", "domain".
- What is in `vocabulary/` and what rules govern it (also `roadmaps/kadmus-reframing/layer-1/adopt-vocabulary-directory.md`, `layer-4/excalibrain-ontology.md`, `adopt-entity-schemas.md`, `entity-schemas-bootstrap.md`, `dissolve-specs.md`)? How are terms defined, versioned, deprecated today?
- What are the mutation/retention/lifecycle rules for landed notes (immutability, supersession, graveyard, archive, changelog) — `standards/landed-note-lifecycle.md`, `note-mutation-and-retention.md`, `note-editing-rules.md`, `changelog*.md`? These constrain how a specification can "evolve over time".
- Which decisions (decisions/**) and open questions (open_questions/**) constrain a future specification/glossary/ontology design (e.g. D-022 "kadmos records no conversations", anything on identifiers, note kinds, schemas, multi-vault/"oikos" instances, 3-to-5 rule, Cyrillic ban)? List each with one-line gist.
- What does kadmos explicitly NOT do / defer (tooling boundary, Lynkeus vs kadmos responsibilities, validation and CI)?
- Gaps: what is missing today for (a) atomic specification notes, (b) glossary terms with definitions per domain/bounded context, (c) an ontology (typed relations between concepts), (d) temporal evolution of terms and requirements, (e) multi-domain projects.

Suggested sources:
- Only files under /home/user/kadmos. Use `git -C /home/user/kadmos ls-files` to enumerate; read primary files in full rather than excerpts where they are short (most are under 250 lines).

Constraints:
- Read-only. Do not edit, create or delete anything under /home/user/kadmos or /home/user/devbox-setup other than your notes file below.
- Report facts as found, with paths; mark your own inferences as inferences. Where documents contradict each other or a roadmap item is not yet adopted, say so explicitly (adopted vs planned vs rejected/graveyard).

Save your output notes to /home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/kadmos_entity_model.md

**As a first step, you must read /root/.claude/skills/synced/d037ecbd-b73e-4849-a136-765d800de02f_d67df133-25ff-4c23-b8d8-69905044b12c/deep-research/references/researcher.md for instructions on how to conduct research.** (Where those instructions assume web sources, apply them to the local repository files instead; cite file paths instead of URLs.)
````

## 2. Agent: Current TPM and domain agents

- time: 2026-12-06T13:20:23.323Z

````text
Research the current state of three AI agent definitions and their artefact contracts in the local repository /home/user/devbox-setup (read-only — do NOT modify anything except your notes file). This is a local-repository study, not a web study.

Context: the repo deploys a library of Claude Code agents/skills/commands from `roles/devbox/files/dot_ai/` (agents in `agents/*.md`, skills in `skills/*/SKILL.md`) and `roles/devbox/files/dot_claude/` (commands in `commands/techne-*.md`, hooks in `bin/`). Pipeline artefacts are being moved into a "kadmos vault" (markdown notes with typed ids and frontmatter links; see `roles/devbox/files/dot_ai/skills/config/SKILL.md`, sections on delivery-unit homes and "Agent Working Records"). The next agents to be reworked are `technical_product_manager` (TPM), `domain_expert`, and `domain_modeller`. Their artefacts must be tied to kadmos so that a project specification (possibly multi-domain) is kept as short notes linked to decisions, open questions, etc., with a glossary and ontology that evolve over time. Before designing, we need an exact picture of what these agents do and produce today.

Objective: Produce a dense, exact description of the three agents' current behaviour, inputs, outputs (files, formats, sections, id schemes), handoffs, and every other agent/skill/command/hook/schema that reads or depends on their outputs, so that a redesign knows what it would break.

Key questions:
- For each of `roles/devbox/files/dot_ai/agents/technical_product_manager.md`, `domain_expert.md`, `domain_modeller.md` (read each in full): purpose, modes, workflow steps, what questions it asks the user, which skills it loads, which files it writes and where (paths, filenames, e.g. spec.md / domain_model.md / domain_analysis / requirements), the exact structure/sections/notation of those outputs (requirement ids, acceptance criteria format, glossary/ubiquitous-language format, entity/aggregate/invariant notation, bounded contexts, open questions, assumptions), structured-output schemas, and what it hands to the next agent.
- What does `roles/devbox/files/dot_ai/skills/config/SKILL.md` (read in full) say about delivery-unit homes in the vault (the table with requirements/, decisions/, open_questions/, invariants, ids REQ-NNNNN/D-NNN/OQ-NNN/INV, "CAD-FR-19", code anchors `ariadne-kadmou[...]`), and which agents is each home assigned to? Do the three agents already follow it or still write legacy files?
- Which other agents, skills, commands and hooks consume these outputs? Grep `roles/devbox/files/dot_ai` and `roles/devbox/files/dot_claude` for: `spec.md`, `domain_model`, `domain_analysis`, `requirements`, `REQ-`, `INV-`, `glossary`, `ubiquitous`, `bounded context`, `technical_product_manager`, `domain_expert`, `domain_modeller`, `acceptance criteria`. Cover at least: `implementation_planner`, `architect`, `api_designer`, `database_designer`, `designer`, `formal_model_writer`, `code_reviewer` (its check C-10 on domain vocabulary), `consistency_checker`, `statement_checker`, `unit_tests_writer`, `doc_updater`, the `workflow` skill, `agent-communication`, `structured-output`, `tla-plus`/`quint` skills, commands `techne-plan`, `techne-implement`, `techne-domain*`, `techne-spec*` or similar, `dot_claude/schemas/*.json`, and hooks in `dot_claude/bin` that gate on these files (ownership guard, plan-code guard, completion gate).
- Codex adapters: `roles/devbox/files/dot_codex/agents/*.toml` for the same three agents — do they duplicate content that would also need changing?
- What changed in the current branch's PR (#229, branch `claude/practical-carson-8cq3w9`; see `git log --oneline -12` and `git diff master...HEAD --stat` if master is fetchable, else `git show --stat` on recent commits) regarding the vault: which agents were already migrated to vault notes and what conventions were established (note naming, frontmatter, `follows` links, immutability, Agent-Run trailer, run ids linking notes to commits)? These are the precedents the three agents should follow.
- Which evals/tests reference these agents or their artefacts (`evals/`, skill `evals.json`, `tests/`, `scripts/validate*`)?
- Inconsistencies and pain points visible in the current definitions: duplicated responsibilities between domain_expert and domain_modeller, monolithic documents vs atomic notes, where the glossary lives, how terms are kept consistent across agents, how (or whether) requirement changes over time are tracked, multi-domain support.

Suggested sources:
- Only files under /home/user/devbox-setup (and, for cross-reference of the vault contract only, /home/user/kadmos/standards and /home/user/kadmos/requests if needed).

Constraints:
- Read-only. Do not edit anything except your notes file. Do not run make targets, playbooks or installs.
- Report facts with file paths and line numbers; quote key output-format passages verbatim (short). Mark inferences as inferences.

Save your output notes to /home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/current_agents_and_artifacts.md

**As a first step, you must read /root/.claude/skills/synced/d037ecbd-b73e-4849-a136-765d800de02f_d67df133-25ff-4c23-b8d8-69905044b12c/deep-research/references/researcher.md for instructions on how to conduct research.** (Where those instructions assume web sources, apply them to the local repository files instead; cite file paths instead of URLs.)
````

## 3. Agent: FPF patterns for specification

- time: 2026-12-06T13:20:48.321Z

````text
Research which patterns of the First Principles Framework (FPF) are applicable to designing a note-based project specification, glossary and ontology system. The FPF specification is vendored locally at /home/user/devbox-setup/roles/devbox/files/dot_ai/skills/fpf-thinking/ (SKILL.md, `references/FPF-Spec.md` — very large, `references/FPF-LIBRARY-REFERENCE.md`, `references/USING-FPF.md`, `references/bundle-index.md`, `references/DPFs/`, `agents/`). This is primarily a local-document study; read-only — do NOT modify anything except your notes file.

Context: we are designing how AI agents (a technical product manager agent, a domain expert agent, a domain modeller agent) keep a software project's specification — possibly spanning several domains — as short atomic markdown notes in a vault ("kadmos"), linked to existing note kinds (decisions, open questions, deliberations, requirements, invariants), with a glossary and an ontology that are built incrementally and evolve over time. We want to borrow well-founded patterns from FPF rather than invent ad hoc ones.

Objective: Produce a dense catalogue of the FPF patterns relevant to this design, each with its FPF identifier (e.g. A.1.1, A.7, F.x, E.x — use the exact ids and names found in the spec), a precise summary of what the pattern prescribes (definitions, invariants/conformance checklist items, named distinctions), and a concrete note on how it would map onto a note-based specification/glossary/ontology. Quote short key passages with section ids and approximate line numbers in FPF-Spec.md.

Key questions:
- Bounded contexts and meaning: what does FPF say about `U.BoundedContext`, context-local meaning, senses, "Bridges"/alignment between contexts, congruence levels and loss, cross-context term mapping (Part F "Unification Suite": contexts of meaning, term harvesting, sense clustering, concept-sets, bridges, lexical rules, naming/"name cards", the Unified Term Sheet (UTS), etc.)? How should homonyms across domains and synonyms within a domain be handled according to FPF?
- Lexical discipline: FPF's rules on vocabulary, registers/"Tech vs Plain" labels, lexical firewall, guard-rails against overloaded words (e.g. "process", "function", "service"), "strict distinction" (A.7), didactic vs normative terms, deprecation/aliases of terms, lexical debt.
- Kinds, typing and ontology structure: `U.Kind`, kind hierarchies/subkind relations, holons/systems vs episteme, roles (`U.Role`, role assignment, role-characterisation), mereology (part-of relation kinds), characteristics/scales/measurement (CHR), and what relation types FPF considers well-formed. Which minimal upper-level categories would be reusable for a project domain ontology?
- Requirements/specification-like notions: how FPF treats "requirement", "specification", method vs method description vs work, promise/commitment/service clauses, deontic statements (obligation/permission), acceptance/evidence, "design-time vs run-time" split, claims with formality/reliability/scope (F-G-R), assurance levels, evidence graphs, "problem framing", "characterisation → indicators → acceptance". Which give a principled notation or status model for an atomic requirement note and its verification links?
- Evolution over time: patterns on editions/versioning, design rationale records (DRR), change/"evolution loop", open-ended evolution, refresh/decay of evidence (epistemic debt, freshness), deprecation, "Explore → Shape → Evidence → Operate" lifecycle states, temporal scope ("time-slice"/`Γ_time`), and how a term or claim should be superseded rather than edited.
- Decision/option patterns that link specification to decisions and open questions: DRR, option sets/portfolios (NQD, "diverge–synthesize–select"), "abductive loop", problem-first framing; how FPF links a normative statement to its rationale.
- Authoring/publication patterns: multi-view describing (viewpoints/views, MVPK or equivalent), "one statement per card"/pattern template structure, conformance checklists, didactic principles (minimal viable formality etc.) that would shape a short-note format.
- What do the local SKILL.md, USING-FPF.md and the `agents/` and `DPFs/` folders say about how FPF is meant to be applied in practice by an agent, and are there ready-made checklists or prompts for glossary/term work?
- Limits and warnings: what FPF itself declares out of scope or warns against (over-formalisation, tool lock-in), and where FPF's own terminology would be too heavy for a small project so that only the idea should be borrowed.

Suggested sources:
- Primary: the vendored files listed above. Use grep to navigate FPF-Spec.md by pattern ids and keywords (BoundedContext, Bridge, UTS, Unified Term Sheet, lexical, DRR, edition, Kind, RoleAssignment, F-G-R, requirement, specification, promise, glossary, ontology, deprecat, evolution, viewpoint).
- Secondary (only if web search is available and adds something): the upstream FPF repository by Anatoly Levenchuk (github.com/ailev/FPF) and commentary on it, to confirm pattern names/ids if the local copy is ambiguous.

Constraints:
- Use exact pattern ids/names from the vendored spec; do not invent ids. If a notion the questions mention does not exist in FPF, say so plainly.
- Read-only except the notes file.

Save your output notes to /home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/fpf_patterns.md

**As a first step, you must read /root/.claude/skills/synced/d037ecbd-b73e-4849-a136-765d800de02f_d67df133-25ff-4c23-b8d8-69905044b12c/deep-research/references/researcher.md for instructions on how to conduct research.** (Where those instructions assume web sources, apply them to the local files; cite file path + section id instead of URLs.)
````

## 4. Agent: req42 and requirements templates

- time: 2026-12-06T13:21:12.214Z

````text
Research req42 and its alternatives as templates/notations for keeping a software project's requirements specification, as of late 2026.

Objective: Compile a dense, factual comparison of req42 (the requirements counterpart of arc42, by Peter Hruschka and Markus Meuten) against alternative requirements-specification templates and notations, with the exact section structure of each, what each prescribes for individual requirement statements, glossary, scope/context, quality requirements, traceability and change over time, and how well each decomposes into short atomic notes maintained incrementally by AI agents (a technical product manager agent and domain modelling agents) in a markdown vault. The reader will use this to choose a base structure for a note-based specification, so exact section lists and field lists matter more than history.

Key questions:
- req42: exact list of its sections/chapters (business goals, stakeholders, scope/context delimitation, product backlog, supporting models, quality requirements, constraints, domain terminology/glossary, organisational aspects, risks/assumptions, etc. — get the authoritative current list and numbering), what each must contain, its recommended notations (epics/features/stories, context diagrams, PAM goals, quality scenarios, "definition of ready"), its stance on agile/incremental maintenance, licence, latest version and available formats (AsciiDoc/Markdown templates, the req42 book/"Agile Requirements Engineering" by Hruschka), and how it connects to arc42 (which arc42 sections it feeds: quality goals, context, glossary, constraints, ADRs in section 9). Also arc42's own quality model (Q42 / arc42 Quality Model) and quality scenarios format.
- Volere Requirements Specification Template (Robertson): section list (the ~27 sections), and the Volere "snow card"/atomic requirement shell fields (id, type, event/use case, description, rationale, originator, fit criterion, customer satisfaction/dissatisfaction, priority, conflicts, dependencies, history) — relevant as a model for an atomic requirement note.
- ISO/IEC/IEEE 29148:2018 (StRS/SyRS/SRS outlines, characteristics of a well-formed requirement, requirement attributes), IEEE 830 legacy, IREB CPRE Foundation Level syllabus/handbook v3.x (requirement kinds, documentation forms, glossary rules, traceability, "requirements vs. solutions").
- Sentence-level notations for a single requirement: EARS (Mavin; the patterns ubiquitous/event/state/optional/unwanted/complex), Planguage (Gilb: Tag, Gist, Scale, Meter, Must/Plan/Wish, Past), RFC 2119/8174 keywords, Rupp's/MASTeR sentence templates (SOPHIST), INCOSE Guide to Writing Requirements rules, user stories + INVEST, Job Stories/JTBD, Gherkin/Given-When-Then and Specification by Example, quality attribute scenarios (SEI 6-part), ISO/IEC 25010:2023 quality model.
- Structure-level alternatives: user story mapping (Patton), impact mapping (Adzic), use cases (Cockburn; Use-Case 2.0/3.0 slices by Jacobson), KAOS / i* / GRL goal models, Problem Frames (Jackson), Shape Up pitches, Amazon PR-FAQ, PRD templates, Lean/"one-pager" specs, C4 + arc42 pairing.
- AI-era "spec-driven development" formats (2025–2026): AWS Kiro specs (requirements.md with EARS, design.md, tasks.md), GitHub Spec Kit (constitution/specify/plan/tasks), OpenSpec (change proposals + spec deltas), BMAD-METHOD (PRD/architecture/story shards), Tessl, Agent OS, and any published critiques/evaluations of these. What do they get right/wrong about keeping specs alive over time and about spec deltas?
- For each approach: how does it handle (a) glossary/terminology, (b) open questions/assumptions/risks, (c) decisions and rationale, (d) requirement change history and versioning, (e) multiple domains/subsystems, (f) traceability to tests/code?
- Which elements are consistently present across templates (a common core), and which are specific? Any published empirical evidence or expert critiques on template usefulness (e.g. EARS studies, criticisms of heavyweight SRS, NaPiRE survey results on requirement problems)?

Suggested sources:
- req42.de / req42.de/en, the req42 GitHub repository and documentation (docs.req42.de or similar), arc42.org, docs.arc42.org, quality.arc42.org
- volere.org template and snow card pages; Robertson & Robertson "Mastering the Requirements Process"
- ISO/IEC/IEEE 29148 summaries; ireb.org CPRE syllabus and handbook PDFs
- Mavin's EARS papers and alistairmavin.com; Gilb's Planguage material (gilb.com); INCOSE GtWR summary
- kiro.dev docs, github.com/github/spec-kit, github.com/Fission-AI/OpenSpec, github.com/bmad-code-org/BMAD-METHOD, Martin Fowler's site articles on spec-driven development (Birgitta Böckeler), Thoughtworks Technology Radar entries
- napire.org for empirical data

Constraints:
- Prefer primary sources (the template authors' own sites/repos/standards) over blog summaries; state version numbers and dates. Current state as of 2026; flag anything you could not verify online.
- English or German or Russian sources are all acceptable; write the notes in English.

Save your output notes to /home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/req42_and_requirements_templates.md

**As a first step, you must read /root/.claude/skills/synced/d037ecbd-b73e-4849-a136-765d800de02f_d67df133-25ff-4c23-b8d8-69905044b12c/deep-research/references/researcher.md for instructions on how to conduct research.**
````

## 5. Agent: Requirements as linked notes

- time: 2026-12-06T13:21:41.318Z

````text
Research existing systems and standards for keeping requirements/specifications as small, individually identified, linked text items under version control ("requirements as code", "docs as code", atomic notes), with typed traceability links to decisions, open questions, tests and code — as of late 2026.

Objective: Compile a dense, factual survey of data models: for each tool/standard, the item/note schema (fields), id scheme, link/relation types and their semantics, lifecycle/status model, how change over time is handled (suspect links, review fingerprints, baselines, supersession, deltas), validation rules, and multi-project/multi-domain support. The reader is designing new note kinds for a markdown vault (typed frontmatter, typed ids like REQ-00012 / D-012 / OQ-003 / INV-00001, typed links, one-line code anchors pointing from code back at notes, notes immutable once merged and superseded rather than edited) so that AI agents can maintain a project specification as short notes. They need to know which entity kinds, relation types and lifecycle rules are proven in practice and which pitfalls to avoid.

Key questions:
- Plain-text requirements tools: Doorstop (YAML items, document tree, links to parents, `reviewed` fingerprints and suspect links, `derived`, `normative`, `level`), StrictDoc (SDoc grammar, custom grammars, relations Parent/Child/File with roles, source-code traceability markers, ReqIF export), Sphinx-Needs (need types, configurable link types such as links/blocks/tests/satisfies, need status, dynamic functions, `needextend`, variants, needs.json, external needs/cross-project imports, constraints), OpenFastTrace (specification item id format `type~name~revision`, "Needs:/Covers:" coverage chains, artefact types feat/req/dsn/impl/utest/itest), TRLC + LOBSTER (BMW), Reqflow, rmtoo, Requirements-as-Code in Antora/AsciiDoc, mlx.traceability, sphinx-traceability, Melexis, GitLab/Jira-style requirement objects. Give the exact schemas and link semantics.
- Interchange and modelling standards: ReqIF (SpecObject, SpecRelation, SpecType, attributes), OSLC Requirements Management (link types: elaboratedBy, specifiedBy, affectedBy, trackedBy, implementedBy, validatedBy, satisfiedBy, decomposedBy, constrainedBy), SysML v1/v2 requirement relationships (satisfy, verify, refine, deriveReqt, trace, copy, containment; SysML v2 requirement definition/usage, subject, assumed/required constraints, concerns, stakeholders, verification cases), KerML basics if relevant, ISO 26262/DO-178C traceability expectations at summary level. Which minimal set of relation types recurs everywhere?
- Decision records and their links to requirements: ADR (Nygard), MADR 4.x fields, Y-statements (Zdun), arc42 section 9, "decision → requirement" linkage practices, log4brains/adr-tools status lifecycles (proposed/accepted/deprecated/superseded), Architectural Decision Guidance, "Any Decision Record". How do established practices link open questions/assumptions/risks (e.g. RAID logs, "assumption-based planning", open-issue registers) to requirements?
- Atomic-note methods applied to engineering knowledge: Zettelkasten principles (atomicity, unique ids, links over hierarchy, structure notes/MOCs), evergreen notes (Andy Matuschak), Obsidian-based requirement/PKM setups (Dataview/Bases properties, typed links via frontmatter, Breadcrumbs/Excalibrain typed relations, Juggl), Dendron schemas, Foam, Logseq properties, "docs-as-code" (Write the Docs), Diátaxis (does its four-type split matter here?), Johnny.Decimal; index/"map of content" notes as generated views vs hand-maintained documents.
- Change over time: baselines and versions of individual requirements (OpenFastTrace revision numbers, Doorstop fingerprints, DOORS baselines, Polarion revisions), "suspect link" mechanisms, requirement state machines (draft/proposed/approved/implemented/verified/deprecated/rejected), delta-specs (OpenSpec ADDED/MODIFIED/REMOVED), immutable/append-only records with supersession chains (ADR supersedes), event-sourcing-like spec logs, bitemporal "valid from / recorded at" for statements. What are documented pitfalls (link rot, id reuse, stale coverage, over-linking, trace-link maintenance cost; cite empirical traceability research e.g. Cleland-Huang, Mäder, Gotel & Finkelstein)?
- Coverage and derived views: how tools compute coverage/traceability matrices from links rather than storing them; orphan and dangling-link detection; "definition of ready/done" checks on items; LLM-assisted traceability link recovery research 2023–2026 and any evidence on LLM agents maintaining requirement graphs.
- Code-to-spec anchors: conventions for marking code with requirement ids (OpenFastTrace `[impl->dsn~x~1]`, StrictDoc `@relation`, Doorstop external refs, LOBSTER tags, Sphinx-Needs codelinks, `// REQ-123` comment conventions), and how tools verify them.

Suggested sources:
- Official documentation and repos: doorstop.readthedocs.io, strictdoc.readthedocs.io, sphinx-needs.readthedocs.io (and useblocks.com), github.com/itsallcode/openfasttrace (user guide), github.com/bmw-software-engineering/trlc and /lobster, OMG ReqIF and SysML v2 specifications/summaries, open-services.net OSLC RM 2.1 vocabulary, adr.github.io and MADR repo, github.com/Fission-AI/OpenSpec
- Empirical traceability literature (IEEE RE conference, Empirical Software Engineering journal; Center of Excellence for Software & Systems Traceability)
- zettelkasten.de, notes.andymatuschak.org, Obsidian plugin docs (Dataview, Bases, Breadcrumbs, Excalibrain)

Constraints:
- Prefer primary documentation; give versions/dates. State of the art as of 2026. Flag anything unverified.
- Focus on data model and lifecycle facts, not on installation or marketing.

Save your output notes to /home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/requirements_as_linked_notes.md

**As a first step, you must read /root/.claude/skills/synced/d037ecbd-b73e-4849-a136-765d800de02f_d67df133-25ff-4c23-b8d8-69905044b12c/deep-research/references/researcher.md for instructions on how to conduct research.**
````

## 6. Agent: Glossary and ontology evolution

- time: 2026-12-06T13:22:13.582Z

````text
Research methods, notations and standards for building and evolving a project glossary and domain ontology for a software project that may span several domains — as of late 2026.

Objective: Compile a dense, factual survey of how to (1) define terms and concepts rigorously, (2) structure relations between concepts (ontology) at a weight suitable for a software project, (3) handle multiple domains/bounded contexts where the same word means different things, and (4) evolve terms, definitions and relations over time without losing history. The reader is designing note kinds for a markdown vault (one short note per item, typed frontmatter, typed links, notes immutable once merged and superseded rather than edited) in which AI agents — a domain expert agent and a domain modeller agent — maintain a glossary and ontology that feed requirements, decisions, code naming and code review. They need concrete field lists, relation vocabularies, definition-writing rules, lifecycle models and documented pitfalls.

Key questions:
- Terminology science: ISO 704:2022 and ISO 1087:2019 (concept, designation, term, definition, intensional vs extensional definitions, genus–differentia, characteristics, concept systems: generic/partitive/associative relations, rules for good definitions: no circularity, substitution principle, one concept per entry), ISO 30042 TBX / ISO 12620 data categories and the termbase entry model (concept-oriented entry → language → term; preferred/admitted/deprecated terms), ISO 25964 thesauri. What is the minimal well-founded schema of a glossary entry?
- Semantic-web vocabularies at light weight: SKOS (Concept, ConceptScheme, prefLabel/altLabel/hiddenLabel, definition, scopeNote, historyNote, changeNote, editorialNote, broader/narrower/related, mapping relations exactMatch/closeMatch/broadMatch/narrowMatch/relatedMatch across schemes), SKOS-XL, OWL 2 basics (classes, object/data properties, domain/range, disjointness, `owl:deprecated`, `owl:versionIRI`, `priorVersion`), RDFS, SHACL shapes, LinkML (schemas in YAML, slots, enums, mappings) and schema.org-style lightweight modelling, DCMI terms, PROV-O for provenance, PAV. Which subset is realistic to mirror in markdown frontmatter?
- Software-practice approaches: DDD ubiquitous language, bounded contexts, context maps and their relationship patterns (shared kernel, customer/supplier, conformist, anticorruption layer, open host service, published language, partnership, separate ways), subdomains (core/supporting/generic), aggregates/entities/value objects/domain events, Event Storming (big picture / process / design level; the colour grammar), Domain Storytelling (Hofer & Schwentner), Example Mapping, Context Mapper DSL (CML), Contextive (glossary-as-code definitions in repo, IDE hover), glossary files in arc42/req42 (section 12 / terminology), CUE/Smithy/Protobuf as "published language", business-rule notations: SBVR (terms, fact types, rules, alethic/deontic modality, RuleSpeak), ORM 2 / fact-based modelling (FBM) and verbalisation, Concept maps (Novak), UML/ER conceptual models, Decision Model and Notation glossaries.
- Ontology engineering methods at project scale: competency questions (Grüninger & Fox), METHONTOLOGY, NeOn, Ontology Development 101 (Noy & McGuinness), OntoClean (rigidity, identity, unity), eXtreme Design / ontology design patterns, UFO/OntoUML (kinds, roles, phases, relators), upper ontologies (BFO, DOLCE, gist from Semantic Arts as a minimalist business upper ontology), "data-centric" modelling. Which practices are cheap enough to apply per-feature in a software project, and which are overkill?
- Multi-domain semantics: homonyms/polysemy across contexts, namespacing of terms by context, concept mapping between contexts with stated loss (SKOS mapping properties, SSSOM mapping standard with predicate + justification + confidence), federated glossaries (data-mesh "polysemes", data-contract vocabularies, business glossary tools: Collibra/Atlan/DataHub/OpenMetadata glossary term models and their relation types: synonym, antonym, isA, hasA, relatedTo, preferredTerm, replacedBy).
- Evolution over time: ontology evolution and versioning research (Stojanovic; Klein & Fensel; Noy & Musen PROMPTdiff; change-log ontologies), ontology change kinds (add/rename/split/merge/deprecate/retire concept, change definition, move in hierarchy), deprecation practice in OBO Foundry (obsolete terms, `replaced_by`, `consider`, never reuse ids, term tracker items), Gene Ontology and SNOMED CT release/versioning practice (effective time, active flag, history associations), Wikidata ranks/qualifiers (start/end time), schema.org `supersededBy` and pending/attic, semantic versioning for vocabularies, bitemporal modelling of definitions (valid time vs transaction time), concept drift / semantic drift of terms in long-lived projects, "term status" lifecycles (candidate → accepted → deprecated → obsolete) and governance/stewardship roles.
- Quality and checks: definition quality rules that can be checked by an agent or linter (circularity, undefined terms used in definitions, multiple preferred labels, orphan concepts, cycles in broader/narrower, dangling mappings — e.g. qSKOS quality issues, OOPS! pitfall catalogue, ROBOT report checks), glossary-vs-code consistency checks (naming linters, Contextive, ArchUnit-style vocabulary rules), LLM-assisted term extraction, glossary construction and ontology learning research 2023–2026 (e.g. LLMs4OL, OntoGPT/SPIRES, competency-question generation) with documented failure modes.
- How do requirements link to glossary terms in practice (IREB glossary rules, term mark-up inside requirement text, "defined terms" in legal/contract drafting conventions, SBVR-style structured English with styled terms)? Any evidence that glossaries reduce requirement defects.

Suggested sources:
- ISO 704/1087 summaries and terminology-science handbooks (e.g. TermNet, Infoterm, "Handbook of Terminology Management"), W3C SKOS Reference and Primer, W3C OWL 2 Primer, W3C PROV-O, linkml.io, mapping-commons.github.io/sssom
- Evans "Domain-Driven Design" and "DDD Reference", Vernon, Khononov "Learning Domain-Driven Design", ddd-crew GitHub (context mapping, bounded context canvas, core domain charts), eventstorming.com, domainstorytelling.org, contextmapper.org, contextive.tech
- OMG SBVR 1.5, Ross's RuleSpeak, Halpin's ORM papers
- OBO Foundry principles and ID policy, ROBOT documentation, Gene Ontology and SNOMED release documentation, Wikidata help pages on ranks/qualifiers
- Ontology evolution literature (Stojanovic PhD; Klein; Flouris et al. survey "Ontology change: classification and survey"), qSKOS and OOPS! papers
- Data catalog docs: DataHub, OpenMetadata, Atlan, Collibra glossary models
- Semantic Arts gist documentation; Guizzardi's UFO/OntoUML papers

Constraints:
- Prefer primary/standard sources; give versions/dates. State of the art as of 2026. Flag anything unverified.
- Emphasise concrete schemas, relation vocabularies, rules and lifecycle models over history or philosophy.

Save your output notes to /home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/glossary_ontology_evolution.md

**As a first step, you must read /root/.claude/skills/synced/d037ecbd-b73e-4849-a136-765d800de02f_d67df133-25ff-4c23-b8d8-69905044b12c/deep-research/references/researcher.md for instructions on how to conduct research.**
````

## 7. Agent: Identifier schemes for notes

- time: 2026-12-06T13:25:59.025Z

````text
Research identifier (key) schemes for individually identified specification items — requirements, glossary terms, concepts, invariants, decisions, open questions — kept as markdown notes in a git-versioned vault and written concurrently by several AI agents and humans on parallel branches. As of late 2026.

Context: a vault system called kadmos (local clone at /home/user/kadmos, read-only — do NOT modify it) currently identifies notes with a kind prefix plus a counter, e.g. `D-022`, `OQ-005`, `REQ-00012`, `INV-00001`, `CAD-FR-34`, in dated paths with a slug (`requirements/2026/10/REQ-00012-fast-search.md`), links of the form `kadmos://oikos/<path>.md#<heading>`, and one-line code anchors `ariadne-kadmou[<slug>|implements|kadmos://...]`. The owner suspects that "prefix + counter" is insufficient or inconvenient for what comes next: a project specification kept as many short notes (possibly across several domains/bounded contexts), a glossary and ontology whose terms get renamed, split, merged and deprecated over time, and several agents minting ids in parallel. We need the design space of id schemes and its documented trade-offs before proposing a change.

Objective: Produce (A) an exact account of kadmos's current identifier and addressing rules and its own plans/decisions about them, and (B) a dense, factual survey of identifier schemes used elsewhere with their trade-offs, ending in a comparison matrix against explicit criteria. Do not recommend a single design; lay out options, evidence and which criteria each satisfies.

Key questions — part A (local, /home/user/kadmos):
- Read everything in `roadmaps/identifiers/`, `standards/kadmos-links.md`, `standards/kadmos_links_vectors.txtpb`, `.vault-spec.txtpb`, `standards/validation*.md`, `standards/landed-note-lifecycle.md`, `standards/note-mutation-and-retention.md`, `AGENTS.md`, templates, and grep decisions/, open_questions/, deliberations/, requests/, graveyard/, roadmaps/ for "identifier", "id", "counter", "slug", "number", "collision", "rename", "uid", "ulid", "uuid", "namespace", "prefix". What exactly is the id of a note today (frontmatter field? filename? path?), what is the link target (path vs id), how are counters allocated and by whom, per-kind or per-vault or per-month, what padding widths and why they differ (D-022 vs REQ-00012), what happens on parallel branches minting the same number, what happens on rename/move of a note, how slugs relate to identity, how cross-instance references (`oikos` and other instance names) namespace ids, how code anchors identify their target, and which of this is adopted vs planned vs rejected. Quote paths and ids.
- Also read /home/user/devbox-setup/roles/devbox/files/dot_ai/skills/config/SKILL.md for the id conventions the agent pipeline already relies on (delivery-unit homes table, Agent Working Records naming, run ids linking notes to commits).
- List concrete pain points of the current scheme that the documents themselves admit, and those you infer (mark as inference): merge collisions, opaque numbers that carry no meaning for terms, ids baked into paths, dated directories changing with re-landing, renumbering, no domain/context namespace, no revision component, term rename vs stable identity.

Key questions — part B (external survey):
- Opaque vs meaningful ids: the classic arguments (W3C "Cool URIs don't change", OBO Foundry ID policy — numeric opaque ids with prefix, never reused, labels separate; SNOMED CT SCTIDs with namespace + partition + check digit; Wikidata Q/P ids; Gene Ontology; MeSH; LOINC; schema.org and SKOS vocabularies using human-readable local names; Dublin Core) — what breaks when a meaningful id's term is renamed, and what usability is lost with opaque ids. Label/id separation and alias/redirect mechanisms (`replaced_by`, `owl:sameAs`, `skos:exactMatch`, redirects, tombstones).
- Sequential counters and concurrency: how projects avoid collisions when ids are minted on parallel branches without a central server — ADR numbering collisions and workarounds (adr-tools, log4brains using date-slug ids, MADR guidance), Rust RFCs/Python PEPs/KEPs numbered by PR/issue number, Django/Alembic/Rails migration ids (sequential → timestamps → hash-linked revisions with merge heads), Jira-style project keys with central counters, Doorstop (prefix + number per document, `sep`, `digits`; reorder), Sphinx-Needs (manual or auto-generated hash ids, `needs_id_regex`, `needs_id_required`), StrictDoc (UID, auto-uid command, MID as a second machine id), OpenFastTrace (`type~name~revision` — human-meaningful name plus explicit revision), TRLC (qualified names package.name), reservation/ledger files, "claim a number in the PR", CI checks for duplicate ids.
- Decentralised unique ids: UUIDv4/v7, ULID, KSUID, NanoID, Snowflake, TypeID (type-prefixed UUIDv7, e.g. `user_01h455...`), Stripe-style prefixed ids, timestamp ids (Zettelkasten `YYYYMMDDHHMM`, Luhmann's branching Folgezettel ids `21/3d7a`, Denote file-naming scheme `DATE==SIGNATURE--TITLE__KEYWORDS`, Obsidian Zettelkasten prefixer, org-roam UUID `ID` property with titles/aliases separate, Dendron dot-hierarchy names plus frontmatter `id`, Logseq block UUIDs, Notion), content-addressed ids (git hashes, IPFS CIDs, hash of normalised statement — and why content hashes fail as identity for mutable items), short-hash human handles with collision extension (git abbreviated hashes, jj change ids vs commit ids — a stable change id separate from a content-derived revision id is especially relevant; Fossil; Pijul), proquints/"what3words"-style pronounceable ids, Crockford base32, check digits (Luhn, ISO 7064, Damm, Verhoeff).
- Hierarchical and namespaced ids: Johnny.Decimal, Dewey/UDC-like faceted notation, legal/standards clause numbering (ISO clause ids, "REQ-4.2.1"), Java/Protobuf reverse-domain packages, URN syntax (RFC 8141), DOI/Handle/ARK (ARK's inflections and opaque-by-policy "betanumeric" NOIDs), CURIEs and prefix maps (W3C CURIE, bioregistry), purl/package-url, Kubernetes group/version/kind/namespace/name, AWS ARNs, bounded-context-qualified names in DDD (Context Mapper), SysML v2 qualified names + elementId (UUID) + short name `<'R1'>` — three coexisting identifiers; ReqIF IDENTIFIER (GUID) vs "ForeignID"/human id attribute; OSLC URIs + dcterms:identifier + shortTitle. Trade-off: encoding classification (domain, kind, parent) in the id makes reclassification an identity change.
- Versions and revisions in the key: OpenFastTrace revision suffix, OBO version IRIs, SNOMED effectiveTime, semantic versioning of items, "id + revision" pairs (Polarion, DOORS baselines), immutable records with supersession (new id per revision vs stable id with revision counter), jj-style change-id/commit-id split, RFC "obsoletes/updates" chains. When should a changed requirement or redefined term get a new id versus a new revision of the same id?
- Dual-identifier designs: a stable machine id (opaque, never changes, used in links) plus a human handle/alias (mutable, used in prose and speech) plus title/label — examples (SysML v2, StrictDoc UID+MID, org-roam, Dendron, TypeID + slug URLs like `slug-<id>`, Notion URL `Title-<32hex>`, StackOverflow `/questions/<id>/<slug>` where the slug is decorative), resolution rules, and what tooling they require (resolver, link rewriting, linting). How do wiki-link based tools (Obsidian) cope when links are by filename, and what are the costs of rename-driven link rewriting in git history?
- Human factors: memorability, speakability ("REQ twelve"), typing/autocomplete, diff/grep-ability, sort order, visual confusability (Crockford alphabet), length limits in code comments and commit trailers, LLM-agent factors (token cost of long ids, hallucinated ids, transcription errors on long hex strings, benefit of check digits or of resolvable/validated ids, ability to mint without reading global state). Any published evidence or practitioner reports about LLM agents mis-copying or inventing identifiers and mitigations.
- Glossary/ontology-specific identity: concept id vs term (designation) id vs sense id (ISO 1087, TBX concept entry ids, SKOS concept URI vs labels, SKOS-XL label resources, WordNet synset offsets vs sense keys, Wikidata lexemes L-ids with senses `L123-S1` and forms), how homonyms in different contexts are keyed (context-qualified names vs separate opaque concept ids with shared label), and how split/merge/rename/deprecate are expressed on ids (never reuse; obsolete + replaced_by; merged-into redirects).
- Criteria for the comparison matrix: collision-free minting on parallel branches without coordination; stability under rename/move/reclassification; human readability and speakability; brevity in code anchors; sortability/chronology; kind and context visible at a glance; support for revisions; resolvability/validation by a linter; cost of migrating existing ids (aliases); suitability for LLM agents.

Suggested sources:
- Local: the kadmos files named above.
- W3C "Cool URIs don't change" and "Cool URIs for the Semantic Web"; OBO Foundry ID policy and principles; SNOMED CT Release File Specification (SCTID); Wikidata help pages; W3C SKOS/SKOS-XL; RFC 8141, RFC 9562 (UUIDv7); ULID spec; TypeID spec (jetify); ARK/NOID docs (arks.org); Kunze's identifier papers.
- Docs of Doorstop, StrictDoc, Sphinx-Needs, OpenFastTrace, TRLC; SysML v2 spec summaries; adr.github.io, MADR, log4brains; Rust RFC / PEP 1 / Kubernetes KEP process docs; Alembic and Django migration docs.
- zettelkasten.de on ids and Folgezettel debate; Denote manual (protesilaos.com); org-roam manual; Dendron docs; Jujutsu docs on change ids.
- Practitioner posts and papers on id design ("Identifiers and names", Phil Karlton context; "Designing identifiers" posts from Stripe/Segment (KSUID)/Shopify), and any 2023–2026 research on LLM handling of identifiers.

Constraints:
- Part A must be exact and path-cited; mark adopted vs planned vs rejected. Part B: prefer primary docs, give versions/dates, flag anything unverified.
- Read-only for both repositories; write only the notes file below.

Save your output notes to /home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/identifier_schemes.md

**As a first step, you must read /root/.claude/skills/synced/d037ecbd-b73e-4849-a136-765d800de02f_d67df133-25ff-4c23-b8d8-69905044b12c/deep-research/references/researcher.md for instructions on how to conduct research.** (For part A apply those instructions to local files and cite file paths.)
````

## 8. Agent: Product vs spec writer roles

- time: 2026-12-06T13:28:57.991Z

````text
Research how the responsibilities "decide what the product should do and why" and "write and maintain the specification" are split between roles — in established product/requirements-engineering practice and in published multi-agent AI software-development pipelines — as of late 2026.

Context: a library of AI coding agents (local repo /home/user/devbox-setup, read-only — do NOT modify anything except your notes file) has an agent `technical_product_manager` (TPM) at `roles/devbox/files/dot_ai/agents/technical_product_manager.md`, plus `domain_expert.md`, `domain_modeller.md`, `implementation_planner.md`, `architect.md`, `designer.md`, `consistency_checker.md`, `doc_updater.md` in the same folder. Today the TPM interviews the user and writes monolithic `spec.md`, `research.md` and `decisions.md`. The project is moving to a specification kept as many short linked notes in a vault (requirements, glossary terms, invariants, decisions, open questions), written by several agents. The owner is asking: should the TPM be (a) replaced by a more general agent, (b) dropped in favour of a "spec writer" agent, or (c) kept as a product manager agent (requirements formulation, strategy, metrics, prioritisation) with specification-writing mechanics moved elsewhere (a separate spec-writer/steward agent, or a shared skill that every agent uses to write notes)? We need evidence and the option space, not a single recommendation.

Objective: Produce a dense, factual survey of role decompositions and their documented trade-offs, and a precise responsibility inventory of the current TPM agent, ending in an options matrix (the three options above plus any others the evidence suggests) against explicit criteria.

Key questions — part A (local):
- Read `technical_product_manager.md` in full and list every responsibility it carries today, grouped: discovery/interviewing, problem framing, goals and success metrics, strategy/prioritisation, scope and non-goals, research of alternatives, decision recording, requirement formulation, acceptance criteria, document authoring/format mechanics, handoff. Which are product judgement and which are writing mechanics? What does "technical" in its name actually cover?
- Read `domain_expert.md`, `domain_modeller.md`, `implementation_planner.md`, `architect.md`, `designer.md`, `consistency_checker.md`, `doc_updater.md` and state where their responsibilities overlap with the TPM's (requirements, acceptance criteria, decisions, glossary, consistency of documents). Which agents already write specification-like content, so that note-writing mechanics would be duplicated across them?
- Read `roles/devbox/files/dot_ai/skills/workflow/SKILL.md`, `agent-communication/SKILL.md`, `agent-base-protocol/SKILL.md`, `writing-for-the-reader/SKILL.md`, `config/SKILL.md` and `roles/devbox/files/dot_claude/CLAUDE_DELEGATION.md` / `CLAUDE_DELEGATION_LEAN.md`: how is ownership of artefacts assigned to agents today ("changes go through the agent that owns them", ownership guard, `globs`), and what precedent exists for putting shared mechanics in a skill rather than an agent? Note that the lean profile excludes some agents (see `devbox_ai_lean_exclude` in `roles/devbox/defaults/main/*.yml`) — which of these agents does it drop?

Key questions — part B (external):
- Human role models: product manager vs product owner vs business analyst vs requirements engineer vs systems analyst vs technical writer/spec author vs technical program manager (note the TPM acronym ambiguity: Technical Product Manager vs Technical Program Manager) — responsibilities per IREB CPRE, BABOK v3 (IIBA knowledge areas), Scrum Guide 2020 (Product Owner accountabilities), SAFe (Product Management vs Product Owner vs System Architect), Marty Cagan/SVPG (product manager owns value and viability; product discovery vs delivery; product trio with design and engineering — Teresa Torres), Pragmatic Framework, Shape Up (shaping vs betting vs building), Amazon working-backwards (PR-FAQ author), Wiegers' "Software Requirements" (requirements analyst role, product champion), INCOSE (requirements owner, systems engineer), Robertson's Volere roles. Who decides, who elicits, who writes, who curates/maintains the requirements base, who owns the glossary (e.g. IREB's glossary responsibility, DDD's domain expert vs modeller, data steward / ontology curator / terminologist roles in data governance and OBO)?
- Is "requirements author/spec writer" ever a separate role from the person exercising product judgement, and what do sources say about the costs (hand-off loss, "scribe" anti-pattern, BA-as-proxy criticism) and benefits (consistent form, quality gates, single curator of the requirement base, "requirements librarian"/configuration management of requirements in ISO 29148)? What are documented arguments for a curator/steward role distinct from authors (ontology curators, documentation "gardeners", architecture decision "stewards", knowledge-base maintainers)?
- Multi-agent AI software pipelines, 2023–2026: role sets and artefact ownership in MetaGPT (Product Manager → PRD, Architect, Project Manager, Engineer, QA), ChatDev, BMAD-METHOD (Analyst, PM, Architect, PO, SM, Dev, QA; current v6/v7 role set), GitHub Spec Kit (commands rather than roles: constitution/specify/clarify/plan/tasks/analyze), AWS Kiro (spec workflow, steering), OpenSpec (proposal/apply/archive), Agent OS, Tessl, Claude Code subagent collections (e.g. wshobson/agents, VoltAgent/awesome-claude-code-subagents, contains-studio/agents — which product/spec/BA/requirements agents do they define and how do they scope them), Superpowers plugin (brainstorming → writing-plans skills instead of role agents), CrewAI/AutoGen/LangGraph reference crews, Devin/Factory/OpenHands planning roles, Anthropic's "Building effective agents" and multi-agent research-system write-ups, OpenAI and Google agent design guides. Which pipelines model the specification step as a role agent, which as a skill/command/workflow, and what reasons or evaluations do they give? Any published evidence (papers, benchmarks, post-mortems) on role-based decomposition vs skills/single generalist agent with tools — e.g. "Why Do Multi-Agent LLM Systems Fail?" (MAST taxonomy, Cemri et al. 2025), Cognition's "Don't build multi-agents", Anthropic's counter-position, hand-off information loss, context fragmentation, role adherence failures.
- Agent-vs-skill criterion: what published guidance distinguishes when a capability should be a separate agent (own context window, own tool permissions, independent judgement/review, parallelism) versus a skill/instruction loaded into whichever agent needs it (shared procedure, format, notation)? Apply the distinction descriptively to "writing a specification note in the vault's format" and to "product judgement".
- Scope of a product-manager agent beyond requirement formulation: strategy, positioning, metrics (north-star, HEART, AARRR, OKRs, success/guardrail metrics, Gilb's quantified goals), prioritisation methods (RICE, WSJF, Kano, MoSCoW, opportunity-solution trees), discovery practices (JTBD interviews, assumption mapping, pre-mortems), roadmap. Which of these produce durable artefacts that would need their own note kinds (goal, metric, persona, assumption, risk, opportunity, hypothesis/experiment), and how do frameworks link them to requirements (e.g. impact mapping goal→actor→impact→deliverable, OST outcome→opportunity→solution→experiment, req42 business goals → backlog, PAM goals)?
- Options matrix criteria: preservation of product judgement and user interview quality; consistency of note form across agents; number of hand-offs and information loss; clarity of artefact ownership; fit with a lean profile that deploys fewer agents; cost in tokens/latency; who maintains cross-note consistency over time (curation); migration cost from the current agent set.

Suggested sources:
- Local files named above.
- Network access in this environment may be restricted to github.com and raw.githubusercontent.com; try the open web first, and if hosts fail to resolve, rely on GitHub-hosted primary sources (repos of MetaGPT `FoundationAgents/MetaGPT`, `OpenBMB/ChatDev`, `bmad-code-org/BMAD-METHOD`, `github/spec-kit`, `Fission-AI/OpenSpec`, `obra/superpowers`, `wshobson/agents`, `VoltAgent/awesome-claude-code-subagents`, `buildermethods/agent-os`, `anthropics/*` cookbooks and skills repos, `multi-agent-systems-failure-taxonomy/MAST`, arXiv mirrors on GitHub) and on search-engine summaries. Tag every finding as [read] (primary file fetched) or [search] (summary only) or [recall] (unverified background knowledge), and list unreachable hosts.
- Primary texts where reachable: Scrum Guide, IREB CPRE syllabus, BABOK summaries, SVPG articles, basecamp.com/shapeup, anthropic.com engineering posts, cognition.ai blog, arXiv 2503.13657 (MAST), MetaGPT and ChatDev papers.

Constraints:
- Do not recommend a single answer; give options with evidence and which criteria each satisfies. Mark inferences as inferences.
- Read-only for the repository; write only the notes file below.

Save your output notes to /home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/product_vs_spec_writer_roles.md

**As a first step, you must read /root/.claude/skills/synced/d037ecbd-b73e-4849-a136-765d800de02f_d67df133-25ff-4c23-b8d8-69905044b12c/deep-research/references/researcher.md for instructions on how to conduct research.** (For part A apply those instructions to local files and cite file paths.)
````

## 9. Agent: Write final report

- time: 2026-12-06T13:37:17.414Z

````text
Read the notes in /home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/ and synthesize into a research report that answers: (the user writes in Russian — write the report in Russian, keeping identifiers, file paths, field names and tool names in their original form)

«Мы продолжаем работу над PR 229 в devbox-setup. Следующие агенты, которых берём в работу: technical_product_manager (TPM), domain_modeller и domain_expert. Их артефакты нужно завязать на kadmos. Для этого нужно продумать изменения в этих агентах и новые сущности в kadmos, чтобы можно было вести спецификацию проекта (возможен мульти-домен) в формате коротких заметок, связать их с уже существующими сущностями kadmos (decisions, open questions и т.д.) и, возможно, переработать сущность requirements, если таковая есть. Нужны: нотация спецификации, построение глоссария и онтологии, их развитие во времени. За основу можно взять req42 и альтернативы, можно использовать паттерны из fpf-thinking. Никаких действий не предпринимаем — сначала наиболее полный ресерч по источникам. Особенно интересно, как давать ключи (идентификаторы): возможно, схема kadmos должна быть расширена, потому что "термы со счётчиками" (префикс + счётчик) недостаточны или неудобны. И возможно ли, что нужно заменить TPM на более общего агента, или же выкинуть его и сделать spec writer — хотя агент product manager всё равно будет нужен для формулирования требований, стратегии, метрик и пр.»

The report must therefore cover, as an evidence-based research synthesis preceding any design (it is NOT an implementation plan, and no changes have been or should be made): (1) what kadmos has today and which of its accepted decisions constrain the design (immutability and supersession, links by path not by id per D-065, one home per kind, rejected cross-vault term registry, D-007 3–5 cases rule, etc.), including where devbox-setup's own `config`/`tla-plus` skills are stale against kadmos; (2) what the three agents produce today and who consumes it; (3) candidate structures and notations for a note-based specification (req42 and alternatives, atomic-requirement shells, sentence forms, spec deltas), and what FPF contributes (use the ids of the vendored FPF edition, and carry its "edition warning"); (4) candidate entity kinds and relation vocabulary for requirements, glossary terms/concepts, ontology relations, cross-context mappings, and their links to decisions and open questions; (5) evolution over time under immutable notes (supersession chains, continuity relations such as renames/splits/merges/retires, revision vs new identity, what currently has no key across successors); (6) identifier/key schemes as a prominent, dedicated section: kadmos's actual current scheme (note_id vs typed handle vs path/basename as link target), its admitted and inferred pain points, the option space with the comparison matrix against the criteria, and what each option would require of tooling — present options and trade-offs, with a clearly marked reasoned recommendation only where the evidence supports one; (7) the role question as a dedicated section: the TPM responsibility inventory, the options matrix (replace with a general agent / spec-writer agent / PM agent plus steward agent / PM agent plus shared note-writing skill / main-session command or skill workflow / shared skill plus read-only curator / PM as persona skill), the evidence for each, and how the lean profile affects it; (8) open questions and decisions the owner must make before design starts, and an explicit list of what could not be verified because the session's network allowlist reached only github.com, raw.githubusercontent.com and web search (carry forward each note file's read/search/recall tagging honestly, and list the hosts that would need to be allowed for a verification pass). Distinguish throughout: facts read from primary sources, facts from search summaries, unverified recall, and inferences.

Earlier research in this conversation to build on: none

Save your final report to this exact path: /home/user/devbox-setup/reports/Спецификация и онтология в Kadmos.md

**As a first step, you must read /root/.claude/skills/synced/d037ecbd-b73e-4849-a136-765d800de02f_d67df133-25ff-4c23-b8d8-69905044b12c/deep-research/references/report-writer.md for instructions on how to write your research report.**
````

## 10. Agent: Stage 1 goals and causes

- time: 2026-12-06T14:27:53.632Z

````text
You are the goal-setting agent (stage 1 of 4) in a multi-agent design study. Your result will be handed, unchanged, to four planning agents, then to reviewers and an acceptance agent, so it must stand on its own.

**First read `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md` in full.** It holds the question, the owner's verbatim statements, the orchestrator's reading of them, the list of established material with paths, the governing method and the rules for every agent. Then read the research report it names (`/home/user/devbox-setup/reports/Спецификация и онтология в Kadmos.md`) — it is the established basis — and consult individual research notes or the kadmos / devbox-setup files only where the report is too thin for a goal you are writing.

## Your task

Set the goals of the design, with their justification, using exactly these three FPF patterns from the vendored edition (read each one's Problem frame, Solution and Conformance Checklist at the paths and line numbers given in the brief; do not load whole files):

- **A.1.STM** (Connect Project Reasoning — the long mantra, FPF-Spec.md line 4203): establish the system-of-interest, its intended use and the participants; keep role, holder and future description distinct; derive the chain from intended use down to what must be built; and **locate the first unsupported dependency** (A.1.STM:4.4). Here there are at least two candidate systems-of-interest that must not be conflated: the kadmos vault form (kinds, relations, identifiers, lifecycle, as declared in `.vault-spec.txtpb` and standards and validated by Lynkeus) and the agent set in devbox-setup that writes and reads the notes. A project's own specification (the notes of some product) is a third thing — the use both serve. Say which is which.
- **C.28.CM** (Construct and Challenge a Causal Model, line 72028): build the causal account of why the present arrangement fails its users — e.g. why terms drift between agents, why requirement changes leave no trace, why ids vary (`FR-001` / `FR-1` / `REQ-NNNNN`), why three agents write monoliths into a directory that no longer exists, why the glossary is lost with the branch, why links trail in parentheses, why nothing keys one requirement or term across its successors — and then **challenge** that model: which links are evidenced by files, which are inference, what rival explanation exists, what observation would refute each link. A goal must attach to a cause it removes, not to a symptom.
- **GOALS.7** (Assign and continue goal-directed AI work, in `DPFs/Management DPF Suite/GOAL-CONSTRUCTION-AND-REGULATION-PRINCIPLES-FRAMEWORK.md` line 868): write the assignment for the downstream agents — the result sought and the consequential conditions, what they may and may not do, the means actually available, what counts as completion, and what they must return. Read the rest of GOALS only as far as GOALS.7 sends you.

A.7 is mandatory: before returning, run the A.7 one-page review (FPF-Spec.md line 26850) on your own text and repair conflations — in particular between a note (carrier), a statement, a concept, a term, an identifier and a path; between an agent role and the model session that holds it; between a description of a method and the work of doing it; between a goal, a requirement on the design, an acceptance criterion and a metric.

## What to produce

Write `/home/user/devbox-setup/research_notes/Kadmos spec design/01_goals.md`, in English, containing:

1. **Systems, uses, participants** (A.1.STM): the systems-of-interest, who uses each for what (owner; human readers in Obsidian; agents writing notes; agents reading notes — planner, engineers, reviewer; Lynkeus as validator and id minter; downstream descendant vaults), and the long chain from use to what must exist. Name the first unsupported dependency and any others that block design.
2. **Causal model and its challenge** (C.28.CM): a compact list or table of cause → effect links with the evidence class of each (file path / research finding with tag / inference), the rival explanations, and what remains unknown. Include the owner's new observations (numeric counters justified in some kinds and superfluous in others; links trailing in parentheses break the coherence of the text; counters will be minted by Lynkeus).
3. **Goals with justification**: a small numbered set (aim for 6–10) of design goals. For each: the goal as an outcome for a named user, the cause(s) from section 2 it removes, why it is worth pursuing now, how one would recognise it has been reached (an observable check, on an example where possible), and its priority class (must / should / may). Cover at least: keeping a multi-domain specification as short notes that read as coherent prose with woven Obsidian links for both humans and agents; identity and identifiers (composite ids that can expand to a path; counters where justified; identity of an item across its successors); requirement notes and their links to decisions and open questions; glossary and ontology (concept vs term, per-domain meaning, cross-domain mapping); evolution over time under kadmos's mutation rules (and what would change if those rules were extended — see the brief on D-033); the agents (who exercises product judgement, who holds note-writing mechanics, who curates, and the lean profile that drops the TPM); migration from today's monoliths and from the stale `config`/`tla-plus` conventions; what must be validated by Lynkeus.
4. **Non-goals and protected conditions**: what the design must not do or break (accepted kadmos decisions that stay binding, consumers of `domain_model.md`, the 3–5-cases rule D-007, no manual indexes, English/Latin rules, kadmos ships declarations only), and what is explicitly out of scope.
5. **Tensions between goals** that the planners must resolve rather than hide (e.g. speakable composite ids vs stability under rename and reclassification; path-expandable ids vs D-042 permanent paths and dated directories; prose coherence vs machine-checkable typed relations in frontmatter; immutability vs a living glossary; atomic notes vs a readable whole; fewer agents in the lean profile vs clear ownership).
6. **Comparison characteristics**: the characteristics on which whole candidates will later be compared and accepted, each with what "better" means and how it could be observed. These will be used unchanged by reviewers and the acceptance agent, so make them judgeable.
7. **Assignment to the planning agents** (GOALS.7): result sought, conditions, authority limits, available means, completion and return.
8. **Open points only the owner can settle**, each with why it matters and what the default assumption is meanwhile.

Keep it dense: goals and reasons, not a restatement of the research. Do not propose solutions or candidate designs — that is the planners' work; where you catch yourself designing, turn it into a goal, a tension or a characteristic.

Final message to me: the file path, the goals in one line each with their priority, the first unsupported dependency, the top tensions, what is tentative, and anything you could not do.
````

## 11. Agent: Planner A identity-first

- time: 2026-12-06T14:34:33.880Z

````text
You are planning agent A (stage 2 of 4) in a multi-agent design study. Three other planners work in parallel from different starting positions; a synthesis agent will then look for synergy across all results, so make yours comparable and explicit about weaknesses.

**Read first, in full:** `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md` (question, owner's verbatim constraints, material with paths, FPF locations, rules for every agent) and `/home/user/devbox-setup/research_notes/Kadmos spec design/01_goals.md` (systems and uses, causal model, goals G1–G10, protected conditions, tensions, reference scenarios S1–S8, comparison characteristics, and the planner assignment — follow that assignment exactly: what makes a candidate whole, your authority limits, and the required return). You may not change the goals or characteristics and you do not rank your own candidates.

## Your starting position: identity and identifiers first

Start from the first unsupported dependency named in `01_goals.md` — what a reference refers to (the item across its successors, or one landed note) — and from the owner's invitation to composite ids "in the manner of FPF" that can be expanded into a file path, with counters minted by Lynkeus and kept only where a kind is actually cited by number. Work outward from identity to kinds, relations, lifecycle, link forms, then to the agents. Take the grammar of FPF's own ids seriously as a worked example (how `A.15.10`, `C.32.ADR`, `B.5.WN`, `GOALS.7`, `PSDA.1`, `A.1.STM:4.4` encode part, pattern, sub-pattern, mnemonic suffix and section; what stays stable when a title changes; what the edition warning in `fpf_patterns.md` shows about renaming) and at the identifier survey in `identifier_schemes.md` (OpenFastTrace `type~name~revision`, jj change id vs commit id, SNOMED/OBO never-reuse, TypeID, layered designs).

A starting position is where you begin, not a fence: follow the reasoning wherever it leads, and each candidate must still be whole.

## Method (set by the owner; read each pattern's Problem frame, Solution and Conformance Checklist in the vendored FPF at the locations given in the brief — do not load whole files)

- **PSDA** (`DPFs/DECISION-DESIGN-PRINCIPLES-FRAMEWORK.md`): begin with PSDA.1 — generate plural problem formulations before solving; then use the PSDA patterns its reference section routes you to for constructing alternatives and checking whether the comparison could flip.
- **B.5.2** (abductive loop) with **B.5.2.1** (novelty–quality–diversity): generate rival candidates and keep rivals alive rather than converging on the first plausible one.
- **C.40** (develop branching search from reusable material): reuse what kadmos, FPF, the surveyed tools and the current agents already offer; keep stepping stones.
- **C.39** (find and develop a way to obtain a result) and **C.38** (construct comparable ways to obtain one result): make your candidates comparable ways to the same result, at the same scope.
- **C.32** (architecture candidate synthesis; C.32.PAD / C.32.ADR where relevant): state each candidate as an architecture — parts, relations, what carries which responsibility — not a feature list.
- **A.7** is mandatory: keep note / statement / concept / term / identifier / path, role / holder, description / method / work distinct, and run the A.7 one-page review on your result before returning.

The owner also asks for **synergy**: within each candidate, look for places where one design choice pays for several goals at once, and where a drawback of one choice is closed by another; say so explicitly.

## What to produce

Write `/home/user/devbox-setup/research_notes/Kadmos spec design/02_planner_A_identity_first.md` (English) with:

1. The plural problem formulations you considered and the ones you carried forward.
2. **Two or three whole candidates** that genuinely differ (not variations of one). For each, everything the planner assignment in `01_goals.md` requires, and in any case: the answer to "item or landed note"; the identifier grammar per kind with real examples and the exact path each expands to; which kinds keep a counter and why; new/reworked kadmos kinds with frontmatter fields, homes and body shape; the relation vocabulary and where each relation lives (prose wikilink, frontmatter field, mapping note); how requirements link to decisions, open questions and terms; concept vs term vs per-domain meaning and cross-domain mapping; evolution (reword, change of meaning, split, merge, rename, retire) shown step by step; which accepted kadmos decisions it changes or extends (D-015, and D-033/D-064 if at all — say what depends on it) and which it keeps; what it asks of Lynkeus; the agents (who holds product judgement, who writes which kind, where note-writing mechanics live, who curates, what the lean profile does); migration order; and a walk through reference scenarios S1–S8.
3. **Concrete examples for each candidate**: at least one complete requirement note and one glossary/concept note with frontmatter and prose in which the Obsidian links are woven into the sentences (not trailing in parentheses), a supersession, and the homonym case.
4. For each candidate: its strongest advantages, its real drawbacks, what would make it fail, and what is tentative or unverified (Lynkeus capabilities, Obsidian behaviour with the proposed filenames, the absent descendant vaults).
5. Synergies you found, and elements you think are worth combining with other planners' candidates.

Mark fact (with path), research finding (with its tag) and inference throughout. Final message to me: the file path, each candidate in three or four lines, the main trade-off between them, what is tentative, what you could not do.
````

## 12. Agent: Planner B prose-first

- time: 2026-12-06T14:34:53.097Z

````text
You are planning agent B (stage 2 of 4) in a multi-agent design study. Three other planners work in parallel from different starting positions; a synthesis agent will then look for synergy across all results, so make yours comparable and explicit about weaknesses.

**Read first, in full:** `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md` (question, owner's verbatim constraints, material with paths, FPF locations, rules for every agent) and `/home/user/devbox-setup/research_notes/Kadmos spec design/01_goals.md` (systems and uses, causal model, goals G1–G10, protected conditions, tensions, reference scenarios S1–S8, comparison characteristics, and the planner assignment — follow that assignment exactly: what makes a candidate whole, your authority limits, and the required return). You may not change the goals or characteristics and you do not rank your own candidates.

## Your starting position: the note as a unit of meaning read in Obsidian by people and agents

Start from the reading experience the owner describes: kadmos is an Obsidian vault; a note is a unit of meaning; humans and agents both read it; inside one kadmos instance notes are connected by Obsidian links woven into the prose so the text stays coherent, instead of links trailing in parentheses after an explanation. Read FPF **B.5.WN** ("Develop Lines of Thought with Notes", FPF-Spec.md line ≈48961: Problem frame, Solution, checklist CC-WN-1..8) with that nuance. Work outward from what a good specification note looks like and how a reader moves through a specification — what a file must be named so that a wikilink can sit on the phrase that names the thing (basename, aliases, display text `[[target|phrase]]`, heading and block links), how a typed relation can be both readable in the sentence and checkable (frontmatter mirror, link-in-typed-section conventions, what Obsidian Bases / Dataview / Breadcrumbs can read), how a multi-domain specification is entered and traversed without hand-maintained index notes (kadmos D-020), what an agent needs to load to act on one requirement, how sentence forms (EARS, RFC 2119 keywords, scenarios, Volere fit criterion, SBVR-style marked terms) fit prose with links. Then derive kinds, identifiers, lifecycle and the agents from that. The goal-setter measured kadmos's own notes: 114 of 1716 body wikilinks sit in parentheses, 310 open a list item, only 10 use display text, and it named two candidate mechanisms for trailing links (no rule on link placement vs a `HANDLE-slug` basename that cannot serve as a phrase) — address both.

A starting position is where you begin, not a fence: follow the reasoning wherever it leads, and each candidate must still be whole.

## Method (set by the owner; read each pattern's Problem frame, Solution and Conformance Checklist in the vendored FPF at the locations given in the brief — do not load whole files)

- **PSDA** (`DPFs/DECISION-DESIGN-PRINCIPLES-FRAMEWORK.md`): begin with PSDA.1 — generate plural problem formulations before solving; then use the PSDA patterns its reference section routes you to for constructing alternatives and checking whether the comparison could flip.
- **B.5.2** (abductive loop) with **B.5.2.1** (novelty–quality–diversity): generate rival candidates and keep rivals alive rather than converging on the first plausible one.
- **C.40** (develop branching search from reusable material): reuse what kadmos, Obsidian, FPF, the surveyed tools and the current agents already offer; keep stepping stones.
- **C.39** (find and develop a way to obtain a result) and **C.38** (construct comparable ways to obtain one result): make your candidates comparable ways to the same result, at the same scope.
- **C.32** (architecture candidate synthesis; C.32.PAD / C.32.ADR where relevant): state each candidate as an architecture — parts, relations, what carries which responsibility — not a feature list.
- **A.7** is mandatory: keep note / statement / concept / term / identifier / path, role / holder, description / method / work distinct, and run the A.7 one-page review on your result before returning.

The owner also asks for **synergy**: within each candidate, look for places where one design choice pays for several goals at once, and where a drawback of one choice is closed by another; say so explicitly.

## What to produce

Write `/home/user/devbox-setup/research_notes/Kadmos spec design/02_planner_B_prose_first.md` (English) with:

1. The plural problem formulations you considered and the ones you carried forward.
2. **Two or three whole candidates** that genuinely differ (not variations of one). For each, everything the planner assignment in `01_goals.md` requires, and in any case: the writing rules for a specification note (unit of meaning, sentence forms, link placement, what goes in prose vs frontmatter); file naming and how a link reads in a sentence; the identifier grammar per kind with real examples and the path each expands to, and which kinds keep a counter; new/reworked kadmos kinds with frontmatter fields, homes and body shape; the relation vocabulary and where each relation lives; how requirements link to decisions, open questions and terms; concept vs term vs per-domain meaning and cross-domain mapping; how a reader or agent enters and traverses a multi-domain specification without manual indexes; evolution (reword, change of meaning, split, merge, rename, retire) shown step by step, including what happens to links inside landed prose; which accepted kadmos decisions it changes or extends (D-015, and D-033/D-064 if at all — say what depends on it) and which it keeps; what it asks of Lynkeus; the agents (who holds product judgement, who writes which kind, where note-writing mechanics live, who curates, what the lean profile does); migration order; and a walk through reference scenarios S1–S8.
3. **Concrete examples for each candidate**: at least one complete requirement note and one glossary/concept note with frontmatter and prose in which the Obsidian links are woven into the sentences, the same content shown in today's trailing-parentheses style for contrast, a supersession, and the homonym case.
4. For each candidate: its strongest advantages, its real drawbacks, what would make it fail, and what is tentative or unverified (Lynkeus capabilities, Obsidian link resolution with the proposed filenames and duplicate basenames, the absent descendant vaults).
5. Synergies you found, and elements you think are worth combining with other planners' candidates.

Mark fact (with path), research finding (with its tag) and inference throughout. Final message to me: the file path, each candidate in three or four lines, the main trade-off between them, what is tentative, what you could not do.
````

## 13. Agent: Planner C meaning-first

- time: 2026-12-06T14:35:14.783Z

````text
You are planning agent C (stage 2 of 4) in a multi-agent design study. Three other planners work in parallel from different starting positions; a synthesis agent will then look for synergy across all results, so make yours comparable and explicit about weaknesses.

**Read first, in full:** `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md` (question, owner's verbatim constraints, material with paths, FPF locations, rules for every agent) and `/home/user/devbox-setup/research_notes/Kadmos spec design/01_goals.md` (systems and uses, causal model, goals G1–G10, protected conditions, tensions, reference scenarios S1–S8, comparison characteristics, and the planner assignment — follow that assignment exactly: what makes a candidate whole, your authority limits, and the required return). You may not change the goals or characteristics and you do not rank your own candidates.

## Your starting position: meaning first — domains, glossary, ontology and their change over time

Start from the subject matter the notes are about: a project with several domains in which the same word can mean different things; concepts, the terms that designate them, the relations between concepts, the rules and invariants that hold, and the requirements that use those terms — all of which change. Use `glossary_ontology_evolution.md` and `fpf_patterns.md` in the research notes, and read in the vendored FPF the term-work patterns F.2, F.3, F.9 (bridges with direction, loss and bounded use), F.13 (continuity relations renames / aliases / splits / merges / retires), F.17/F.18 (term sheet and name card — as ideas, at "lightest sufficient result"), C.3.1/C.3.2 (kinds by membership criterion), A.14 (part-of kinds), A.2.6 / A.6.B / A.2.8 / F.10 (what a requirement decomposes into: claim with scope, one job — definition / admissibility / deontic / evidence, commitment with modality, separately asserted status) and C.2.1 (identity by content, editions). Decide what the *carrier of a domain* is in a vault (field, subdirectory, separate vault; kadmos has one home per kind, a required `bounded_context` on `term`, and a rejected cross-vault term registry), what is a note of its own and what is a field (concept, term/designation, sense, relation or fact type, rule/invariant, mapping between domains), how much ontology a software project can afford per feature (competency questions, one example and one counter-example, a `meta_kind` — versus over-formalisation), how requirement statements bind to terms, and how all of it evolves under kadmos's rules — and what a bounded extension of the mutation rules for glossary-like notes would buy and cost (the owner named D-033 as revisable; see the brief for the uncertainty). Then derive identifiers, link forms and the agents (domain_expert vs domain_modeller vs product role; who is the accountable glossary maintainer) from that.

A starting position is where you begin, not a fence: follow the reasoning wherever it leads, and each candidate must still be whole.

## Method (set by the owner; read each pattern's Problem frame, Solution and Conformance Checklist in the vendored FPF at the locations given in the brief — do not load whole files)

- **PSDA** (`DPFs/DECISION-DESIGN-PRINCIPLES-FRAMEWORK.md`): begin with PSDA.1 — generate plural problem formulations before solving; then use the PSDA patterns its reference section routes you to for constructing alternatives and checking whether the comparison could flip.
- **B.5.2** (abductive loop) with **B.5.2.1** (novelty–quality–diversity): generate rival candidates and keep rivals alive rather than converging on the first plausible one.
- **C.40** (develop branching search from reusable material): reuse what kadmos, FPF, SKOS/OBO/SNOMED/SSSOM practice, DDD and the current agents already offer; keep stepping stones.
- **C.39** (find and develop a way to obtain a result) and **C.38** (construct comparable ways to obtain one result): make your candidates comparable ways to the same result, at the same scope.
- **C.32** (architecture candidate synthesis; C.32.PAD / C.32.ADR where relevant): state each candidate as an architecture — parts, relations, what carries which responsibility — not a feature list.
- **A.7** is mandatory: keep note / statement / concept / term / identifier / path, role / holder, description / method / work distinct, and run the A.7 one-page review on your result before returning.

The owner also asks for **synergy**: within each candidate, look for places where one design choice pays for several goals at once, and where a drawback of one choice is closed by another; say so explicitly.

## What to produce

Write `/home/user/devbox-setup/research_notes/Kadmos spec design/02_planner_C_meaning_first.md` (English) with:

1. The plural problem formulations you considered and the ones you carried forward.
2. **Two or three whole candidates** that genuinely differ (not variations of one — e.g. differing in the carrier of a domain, in what is a note vs a field, in how much ontology is formal, or in the mutation rule for glossary notes). For each, everything the planner assignment in `01_goals.md` requires, and in any case: the domain carrier; kinds for concept / term / relation / rule or invariant / requirement / cross-domain mapping with frontmatter fields, homes and body shape; the relation vocabulary and where each relation lives (prose wikilink woven into the sentence, frontmatter field, mapping note); the identifier grammar per kind with real examples and the path each expands to, and which kinds keep a counter; how a requirement statement binds to the terms it uses and to decisions and open questions; evolution shown step by step for reword, change of meaning, split, merge, rename, retire, and a mapping that becomes wrong; which accepted kadmos decisions it changes or extends (D-015, and D-033/D-064 if at all — say what depends on it) and which it keeps; what it asks of Lynkeus (including glossary lint rules: circular definition, undefined term used, two preferred terms, orphan concept, dangling mapping); the agents (who holds product judgement, domain_expert vs domain_modeller responsibilities without duplication, the accountable glossary maintainer, where note-writing mechanics live, what the lean profile does); how consumers of today's `domain_model.md` get their input; migration order; and a walk through reference scenarios S1–S8.
3. **Concrete examples for each candidate**: the homonym "account" in billing and identity as real notes, a concept note and a requirement note with frontmatter and prose in which Obsidian links are woven into the sentences (not trailing in parentheses), one cross-domain mapping with stated loss, one split of a concept with what happens to the notes that linked to it.
4. For each candidate: its strongest advantages, its real drawbacks, what would make it fail, and what is tentative or unverified (Lynkeus capabilities, Obsidian behaviour, the absent descendant vaults apme/daidalos/nomos which hold the real cases D-007 asks for).
5. Synergies you found, and elements you think are worth combining with other planners' candidates.

Mark fact (with path), research finding (with its tag) and inference throughout. Final message to me: the file path, each candidate in three or four lines, the main trade-off between them, what is tentative, what you could not do.
````

## 14. Agent: Planner D agents-first

- time: 2026-12-06T14:35:40.154Z

````text
You are planning agent D (stage 2 of 4) in a multi-agent design study. Three other planners work in parallel from different starting positions; a synthesis agent will then look for synergy across all results, so make yours comparable and explicit about weaknesses.

**Read first, in full:** `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md` (question, owner's verbatim constraints, material with paths, FPF locations, rules for every agent) and `/home/user/devbox-setup/research_notes/Kadmos spec design/01_goals.md` (systems and uses, causal model, goals G1–G10, protected conditions, tensions, reference scenarios S1–S8, comparison characteristics, and the planner assignment — follow that assignment exactly: what makes a candidate whole, your authority limits, and the required return). You may not change the goals or characteristics and you do not rank your own candidates.

## Your starting position: the work and who does it — agents, consumers, profiles, migration

Start from the flow of work in devbox-setup and reason back to what the vault must offer. Read the three agents in full (`roles/devbox/files/dot_ai/agents/technical_product_manager.md`, `domain_expert.md`, `domain_modeller.md`), the consumers of their output (`implementation_planner.md`, `code_reviewer.md` incl. its C-10 vocabulary check, the software-engineer agents, `formal_model_writer.md`, `api_designer.md`, `database_designer.md`, `unit_tests_writer.md`), the skills `config`, `workflow`, `agent-communication`, `agent-base-protocol`, the delegation rules `roles/devbox/files/dot_claude/CLAUDE_DELEGATION.md` and `CLAUDE_DELEGATION_LEAN.md`, the lean exclude list in `roles/devbox/defaults/main/core.yml`, and the research notes `current_agents_and_artifacts.md` and `product_vs_spec_writer_roles.md`. Questions that drive this position: who exercises product judgement and how does that holder reach the owner (today the TPM cannot address the user; every interview round is relayed by the main session); the owner's own framing — replace the TPM with a more general agent, or drop it for a spec writer, while a product-manager capability (requirement formulation, strategy, metrics) is still needed; where note-writing mechanics live so that six or more writers produce one form (shared skill vs steward agent vs both); who curates consistency over time when notes are immutable; how domain_expert and domain_modeller stop duplicating entities, invariants, events and constraints; what the lean profile (which drops the TPM, planner, architect, designer and runs specification through the Superpowers plugin in the main session) deploys so that requirement notes still have an author; what each consumer loads to act on one requirement or one term, at what token cost, and what replaces `domain_model.md` for the ten or so readers that say "use these exact terms"; the migration order in which no consumer loses its input; the Agent-Run trailer and per-run commit conventions the branch already established for working records; how the stale `config` / `tla-plus` conventions are brought in line with kadmos D-065. Then derive what kinds, identifiers, relations and lifecycle the vault must have for that flow to work, and what Lynkeus must check at write time.

A starting position is where you begin, not a fence: follow the reasoning wherever it leads, and each candidate must still be whole — including the vault-form side.

## Method (set by the owner; read each pattern's Problem frame, Solution and Conformance Checklist in the vendored FPF at the locations given in the brief — do not load whole files)

- **PSDA** (`DPFs/DECISION-DESIGN-PRINCIPLES-FRAMEWORK.md`): begin with PSDA.1 — generate plural problem formulations before solving; then use the PSDA patterns its reference section routes you to for constructing alternatives and checking whether the comparison could flip.
- **B.5.2** (abductive loop) with **B.5.2.1** (novelty–quality–diversity): generate rival candidates and keep rivals alive rather than converging on the first plausible one.
- **C.40** (develop branching search from reusable material): reuse what the current agents, skills, hooks, kadmos and the surveyed pipelines (BMAD v7 persona skills with one shared document skill, Spec Kit / OpenSpec command workflows, MetaGPT role agents) already offer; keep stepping stones.
- **C.39** (find and develop a way to obtain a result) and **C.38** (construct comparable ways to obtain one result): make your candidates comparable ways to the same result, at the same scope. C.32.MWA / C.32.MWA.PP (architecture account of methods and their provision arrangements) may fit the agent side.
- **C.32** (architecture candidate synthesis; C.32.PAD / C.32.ADR where relevant): state each candidate as an architecture — parts, relations, what carries which responsibility — not a feature list.
- **A.7** is mandatory: keep role / holder (an agent role vs the model session that holds it vs a skill as a method description vs the work of a run), note / statement / concept / term / identifier / path distinct, and run the A.7 one-page review on your result before returning.

The owner also asks for **synergy**: within each candidate, look for places where one design choice pays for several goals at once, and where a drawback of one choice is closed by another; say so explicitly.

## What to produce

Write `/home/user/devbox-setup/research_notes/Kadmos spec design/02_planner_D_agents_first.md` (English) with:

1. The plural problem formulations you considered and the ones you carried forward.
2. **Two or three whole candidates** that genuinely differ in the arrangement of roles and mechanics (for example: a product-manager agent plus a shared note-writing skill and a read-only curator; product judgement as a main-session posture/persona skill with role agents only for domain work; a broader "specification" agent absorbing TPM and domain_expert with the modeller kept — these are illustrations, find your own). For each, everything the planner assignment in `01_goals.md` requires, and in any case: the role set with, per role, what it decides, what it writes (which note kinds), what it reads, how it reaches the owner, its tools, and its fate in the lean profile; where the note-writing mechanics, link-placement rules and id rules live and how they reach every writer including agents without write tools (`architect`); who curates and what a curator can do under immutability; the hand-offs and what each carries (A.15.10); what each consumer loads instead of `spec.md` / `domain_analysis.md` / `domain_model.md` and the fields in structured outputs (`se_output.schema.json` `domain_compliance`) that must follow; the vault-form side the flow needs — kinds with frontmatter and homes, identifier grammar per kind with examples and the path each expands to, which kinds keep a counter, relations and where they live, evolution steps; which accepted kadmos decisions it changes or extends and which it keeps; what it asks of Lynkeus at write time; the concrete list of files in devbox-setup that would change (agents, skills, commands, hooks, schemas, Codex TOML twins, tests, lean exclude list) and in what order; and a walk through reference scenarios S1–S8, S6 (lean machine) in detail.
3. **Concrete examples for each candidate**: one end-to-end trace of a new demand from the owner's words to landed notes and to the engineer reading them (who ran, what each wrote, which commit), with at least one complete requirement note and one term/concept note with frontmatter and prose in which Obsidian links are woven into the sentences (not trailing in parentheses), and the same trace on the lean profile.
4. For each candidate: its strongest advantages, its real drawbacks, what would make it fail, token/latency cost in rough terms, and what is tentative or unverified.
5. Synergies you found, and elements you think are worth combining with other planners' candidates.

Mark fact (with path and line), research finding (with its tag) and inference throughout. Final message to me: the file path, each candidate in three or four lines, the main trade-off between them, what is tentative, what you could not do.
````

## 15. SendMessage: message to a8e5ded01e516b5a3

- time: 2026-12-06T14:38:24.623Z

````text
Orchestrator update — a new owner ruling changes one constraint; re-read section 7, just appended to `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md`, and apply it to every candidate. In short: body immutability stays (no candidate may rely on in-place edits of a landed statement, append-only sections or version bumps; the D-033 uncertainty is closed that way, only identifier rules remain open). The one admitted change to a landed note is its links to other notes, repointed to a successor — and repointing is the occasion of a judgement on whether the note is still valid in the new context (owner's case: three linked notes, two revised with the old ones buried; is the third still current?). Design this explicitly as scenario S9 in each candidate: how affected dependents are found, who decides, the outcomes (still valid → links repointed, with what trace; not valid → successor; undecided → what state and how a reader sees it), how the decision is recorded without editing the statement, prose link vs frontmatter relation for this purpose, and what Lynkeus must detect and enforce. Drop or rework anything in your draft that depended on extending mutation modes.
````

## 16. SendMessage: message to a844fd463a67dc957

- time: 2026-12-06T14:38:28.681Z

````text
Orchestrator update — a new owner ruling changes one constraint; re-read section 7, just appended to `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md`, and apply it to every candidate. In short: body immutability stays (no candidate may rely on in-place edits of a landed statement, append-only sections or version bumps; the D-033 uncertainty is closed that way, only identifier rules remain open). The one admitted change to a landed note is its links to other notes, repointed to a successor — and repointing is the occasion of a judgement on whether the note is still valid in the new context (owner's case: three linked notes, two revised with the old ones buried; is the third still current?). Design this explicitly as scenario S9 in each candidate: how affected dependents are found, who decides, the outcomes (still valid → links repointed, with what trace; not valid → successor; undecided → what state and how a reader sees it), how the decision is recorded without editing the statement, prose link vs frontmatter relation for this purpose (your position matters most here: a wikilink woven into landed prose is exactly what gets repointed — say what the display text does when the successor is renamed), and what Lynkeus must detect and enforce. Drop or rework anything in your draft that depended on extending mutation modes.
````

## 17. SendMessage: message to a15a4f5a347f05165

- time: 2026-12-06T14:38:32.474Z

````text
Orchestrator update — a new owner ruling changes one constraint; re-read section 7, just appended to `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md`, and apply it to every candidate. In short: body immutability stays (no candidate may rely on in-place edits of a landed statement, append-only sections or version bumps; the D-033 uncertainty is closed that way, only identifier rules remain open — so a "bounded extension of mutation rules for glossary notes" is no longer an admissible candidate feature). The one admitted change to a landed note is its links to other notes, repointed to a successor — and repointing is the occasion of a judgement on whether the note is still valid in the new context (owner's case: three linked notes, two revised with the old ones buried; is the third still current?). Design this explicitly as scenario S9 in each candidate: how affected dependents are found (e.g. requirements using a concept whose definition changed), who decides, the outcomes (still valid → links repointed, with what trace; not valid → successor; undecided → what state and how a reader sees it), how the decision is recorded without editing the statement, prose link vs frontmatter relation for this purpose, and what Lynkeus must detect and enforce. Rework anything in your draft that depended on extending mutation modes.
````

## 18. SendMessage: message to ac48963b49ba75c23

- time: 2026-12-06T14:38:36.698Z

````text
Orchestrator update — a new owner ruling changes one constraint; re-read section 7, just appended to `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md`, and apply it to every candidate. In short: body immutability stays (no candidate may rely on in-place edits of a landed statement, append-only sections or version bumps; the D-033 uncertainty is closed that way, only identifier rules remain open). The one admitted change to a landed note is its links to other notes, repointed to a successor — and repointing is the occasion of a judgement on whether the note is still valid in the new context (owner's case: three linked notes, two revised with the old ones buried; is the third still current?). Design this explicitly as scenario S9 in each candidate: how affected dependents are found, who decides — this is a role question and your position matters most here: which role holds the re-validation judgement for requirements, for terms, for invariants, in the full and the lean profile, and how it reaches the owner when the judgement is a product one — the outcomes (still valid → links repointed, with what trace and which commit; not valid → successor; undecided → what state and how a reader or consuming agent sees it), how the decision is recorded without editing the statement, and what Lynkeus must detect and enforce. Drop or rework anything in your draft that depended on extending mutation modes.
````

## 19. Agent: Stage 2b synergy synthesis

- time: 2026-12-06T14:55:52.741Z

````text
You are the synthesis agent (stage 2b of 4) in a multi-agent design study. Four planners, each from a different starting position, have produced twelve whole candidates. Your job is the step the owner asked for explicitly: "поиск синергии между вариантами и попытка получить больше преимуществ от каждого пункта, закрыв недостатки" — find synergy across the candidates, get more advantage out of each element, and close drawbacks — and return a small set of consolidated whole candidates for review.

**Read first, in full:**
- `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md` — question, owner's verbatim statements, material, FPF locations, rules for every agent. **Section 7 is the latest owner ruling and overrides earlier uncertainty: landed bodies stay immutable; the only admitted change to a landed note is repointing its links to successors, and repointing is the occasion of a judgement on whether the note is still valid (scenario S9).**
- `/home/user/devbox-setup/research_notes/Kadmos spec design/01_goals.md` — goals G1–G10, protected conditions, tensions T1–T13, reference scenarios S1–S8 (+S9 from the brief), the comparison characteristics, and what makes a candidate whole. You may not change the goals or characteristics.
- The four planner files in the same folder: `02_planner_A_identity_first.md` (candidates: 1 Named revisions; 2 Item roots and statement revisions; 3 Numbered statements), `02_planner_B_prose_first.md` (W woven prose on today's rails; A the address is the name; P passages with anchored statements), `02_planner_C_meaning_first.md` (A Entry cards; B Controlled language; C One statement kind), `02_planner_D_agents_first.md` (D1 Posture and skill; D2 Product manager and desk; D3 Analyst and ontologist). They are long (two exceed 1,300 lines); read them completely — the value of this step is in the details the summaries drop.

Consult the research report and the kadmos / devbox-setup files only where two planners disagree on a fact and you need to settle it.

## Method (set by the owner; read each pattern's Problem frame, Solution and Conformance Checklist in the vendored FPF at the locations given in the brief — do not load whole files)

- **C.38** (construct comparable ways to obtain one result): put the twelve candidates on one footing first — the same decision points, the same scope, the same scenarios.
- **C.32** (architecture candidate synthesis; C.32.PAD where a choice must be prepared): each consolidated candidate is an architecture with parts, relations and carried responsibilities, not a bag of features.
- **B.5.2 / B.5.2.1**: keep genuine rivals alive; do not merge everything into one compromise. Diversity among the consolidated candidates is a requirement.
- **C.40 / C.39**: treat elements the planners agree on as reusable material and stepping stones; develop combinations from them.
- **PSDA**: check where the comparison could flip and on what unknown.
- **A.7** is mandatory: keep note / statement / concept / term / identifier / path, role / holder / skill / run, description / method / work distinct; run the A.7 one-page review on your result.

## What to do

1. **Lay out the decision points** on which the twelve candidates actually differ (independent axes), with each candidate's choice. Expect at least: what a reference refers to (item vs landed note; how an item is keyed across successors); identifier grammar and whether the id is the basename and the path; which kinds keep a counter; where a domain lives (directory level, field, domain note); one statement per note vs passages with anchored statements vs root+revision pairs; where typed relations live (frontmatter edge mirrored in prose and checked, section-typed prose links, derived from the kinds of both ends); the kinds set (how many, which); designations in editable frontmatter vs in the body; the S9 mechanism (where the verdict is recorded, what "undecided" is, the batch shortcut for rewords, statement kinds vs record kinds); the product-judgement holder (main session under a skill, a broadened product_manager agent, a merged analyst) and how it reaches the owner; the fate of domain_expert and domain_modeller; where note-writing mechanics live; who curates; what is asked of Lynkeus; the migration bridge for `domain_model.md` readers.
2. **Extract the shared base**: everything three or four planners converged on independently (e.g. link on the naming words with display text; repoint rule limited to link targets within the successor closure with display text unchanged; a `change` class on successors; statement kinds vs record kinds; ownership per kind not per phase; a generated vocabulary view as migration bridge; form declared in the vault and procedure in a skill). State it once, with who proposed it, and note any disagreement in detail. This base belongs to every consolidated candidate.
3. **Search for synergy**: for each drawback a planner admitted, look for an element in another candidate that closes it; for each strong element, look for where it would pay for more goals if combined (examples to test, not conclusions: name-keyed ids for terms and concepts + counters only for requirements and invariants; an item-level link target so that small rewords ripple nowhere, combined with a readable basename; section-typed prose links to avoid stating a relation twice, combined with a derived frontmatter mirror for Obsidian Bases; a revalidation record note per change set combined with a derived "in doubt" state; main-session product posture combined with an independent challenger run after the draft; a read-only auditor instead of a landing steward). Record combinations that do NOT work and why — incompatibilities are findings.
4. **Compose four or five consolidated whole candidates** that span the real choice the owner faces, are each internally coherent, and are each at least as good as their best parent on that parent's strong characteristic. Include, as one of them, the best conservative option (smallest change to kadmos, today's handles) so the owner can see what the ambitious options buy; and do not keep a candidate that is dominated by another on every characteristic. Give each a short plain name.
5. For each consolidated candidate provide everything the "whole candidate" definition in `01_goals.md` requires, in the same order for all, and in any case: the answer to item vs landed note; the identifier grammar per kind with real examples and the exact path each expands to, and which kinds keep a Lynkeus-minted counter; kinds with frontmatter, homes and body shape; relations and where they live; link-writing rules; glossary/ontology (concept vs term, domain carrier, cross-domain mapping with stated loss); evolution step by step (reword, meaning change, split, merge, rename, retire); **S9 in full** (finding dependents, who judges per kind, outcomes, record, undecided state, what Lynkeus enforces); which kadmos decisions are revised or extended and which stay; what is asked of Lynkeus, separated into "already seen in kadmos's own specs" vs "new capability"; the agent arrangement (roles, what each decides/writes/reads, owner contact, tools, lean vs full profile), note-writing mechanics, curation; migration order with the `domain_model.md` bridge; **worked examples** — one complete requirement note and one term/concept note with frontmatter and prose with woven Obsidian links, the homonym "account" in billing and identity, one supersession with the S9 judgement on a third note; a walk through S1–S9; advantages; drawbacks that remain after synthesis; what would make it fail; what is unverified. Record each candidate's lineage (which planner elements it uses).
6. **A comparison table** of the consolidated candidates against the comparison characteristics of `01_goals.md`, filled with observations (what happens in the scenario), not scores, plus the two costs three planners said the characteristics miss: notes per item, and repointing/revalidation effort after a change. Do not rank and do not recommend — review and acceptance are separate stages.
7. **Flip conditions and unknowns** that could change the picture (Lynkeus capabilities; Obsidian's handling of `.` and `~` in basenames, alias completion, links into the graveyard; frequency of rewords vs meaning changes; whether hooks can guard an external vault on the work/lean profile; the D-007 cases in the unreadable descendant vaults), and for each, which candidates it affects and the cheapest way to find out.
8. **Questions for the owner** that genuinely separate the candidates (few, each with what turns on it).

Write the result to `/home/user/devbox-setup/research_notes/Kadmos spec design/03_consolidated_candidates.md` (English). Mark fact (with path), planner claim (with planner and candidate), research finding and your own inference throughout.

Final message to me: the file path, each consolidated candidate in four or five lines with its lineage, the main axes separating them, the synergies that worked and the combinations that failed, what is tentative, what you could not do.
````

## 20. Agent: Review 1 distinctions and facts

- time: 2026-12-06T15:15:27.142Z

````text
You are review agent 1 (stage 3 of 4) in a multi-agent design study. You review five consolidated design candidates independently of their author. A second reviewer covers strategic coherence (STR.18) and the improvement loop (E.23) in parallel; your lens is **FPF A.7 (Distinction — the Clarity Lattice) plus factual conformance with kadmos and devbox-setup**. Your findings go back to the author for one revision round, then to an acceptance agent.

**Read first, in full:**
- `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md` — the question, the owner's verbatim statements, material and paths, FPF locations, rules for every agent. Section 7 is the latest owner ruling: landed bodies stay immutable; the only admitted change to a landed note is repointing its links to successors; repointing is the occasion of a judgement on whether the note is still valid (scenario S9).
- `/home/user/devbox-setup/research_notes/Kadmos spec design/01_goals.md` — goals G1–G10, protected conditions, tensions, scenarios S1–S8, comparison characteristics (conformance with accepted decisions is a gate), what makes a candidate whole.
- `/home/user/devbox-setup/research_notes/Kadmos spec design/03_consolidated_candidates.md` — the object of review (≈1,700 lines; read all of it): the shared base and five candidates KN (Kept numbers), NE (Named editions), IS (Items and statements), DF (Domain folders), CP (Capability passages).

The four planner files `02_planner_*.md` in the same folder are background; open them only to check whether the synthesis lost or distorted something.

## Method

1. Read **A.7** in the vendored FPF (`/home/user/devbox-setup/roles/devbox/files/dot_ai/skills/fpf-thinking/references/FPF-Spec.md`, line 26512: Solution 5.1–5.10, Conformance Checklist at 26728, anti-patterns at 26768, practitioner one-page review at 26850; lines are long — read by line range, do not load the file). Apply it to each candidate and to the shared base. For this subject the distinctions that matter are: note (carrier/file) vs statement (claim) vs item (what persists across successors) vs concept vs term (designation) vs sense in a domain vs identifier vs basename vs path vs link target vs display text; a kind declared in the vault spec vs a note of that kind; a relation asserted in prose vs a frontmatter field vs a derived mirror; a requirement vs a goal vs an acceptance example vs a check vs evidence that it holds; a decision record vs a specification statement; role vs agent definition vs the model session holding the role vs a skill (method description) vs a run (work); a rule Lynkeus checks vs a rule a role is asked to follow; design-time description vs run-time occurrence; "superseded" vs "ended" vs "wrong"; validity of a note vs currency of its links. For each conflation found: quote the passage (section and line), say which two things are merged, what breaks in which scenario because of it, and the repair.
2. **Check the facts each candidate rests on against the repositories** (read-only): `/home/user/kadmos` (`.vault-spec.txtpb`, `standards/kadmos-links.md`, `standards/landed-note-lifecycle.md`, `standards/note-mutation-and-retention.md`, the decisions each candidate cites or claims to keep/extend — D-005, D-006, D-007, D-015, D-020, D-042, D-043, D-054, D-056, D-061, D-062, D-064, D-065 — in `decisions/` or `graveyard/`, `vocabulary/`, templates) and `/home/user/devbox-setup/roles/devbox/files/dot_ai/` (the agents and skills a candidate changes, `roles/devbox/defaults/main/core.yml` for the lean exclude list). Verify in particular: what exactly is editable in a landed note today (frontmatter? `aliases`?) and whether a candidate's "labels in editable frontmatter" or "stored pointer" or "derived mirror field rewritten by script" is consistent with it and with the owner ruling; whether each claimed "extension of D-062 point 3" matches what D-062 says; whether D-042 (identity and paths permanent) and burial into `graveyard/<yyyy>/<mm>/` are compatible with "the id expands to the path by rule" in NE/IS/DF/CP (what is the path of a buried edition, and does a link to it still resolve?); whether D-043/D-056 (one home per kind) admits each candidate's domain carrier; whether D-020 (no manual indexes) admits IS's `stated_by` pointer and any generated vocabulary view; whether D-061 (no tags) and D-006/D-013 (Latin aliases, English) are respected, including the Russian-term case; whether `typed_id` / handle declarations in the root spec can express each proposed grammar; whether wikilinks with `~`, `.`, `#^block` and piped display text are well-formed for Obsidian and for kadmos's own link standard and conformance vectors (`standards/kadmos_links_vectors.txtpb`); whether the agent-side claims match the agent files (what the TPM, domain_expert, domain_modeller do today; which consumers read `domain_model.md`; what lean excludes).
3. **Check wholeness and the worked examples**: does each candidate contain every item of the "whole candidate" definition; do its example notes actually obey its own rules (id grammar, path, frontmatter fields, link placement woven into the sentence, one statement per note where claimed); does its S9 walk-through answer all the points in brief §7 (how dependents are found, who judges, three outcomes, the record, the undecided state, what Lynkeus enforces); do the S1–S9 walks contradict the candidate's own rules anywhere.
4. Check the **shared base and the comparison table**: are the observations in the table supported by the candidate texts; is anything asserted as a fact that is an untested assumption (Lynkeus capabilities, Obsidian behaviour, hooks on an external vault); was any planner drawback silently dropped in synthesis.

## What to produce

Write `/home/user/devbox-setup/research_notes/Kadmos spec design/04_review_1_distinctions_and_facts.md` (English):

- **Findings**, numbered `R1-F<n>`, each with: candidate(s) or "shared base"; severity — *blocking* (breaks an accepted decision that the owner did not open, contradicts the owner ruling, or makes a goal unreachable), *serious* (a conflation or factual error that changes the comparison), *minor*; the evidence (quote + location, and the repository path and passage that confirms or refutes); what breaks in which scenario; the repair you propose, or "no repair within this candidate" if you see none.
- **Per candidate**: a short verdict on conformance with the gate (accepted decisions other than the opened D-015 clause and the D-062 extension), the list of its unverified assumptions with how load-bearing each is, and whether its examples are internally consistent.
- **Facts you established** that the author did not have (e.g. what is and is not editable in a landed note, what the root spec can declare), with paths — these help every candidate.
- **What you could not check.**

Be exact and unsparing; do not rewrite the candidates and do not rank them. Mark what you verified in files versus what you infer.

Final message to me: the file path, the blocking and serious findings per candidate in one line each, the facts you established, what you could not check.
````

## 21. Agent: Review 2 strategy and quality

- time: 2026-12-06T15:15:58.141Z

````text
You are review agent 2 (stage 3 of 4) in a multi-agent design study. You review five consolidated design candidates independently of their author. A first reviewer covers distinctions (A.7 in depth) and factual conformance with the repositories in parallel; your lens is **FPF STR.18 (Connect Strategic Reasoning — the strategizing mantra) and E.23 (Quality Improvement Loop Method)**, with A.7 as a standing discipline on your own text. Your findings go back to the author for one revision round, then to an acceptance agent.

**Read first, in full:**
- `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md` — the question, the owner's verbatim statements, material and paths, FPF locations, rules for every agent. Section 7 is the latest owner ruling: landed bodies stay immutable; the only admitted change to a landed note is repointing its links to successors; repointing is the occasion of a judgement on whether the note is still valid (scenario S9).
- `/home/user/devbox-setup/research_notes/Kadmos spec design/01_goals.md` — the systems and their uses, the causal model, goals G1–G10, protected conditions, tensions, scenarios S1–S8, comparison characteristics, the first unsupported dependency.
- `/home/user/devbox-setup/research_notes/Kadmos spec design/03_consolidated_candidates.md` — the object of review (≈1,700 lines; read all of it): the shared base and five candidates KN (Kept numbers), NE (Named editions), IS (Items and statements), DF (Domain folders), CP (Capability passages), with a comparison table, flip conditions and owner questions.

Open the planner files `02_planner_*.md` and the research report (`/home/user/devbox-setup/reports/Спецификация и онтология в Kadmos.md`) only where you need the evidence behind a claim.

## Method

Read each pattern's Problem frame, Solution and Conformance Checklist in the vendored FPF (read by line range; lines are long; do not load whole files):

- **STR.18** — `/home/user/devbox-setup/roles/devbox/files/dot_ai/skills/fpf-thinking/references/DPFs/Management DPF Suite/STRATEGY-PRINCIPLES-FRAMEWORK.md`, line 354 (Solution at 382, 4.1 "jointly defensible answer and a selective return", checklist at 434, anti-patterns at 443). For each candidate follow the chain *strategic question → worthwhile contribution → explained way → feasible contributions and means → justified choice and commitment → realization, use and renewed questions*, starting from whichever link is consequential:
  - **Worthwhile contribution**: which difference does this candidate make, for which named user (owner in Obsidian; an agent session reading raw text; the engineer and reviewer agents; Lynkeus), on which cause from the causal model? Is any attractive mechanism (composite ids, item roots, one kind, passages, a skill-held posture) standing in for a contribution it has not been shown to make — "a technology list standing for a strategy"?
  - **Explained way**: does the candidate explain how its parts actually produce the outcome in S1–S9, or does it name the outcome? Where is the explanation missing a step?
  - **Feasible contributions and means**: what does it need that does not exist or is not known to exist — Lynkeus capabilities (separate what kadmos's own specs already use from new ones), Obsidian behaviours, hooks able to guard a vault outside the repository on the work/lean profile, scripts, a renamed or new agent, the owner's time for S9 judgements, the D-007 cases in descendant vaults that could not be read. Are the same scarce means promised twice (e.g. the main session as product-judgement holder AND orchestrator AND S9 judge; `domain_modeller` as author, maintainer and curator)? Count the simultaneous claims.
  - **Justified choice**: compare each candidate with its serious alternatives at the same scope — including "keep today's handles and only add kinds" and "change only the agents" — on what it displaces and what it costs to keep later options open. Which candidates foreclose a later move (e.g. putting the domain in an id forecloses re-cutting domains; minting no counters forecloses citing by number) and which keep it open?
  - **Commitment vs preparation**: which parts of each candidate could be adopted as a bounded, reversible preparation that informs the choice (a writing standard for woven links; the repoint rule; one kind tried on one real project) and which are one-way doors once notes land (identifier grammar, home layout, kind names — landed paths and ids are permanent under D-042)? Order them.
  - **Selective return**: when a premise changes (Lynkeus cannot do X; Obsidian mishandles `~`; the owner rules that frontmatter labels count as content), which parts of the candidate are defeated and which survive?
- **E.23** — FPF-Spec.md line 123234 (Quality Improvement Loop Method: read its Problem frame, Solution and checklist). Use it for what it is: improving the quality of the candidates as work products through a loop of observed defect → located cause → targeted change → re-check, not a general critique. For each candidate and for the shared base: what observable defects does it have against the comparison characteristics and the "whole candidate" definition; what in its construction causes each; what is the smallest change that removes it without importing another candidate's cost; how would the re-check be made on which scenario. Also apply it one level up, to the design practice being proposed: once adopted, how would the owner notice that the chosen form is not working (terms still drifting, links still trailing, S9 judgements piling up unjudged, agents inventing ids), what is the first signal, who sees it, and does the candidate provide that loop or leave it to chance?
- **A.7** (FPF-Spec.md line 26512; one-page review at 26850) on your own findings: do not merge a recommendation with an authorization, a preparation with adoption, a goal with a metric, a role with its holder.

Also judge three things the planners themselves flagged: (a) the comparison characteristics do not count notes per item nor repointing/revalidation effort after a change — assess the candidates on these explicitly using the brief's S9 and a plausible rate of change (state your assumption); (b) the agent arrangement is nearly independent of the vault form — say which arrangement fits which form and where a pairing in the candidates is accidental; (c) the owner's statements that the specification is kept "в формате коротких заметок" and that notes must read as coherent prose with woven links — check each candidate against both, in the worked examples themselves.

## What to produce

Write `/home/user/devbox-setup/research_notes/Kadmos spec design/04_review_2_strategy_and_quality.md` (English):

- **Findings**, numbered `R2-F<n>`, each with: candidate(s) or "shared base"; severity — *blocking* (the candidate cannot deliver a must-goal, or depends on a means that is known not to exist), *serious* (changes the comparison or hides a one-way door), *minor*; the evidence (quote + location); the STR.18 link or E.23 step it comes from; what follows in which scenario; the smallest repair, or "no repair within this candidate".
- **Per candidate**: the STR.18 chain in six or seven lines with its weakest link named; its one-way doors and its reversible preparations; the simultaneous claims on scarce means; its cost per change under your stated rate assumption; the defects that a revision could remove versus those intrinsic to the candidate.
- **Across candidates**: which are jointly defensible as whole alternatives and which are dominated after repair; a proposed **order of commitment** common to all (what can be decided and tried first at low regret, what must wait for which observation); the cheapest observations that would most change the comparison, in order.
- **What you could not assess.**

Do not rank for the owner and do not rewrite the candidates — acceptance is a separate stage. Mark what is evidenced in the files versus your inference.

Final message to me: the file path, the blocking and serious findings per candidate in one line each, the proposed order of commitment, the observations that would most change the comparison, what you could not assess.
````

## 22. SendMessage: message to a29164a57abba3bf4

- time: 2026-12-06T15:29:35.474Z

````text
Orchestrator: both reviews are in — revise the consolidated candidates once (FPF E.23: observed defect → located cause → targeted change → re-check), then the result goes to acceptance. Read both review files in full: `/home/user/devbox-setup/research_notes/Kadmos spec design/04_review_1_distinctions_and_facts.md` (R1-F1..F20 plus per-candidate findings, and its section 1 "facts established" with repository paths) and `04_review_2_strategy_and_quality.md` (R2-F1..F30, the order of commitment, the cheapest observations).

Write a NEW self-contained file `/home/user/devbox-setup/research_notes/Kadmos spec design/05_revised_candidates.md` (leave `03_consolidated_candidates.md` untouched as the record). The acceptance agent will read only the brief, the goals, the two reviews and this file, so it must stand alone — but make it tighter than version 1: state the shared base once, then each candidate as what is specific to it.

Requirements for the revision:
1. **A disposition table for every finding** of both reviews: accepted and repaired (where, how), accepted and not repairable within the candidate (stays as a named drawback), or rejected with your reason and evidence. No finding may be silently dropped. Re-check each repair on the scenario the reviewer named.
2. **Adopt the facts review 1 established** and rebuild on them: all frontmatter of a landed note is editable today and frontmatter links may already be repointed, so only the body-link repoint is new; D-062's own overturn sentence ("a link whose rewritten target changes what the sentence around it says") is the S9 test; wikilinks are basename links so burial does not break them; a `kadmos://` address never contains the retention root; D-006 limits aliases to Latin letters, digits, hyphen and underscore and fixes the first-alias format — so composite ids with `.` / `~` cannot live in `aliases` and need the declared-field-with-pattern precedent of `external-feature-requirement` or another D-006-safe carrier (or an explicit, argued revision of D-006 — the owner opened D-015's identifier clause, say plainly if a candidate needs D-006 opened too); an open question is answered by a `decision`, there is no answer kind; one home per kind (D-043 clause 4); kadmos overrides single clauses without superseding a decision (D-041 over D-028) — use that idiom to state precisely which clause of which decision each candidate overrides (the repoint rule lifts D-062 point 3 and touches `standards/kadmos-links.md` and D-064 clause 3; it does not "extend" them); the descendants already hold landed `INV-00017`→`INV-00035`, `SC-…`, nomos `INV-00007-…`, `SPEC-00003-…#^block`, `TERM-00042-…` — every candidate must say what happens to those landed ids and whether its own "fails if" condition is thereby already observed; subagents cannot start subagents — name who starts each S9 judging run; `consistency_checker` is the agent-library auditor with Bash; `/techne-spec` does not exist.
3. **Resolve the two readings of the owner ruling consistently** (R1-F3, R2-F5): the ruling's words are "меняться могут только ссылки на другие заметки". Take the strict reading as the default for the *body*; for frontmatter state exactly which fields each candidate writes after landing and why that is admissible under today's rules, and turn what remains uncertain into one precise owner question. Remove "pin to buried text" as an outcome unless you can square it with D-064 (R1-F4). Restate the statement/record split as a uniform permission with a per-kind obligation to judge (R1-F5). Fix the S9 "found" rule (R1-F6) and the "OQ-007 is still open" sentence in landed bodies (R1-F7).
4. **Add the reference row K0** review 2 asked for (R2-F1): today's handles, new kinds only as far as needed, the prose-link standard, the repoint rule with the S9 judgement, nothing derived, no helper script beyond what kadmos already has — the smallest thing that could work, so the owner sees what each larger candidate buys over it.
5. **Factor the agent arrangement out of the vault forms** (R2 "arrangement is nearly independent", R2-F26): present the arrangements as a separate, small set of options (main-session posture under a skill with an independent challenger run; a `product_manager` agent; a merged analyst), each with its claims on scarce holders counted (R2-F8, R2-F14), its lean-profile behaviour, who starts the S9 runs, and which vault forms it fits or does not fit. Then each vault-form candidate names its default arrangement and what changes if another is chosen.
6. **Charge the costs the reviews found missing** to every candidate on the same footing: the helper script as a second implementation of Lynkeus's job with a retirement rule (R2-F2); who performs "landing" and the landing gate on the work profile where the vault is outside the repository (R2-F3) — work S9 on lean; code-anchor edits in the product repository per change (R2-F4, R2-F28); derived mirror fields doubling repoints (R2-F9) — keep them only if a consumer is named; notes per item and repoint/revalidation effort per change under review 2's stated rate assumption, marked as assumption; the missing per-goal G1–G10 row for each candidate (review 1); the four planner drawbacks dropped in synthesis (the Russian-term case T13, Lynkeus refusing non-handle aliases, product judgement loading the main context, a spec file per domain).
7. **Be honest about survivors.** For each of KN, NE, IS, DF, CP say after repair whether it still stands as a whole alternative, stands only if a named owner answer or observation goes its way (CP: R2-F27 is blocking against "в формате коротких заметок" unless the owner lifts it; IS: R1-IS-2/R2-F18 root that can never be reworded; DF: R1-DF-1, R2-F23..25), or is dominated — and by what. Do not rescue a candidate by importing another's cost. You may merge or drop candidates if the repairs make two of them the same thing; say so.
8. Keep, updated: the worked example notes for each surviving candidate (they must now obey D-006 and the candidate's own rules — re-check them line by line), the S1–S9 walks, the comparison table with observations, the order of commitment (take review 2's proposal as the starting point and correct it), flip conditions with cheapest tests, and the owner questions reduced to those that still separate the survivors.
9. A.7 one-page review on the revised text, and still no ranking and no recommendation.

Final message to me: the file path; per candidate (and K0) its status after repair in three or four lines; the arrangement options; which findings you rejected and why; what remains unverified.
````

## 23. Agent: Stage 4 acceptance

- time: 2026-12-06T15:45:53.841Z

````text
You are the acceptance agent (stage 4 of 4) in a multi-agent design study. You are independent of the planners, the synthesis author and the reviewers. Your task: decide which design candidates are acceptable to put before the owner, and prepare the **top three whole options with their advantages and drawbacks** — the owner asked for exactly that ("Далее предлагаешь мне топ 3 вариантов с их плюсами и минусами"). The owner chooses; you do not choose for them, and nothing is implemented.

**Read first, in full:**
- `/home/user/devbox-setup/research_notes/Kadmos spec design/00_owner_brief.md` — the question, the owner's verbatim statements (authoritative), the orchestrator's reading, material and paths, FPF locations, rules. Section 7 is the latest ruling: landed bodies stay immutable; only links to other notes may change, to bring the note up to date and to decide whether it is still valid in the new context (three linked notes, two revised and buried — is the third still current?).
- `/home/user/devbox-setup/research_notes/Kadmos spec design/01_goals.md` — goals G1–G10 with priorities, protected conditions, tensions, scenarios S1–S8 (+S9), comparison characteristics (conformance with accepted decisions is a gate).
- `/home/user/devbox-setup/research_notes/Kadmos spec design/05_revised_candidates.md` — the object of acceptance (≈1,600 lines; read all): adopted facts, shared base, arrangement options A1/A2/A3, the reference row K0, candidates KN, NE (NE-w / NE-n), IS′, DF′, CP′, cost tables, disposition of every review finding, order of commitment, flip conditions, owner questions.
- `/home/user/devbox-setup/research_notes/Kadmos spec design/04_review_1_distinctions_and_facts.md` and `04_review_2_strategy_and_quality.md` — to check that the revision actually repaired what it says it repaired, and that its three partial rejections hold.

Use the kadmos and devbox-setup repositories (read-only) to spot-check any claim your verdict turns on.

## Method (set by the owner for acceptance: A.7 and STR.18)

Read each pattern's Problem frame, Solution and Conformance Checklist in the vendored FPF by line range (lines are long; do not load whole files):
- **A.7** — `/home/user/devbox-setup/roles/devbox/files/dot_ai/skills/fpf-thinking/references/FPF-Spec.md` line 26512; conformance checklist at 26728; practitioner one-page review at 26850. Acceptance test: in each candidate that you pass, note / statement / item / concept / term / identifier / file name / path / link target / display text, kind / note of a kind, role / agent definition / session / skill / run, rule checked by a tool / rule asked of a role, and recommendation / authorization / realization are kept distinct, and its worked examples obey its own rules. A candidate with a remaining conflation that changes what happens in a scenario is not accepted until you state the repair as a condition.
- **STR.18** — `/home/user/devbox-setup/roles/devbox/files/dot_ai/skills/fpf-thinking/references/DPFs/Management DPF Suite/STRATEGY-PRINCIPLES-FRAMEWORK.md` line 354 (Solution 382, checklist 434, anti-patterns 443). Acceptance test: each option you put forward connects a worthwhile contribution (for a named user, on a cause from the causal model) to an explained way and to means that exist or are named as missing; whole alternatives are compared at the same scope including displaced work and the cost of keeping later options open; a useful preparation is not presented as adoption; one-way doors (identifier grammar, home layout, kind names — landed ids and paths are permanent) are separated from reversible steps; a changed premise reopens only what depends on it.

## Points you must weigh explicitly

1. **Fidelity to the owner's own words**, which outrank any agent's preference:
   - the owner invited *composite ids "as in FPF", which can be expanded into a file path in kadmos*, and said numeric counters are justified for some kinds (DECISION / INV etc.) and superfluous for others, and that "термы со счётчиками недостаточны/неудобны"; counters will be minted by Lynkeus automation. The revision moved composite ids out of `aliases` into a `spec_id` field and restricted separators to `_` and `-` (`billing_account_2`, `REQ-12_2`) solely to avoid opening kadmos D-006 (alias character set), which the owner did not mention. Judge whether that is a sound protection of an accepted decision or an over-cautious distortion of what the owner asked for: the owner opened D-015's identifier discipline for revision and extension and is the author of D-006; an option that asks the owner to open D-006's character set so that FPF-like ids (`billing.account`, `REQ.12`, with a readable separator) can be the first alias, the basename, the wikilink target and the path may be closer to the request. Lay out both forms where it matters and say what each costs; do not silently pick one.
   - notes are units of meaning in an Obsidian vault, read by humans and agents; links inside one instance are Obsidian links woven into the prose, not trailing in parentheses;
   - the specification is kept "в формате коротких заметок";
   - a product-manager capability stays (requirements formulation, strategy, metrics); the TPM may be replaced by something more general;
   - changes to kadmos are made directly (not as feature requests) and to the agents.
2. **The gate**: conformance with accepted kadmos decisions other than those the owner opened. For each option list precisely which clause of which decision it overrides (kadmos's own idiom is a later decision taking precedence over a single clause) and whether the owner has opened it, has implicitly opened it, or must be asked.
3. **What is already landed in descendant vaults** (`INV-00017`→`INV-00035`, `SC-…` in daidalos; `INV-00007-…`, `SPEC-00003-…#^block`, `TERM-00042-…` in nomos, per review 1's facts): landed ids and paths are permanent, so every option must coexist with them. Check each option's story.
4. **S9** — the owner's latest and most specific requirement: for each option, is the path from "two notes revised" to "the third is judged, the judgement is recorded, the undecided state is visible, Lynkeus or a hook enforces it" complete in both profiles, and who performs each step?
5. **Feasibility now vs later**: what each option needs from Lynkeus (not yet adopted here; its capabilities were not read), from Obsidian (untested: `.`/`~`/`_` in basenames, alias completion, property backlinks), and from hooks on a vault outside the repository (work profile). An option whose must-goal rests on an unverified means is put forward only with that dependency named and the cheapest test stated.
6. **Options are wholes**: a vault form plus an agent arrangement plus an order of commitment. The arrangements A1/A2/A3 are nearly independent of the form; pair each form with the arrangement that fits the owner's statements best, and say what the alternative pairing would change. If the honest top three are "the same form at different weights" or "one form with a staged path to another", say so rather than manufacturing diversity; if a hybrid of the revised candidates is clearly better than any of them and is fully described by parts already reviewed, you may put it forward, naming its parts and stating that the combination itself was not reviewed.
7. **Rejected candidates**: say for each candidate not in the top three why (dominated by what, blocked by which owner statement or decision, or conditional on which answer), so the owner can overrule you.

## What to produce

Write **in Russian** (keep identifiers, file names, field names, decision ids and FPF pattern ids in their original form) `/home/user/devbox-setup/research_notes/Kadmos spec design/06_acceptance.md`, addressed to the owner, self-contained, readable without the other files:

1. **Вердикт приёмки** по каждому кандидату (K0, KN, NE-w, NE-n, IS′, DF′, CP′) и по вариантам расстановки агентов (A1, A2, A3): принят / принят с условием / не принят, с причиной в одну-две строки и ссылкой на находку ревью или решение kadmos.
2. **Топ-3 целых варианта.** Для каждого, в одинаковом порядке:
   - название и суть в трёх-четырёх предложениях;
   - как выглядит на практике: ключ и путь к файлу для требования, инварианта, термина/понятия, решения; одна короткая заметка-пример целиком (frontmatter + текст со ссылками, вплетёнными в предложения); омоним «account» в двух доменах; что происходит по шагам в сценарии S9;
   - что меняется в kadmos: виды заметок, правила ключей, какие пункты каких решений пересматриваются и открыл ли их владелец;
   - что меняется в агентах: кто держит продуктовое суждение и как доходит до владельца, что с `technical_product_manager`, `domain_expert`, `domain_modeller`, где живёт механика записи заметок, кто курирует, как работает lean-профиль;
   - плюсы;
   - минусы и что остаётся нерешённым;
   - необратимые шаги («двери в одну сторону») и что можно попробовать обратимо до них;
   - от чего зависит: Lynkeus, Obsidian, хуки, ответы владельца — и самая дешёвая проверка для каждого пункта.
3. **Сравнительная таблица топ-3** по характеристикам из `01_goals.md` плюс две добавленные ревью (число заметок на элемент; объём перенаправления ссылок и суждений после изменения), наблюдениями, а не баллами.
4. **Что общее для всех трёх и может быть принято первым** при любом выборе (порядок принятия, начиная с обратимого).
5. **Вопросы владельцу**, которые реально разделяют варианты — немного, каждый с тем, что от ответа зависит.
6. **Что не проверено** и на чём держатся оценки (Lynkeus, Obsidian, хуки не запускались; хранилища-потомки не читались; частоты изменений — допущение).
7. Краткая отметка о приёмочной проверке по A.7 и STR.18: что именно проверено и что изменило.

Не выбирай за владельца. Если считаешь один вариант предпочтительным, выскажи это отдельной, явно помеченной строкой с основанием, и назови условие, при котором предпочтение меняется.

Final message to me (in Russian): путь к файлу; вердикты одной строкой каждый; топ-3 по четыре-пять строк на вариант с главными плюсами и минусами; вопросы владельцу; что не проверено.
````

## 24. Agent: Trim review: research layer

- time: 2026-12-06T19:45:25.024Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly (above all: do not restate; write maps, not accounts).

You are a reviewer in the first step of the trim run (review of the current documents, by FPF A.7, STR.18 and E.23 — read each pattern's Solution and Conformance Checklist at the locations in the brief). Two other reviewers cover the rest of the corpus in parallel.

**Your scope — the research layer (9 files, ≈80,000 words), read every file in full:**
- `/home/user/devbox-setup/reports/Спецификация и онтология в Kadmos.md`
- `/home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/` — `kadmos_entity_model.md`, `current_agents_and_artifacts.md`, `fpf_patterns.md`, `req42_and_requirements_templates.md`, `requirements_as_linked_notes.md`, `glossary_ontology_evolution.md`, `identifier_schemes.md`, `product_vs_spec_writer_roles.md`

For orientation only (do not map them): `/home/user/devbox-setup/research_notes/README.md` and `/home/user/devbox-setup/research_notes/Kadmos spec design/06_acceptance.md` — they show which research content the design actually ended up using.

**What to find**
- **E.23** (observed defect → located cause): every place where the same finding is stated in more than one file or more than once in one file (report vs note; overlapping strands — kadmos identifiers in `kadmos_entity_model.md` and `identifier_schemes.md` part A; the agents in `current_agents_and_artifacts.md` and `product_vs_spec_writer_roles.md` part A; OpenSpec and spec tools in two notes; ADR/decision records; the Takeaway / Findings / Inferences / Gaps structure repeating a point inside one file), metatext about the research process, and text that serves none of the uses U1–U5.
- **STR.18**: for each section, which receiving use (U1–U5) it actually serves, and whether the design run used it (cited in the goals, planners, reviews or acceptance) or it is unused preparation. Unused does not mean worthless: say whether a later use (U3 implementation, U4 audit) still needs it.
- **A.7**: statements whose status is merged or wrong — a finding tagged as read that is only a search summary or recall, an inference written as a fact, a claim later corrected by the design run (for example anything about kadmos links, D-065, D-006, what is editable in a landed note, `TERM-00042`, nomos) that still stands uncorrected here.

**What to write** — one file, `/home/user/devbox-setup/research_notes/_trim/01_review_research_layer.md`, tables only:

1. **Section map**, one row per `##`-level section (or smaller where a section is mixed): `file` | `section (heading, line range)` | `words` | `kind` (unique finding / restates X / evidence table / method-trail / gaps list / inference) | `uses` (U1–U5 or none) | `used by design run?` (yes: where / no) | `canonical home if restated` (file § heading) | `verdict` (keep / keep shortened / replace by link / cut) | `reason` in a few words.
2. **Duplicate clusters**: each repeated finding once — an id `DR-n`, the places it appears (file § heading), which place should be its single home and why.
3. **Unique content at risk**: findings that exist in exactly one place and are needed by a named use — these must survive any cut.
4. **Stale or mis-tagged statements**: location | what is wrong | what corrects it (file § heading or repository path).
5. **Totals**: words per verdict class per file, so the planner can see how much each file would shrink.

Do not propose a target structure for the corpus — that is the next step. Do not rewrite anything.
````

## 25. Agent: Trim review: design upstream

- time: 2026-12-06T19:45:40.024Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly (above all: do not restate; write maps, not accounts).

You are a reviewer in the first step of the trim run (review of the current documents, by FPF A.7, STR.18 and E.23 — read each pattern's Solution and Conformance Checklist at the locations in the brief). Two other reviewers cover the rest of the corpus in parallel.

**Your scope — the upstream design layer (7 files, ≈91,000 words), in `/home/user/devbox-setup/research_notes/Kadmos spec design/`, read every file in full:**
`00_owner_brief.md`, `01_goals.md`, `02_planner_A_identity_first.md`, `02_planner_B_prose_first.md`, `02_planner_C_meaning_first.md`, `02_planner_D_agents_first.md`, `03_consolidated_candidates.md`

For orientation only (do not map them): `05_revised_candidates.md` and `06_acceptance.md` in the same folder and `/home/user/devbox-setup/research_notes/README.md` — they show what survived downstream. `05` was written as a full replacement of `03`; `03` absorbed the twelve planner candidates into five.

**What to find**
- **E.23** (observed defect → located cause): every statement that appears in more than one of these files or more than once in one file — the shared base each planner re-derived; per-candidate repeats of the same kinds, relations, repoint rule, Lynkeus asks, agent arrangement, migration bridge; scenario walks S1–S9 repeated per candidate where only one or two decision axes change the outcome; goals, tensions and owner statements retold by planners; worked example notes that differ only in an identifier; metatext about the process. Tie each cluster to the cause numbers 1–6 in the brief where it fits.
- **STR.18**: for each section, which receiving use (U1–U5) it serves now that the run is over. In particular: which planner content was carried into `03`/`05`/`06` (so the planner copy is trail), which planner content was **not** carried forward and exists only here (ideas dropped in synthesis, drawbacks, rejected combinations, examples, measurements such as the wikilink counts) and whether U3 or U4 still needs it; which parts of `03` are not in `05`.
- **A.7**: statements whose status is merged or wrong — a candidate described as if decided, a planner inference stated as fact, anything contradicted by the later owner ruling (brief § 7 of `00_owner_brief.md`), by review facts or by the acceptance (for example claims about what D-006, D-062, D-064, D-065 say, about what is editable in a landed note, about `aliases`, about extending mutation modes), and any candidate feature that was later removed (pin outcome, mirror fields, `lineage`, `confirmed_under`, `anchors_kept`, label aliases) but still reads as live here.

**What to write** — one file, `/home/user/devbox-setup/research_notes/_trim/01_review_design_upstream.md`, tables only:

1. **Section map**, one row per `##`-level section (or smaller where a section is mixed): `file` | `section (heading, line range)` | `words` | `kind` (owner statement / goal / decision axis / candidate description / shared base / scenario walk / worked example / drawback / measurement / method-trail / metatext) | `uses` (U1–U5 or none) | `carried forward to` (file § heading, or "nowhere") | `verdict` (keep / keep shortened / replace by link / cut) | `reason` in a few words.
2. **Duplicate clusters**: each repeated statement once — an id `DU-n`, the places it appears (file § heading), the brief's cause number, which place should be its single home and why.
3. **Unique content at risk**: content that exists only in these files, was not carried forward, and is needed by a named use — it must survive any cut. Be thorough here: this is the list that prevents loss.
4. **Stale or superseded statements**: location | what is wrong or superseded | what corrects it (file § heading).
5. **Decision axes actually present**: the independent axes on which the twelve + five candidates differ, each with the list of values and where each value is best stated (file § heading) — a pointer table, no descriptions.
6. **Totals**: words per verdict class per file.

Do not propose a target structure for the corpus — that is the next step. Do not rewrite anything.
````

## 26. Agent: Trim review: design downstream

- time: 2026-12-06T19:45:56.343Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly (above all: do not restate; write maps, not accounts).

You are a reviewer in the first step of the trim run (review of the current documents, by FPF A.7, STR.18 and E.23 — read each pattern's Solution and Conformance Checklist at the locations in the brief). Two other reviewers cover the rest of the corpus in parallel.

**Your scope — the downstream design layer (5 files, ≈49,000 words), read every file in full:**
- `/home/user/devbox-setup/research_notes/Kadmos spec design/04_review_1_distinctions_and_facts.md`
- `/home/user/devbox-setup/research_notes/Kadmos spec design/04_review_2_strategy_and_quality.md`
- `/home/user/devbox-setup/research_notes/Kadmos spec design/05_revised_candidates.md`
- `/home/user/devbox-setup/research_notes/Kadmos spec design/06_acceptance.md`
- `/home/user/devbox-setup/research_notes/README.md`

For orientation only (do not map it): `03_consolidated_candidates.md` in the same folder — the version the reviews examined and `05` replaced.

`06_acceptance.md` is the document the owner is reading (one third through; stopped at § 2.0, the paragraph "Три написания составного идентификатора", line 137) and will send questions about. Treat its content, the questions В1–В6 and that reading position as protected: map it with extra care, at paragraph level in §§ 0–2.0 and § 5.

**What to find**
- **E.23** (observed defect → located cause): every statement that appears in more than one of these files or more than once in one file — a review finding that also lives as a row of the disposition table in `05` and again as repaired text in `05`; the facts established by review 1 re-listed in `05` § 1; the shared base and the S9 procedure retold in `05` and again in `06`; candidates described in `05` and again in `06` § 2; the three variants in `06` § 0, § 2, § 3 and again in the README; the questions В1–В6 in `06` § 5 and in the README; "what is not verified" lists in four places; quotes of `03` inside the reviews; metatext about the process and about the documents themselves. Tie each cluster to the cause numbers 1–6 in the brief where it fits.
- **STR.18**: for each section, which receiving use (U1–U5) it serves. Which review findings are fully spent (repaired, nothing left to act on), which still bind (an unrepaired drawback, an unverified dependency, an owner question, a condition of acceptance), and which facts established by review 1 are needed by U3/U4 as a standing reference. In `05`: what is still needed once `06` exists (the full specification of each surviving form and of arrangements A1–A3, cost tables, order of commitment, flip conditions with tests) versus what `06` superseded or corrected.
- **A.7**: statements whose status is merged or wrong — a recommendation reading as a decision, a preference reading as a verdict, a conditional acceptance without its condition, a claim that `06` corrected but that still stands in `05` (for example `TERM-00042` as a fact about nomos; "`_` instead of `.` to avoid opening D-006"; "the working record stays outside the vault"), a number that rests on review 2's assumed rate without its `[A]`/`[Д]` mark, and any disagreement between `06` and the README.

**What to write** — one file, `/home/user/devbox-setup/research_notes/_trim/01_review_design_downstream.md`, tables only:

1. **Section map**, one row per `##`/`###`-level section (paragraph level in `06` §§ 0–2.0 and § 5): `file` | `section (heading, line range)` | `words` | `kind` (verdict / option description / worked example / S9 procedure / finding / established fact / disposition row / cost / order of commitment / owner question / unverified item / method-trail / metatext) | `uses` (U1–U5 or none) | `also stated in` (file § heading) | `verdict` (keep / keep shortened / replace by link / cut) | `reason` in a few words.
2. **Duplicate clusters**: each repeated statement once — an id `DD-n`, the places it appears, the brief's cause number, which place should be its single home and why. Where `06` and `05` both hold it, say which is correct if they differ.
3. **Findings ledger**: every finding of both reviews in one row — id | spent / still binding (as what: drawback, dependency, owner question, condition) | where its live consequence is stated today (file § heading). No finding text.
4. **Unique content at risk**: content that exists only in one of these files and is needed by a named use — it must survive any cut.
5. **Stale, corrected or contradictory statements**: location | what is wrong | what corrects it.
6. **Totals**: words per verdict class per file.

Do not propose a target structure for the corpus — that is the next step. Do not rewrite anything.
````

## 27. Agent: Trim goals and cut plan

- time: 2026-12-06T19:56:59.060Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly (above all: do not restate; write maps and decisions, not accounts).

You are the planning agent of the trim run. The review step is done; its three maps are your input — read all three in full:
`/home/user/devbox-setup/research_notes/_trim/01_review_research_layer.md` (section map, clusters DR-1..29, unique content, stale S-1..13),
`/home/user/devbox-setup/research_notes/_trim/01_review_design_upstream.md` (213-row section map, DU-1..39, UQ-1..56, 36 stale rows, 23 decision axes),
`/home/user/devbox-setup/research_notes/_trim/01_review_design_downstream.md` (145-row map, DD-1..28, findings ledger, 33 unique items, 31 stale rows).
Open corpus files (`/home/user/devbox-setup/research_notes/`, `/home/user/devbox-setup/reports/`) only where a map is not enough to decide. The reviewers flagged what they did not read; close those gaps where your plan depends on them (in particular: whether `05` § 9.2 carries every flip-table row of `03` § 9, planner B § 8 and planner D § 7; the mapping of owner questions O1–O12 → Q-A..Q-J → В1–В6; `SPEC-00003` is under `oikos`, not nomos).

## Task

Produce the goals of the cut and an executable cut plan. Use the owner's method; read each pattern's Problem frame, Solution and Conformance Checklist at the locations in the brief.

**Step 1 — goals with justification** (GOALS.7, A.1.STM, C.28.CM), in at most one page: the system being changed is the corpus as a working instrument for uses U1–U5; say what each use needs to find, in how many steps; the causal account of the repetition is in the brief (causes 1–6) — challenge it against the reviewers' clusters (is any cluster not explained by those causes?) and attach each goal to a cause; state the checks by which the result will be judged (for example: every DR/DU/DD cluster has exactly one home after the cut; every unique item UQ/… is reachable; every stale row is corrected or removed; no file restates another; a new session reaches the reading position, the three options and В1–В6 from the README in one step; total words). These checks will be used unchanged by the review and acceptance steps.

**Step 2 — rival target structures** (PSDA.1 plural formulations; B.5.2 keep rivals; C.38 comparable ways to one result; C.32 as architectures: what each file is for and what it links to; C.40 reuse what exists; C.39 fit to the receiving uses). Construct two or three genuinely different structures for the trimmed corpus — for example: (a) keep the stage files, cut each to its unique residue and link upward; (b) reorganise by subject — one home per decision axis, per option, per fact, per open question — with the stage trail reduced to a short log; (c) a minimal live set (decision document, specification of the surviving forms, facts, questions, resume note) with everything else removed to Git history and reachable by commit id. Compare them on the checks of step 1, on the cost and risk of the rewrite itself, and on what each does to the owner's protected reading. Then select one by those stated grounds (C.32.PAD), say what would reverse the selection, and keep the rivals as a five-line record each.

**Hard constraints on every structure**
- `Kadmos spec design/06_acceptance.md` lines 1–137 stay byte-identical (the owner is mid-document at line 137 and will send questions against it); below line 137 its section numbers and headings stay, so that the owner's later references resolve; corrections to `06` that the reviews found necessary (for example Q-D…Q-I cited but defined only in `05`; the three statuses of the KN verdict-record requirement) are made as minimal edits below line 137 or, where they fall above it, as a short corrections note the README points to — never by rewriting the read part.
- The questions В1–В6, the three options, the reading position and the owner's verbatim statements stay findable in one step from `research_notes/README.md`.
- The README must not record the orchestrator's reading as an owner statement (downstream review: lines 41–42 and 83–84).
- Nothing is copied to preserve it: Git commit `6800482` on branch `claude/kadmos-spec-design-research` holds every original; a removed file is referenced by `git show 6800482:<path>`.
- File and folder names with Cyrillic and spaces may be changed if the plan gains from it; every reference must then be updated.
- The corpus stays readable by a person in order and by an agent that loads one file for one question.

**Step 3 — the cut plan for the selected structure**, as tables an executing agent can follow without judgement calls about scope:
1. target file list: path | purpose (one line) | receiving uses | source material (file § heading or cluster/UQ ids) | expected size in words;
2. per existing file: path | operation (keep as is / edit in place / split / merge into X / remove to history) | sections kept (heading, line range) | sections removed and the id of their single home | stale rows to correct (review row ids) | unique items it must still carry (ids);
3. one row per duplicate cluster (DR/DU/DD) → its single home in the target structure;
4. one row per unique-content item → where it lives in the target structure;
5. one row per stale/contradictory statement → the correction and where it is applied;
6. how the work divides into three or four **disjoint** write sets (no two executing agents touch the same file), with the order in which they must run if any depends on another, and the links each must emit so that cross-file references resolve after all of them finish;
7. the shortening rules the executing agents apply to "keep shortened" text, bound to the owner's patterns for this step — F.19 (ontology-first plain technical rewriting), A.6.3.CSC (controlled semantic coarsening: what may be dropped for which bounded use, and what must be recoverable), C.11.DUA (an evidence or advice demand is kept only if worth its burden to a named use), C.39.QR (every retained result is tied back to the question it answers), A.15.10 (the resume material: question, method, established vs tentative, material, next operation), NSTD.1–NSTD.3 and NSTD.6 (a narrative order that keeps the needed source relations recoverable; repair of missing connections; rendering quality for the declared use). Read those patterns and state the rules as concrete do / do-not lines with one corpus example each — not as descriptions of the patterns.

Write everything to one file, `/home/user/devbox-setup/research_notes/_trim/02_goals_and_cut_plan.md`. Do not edit the corpus.
````

## 28. Agent: Trim execute W1 research

- time: 2026-12-06T20:13:22.292Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly, then read `/home/user/devbox-setup/research_notes/_trim/02_goals_and_cut_plan.md` in full: it is the plan you execute. You are executing agent for **write set W1 (the research layer)** exactly as that plan's step 3 defines it: the target files, per-file operations, cluster homes, unique-item homes, stale corrections and link obligations assigned to W1. Use `/home/user/devbox-setup/research_notes/_trim/01_review_research_layer.md` for the row-level detail the plan refers to.

Before editing, read in the vendored FPF (locations in the brief; by line range) the Solution and Conformance Checklist of **F.19, A.6.3.CSC, C.11.DUA, C.39.QR, A.15.10, NSTD.1–NSTD.3 and NSTD.6**, and apply the plan's shortening rules (its table 7) — they are the binding form of those patterns for this run. A.7 is mandatory on what you leave behind.

Rules of execution:
- Edit the corpus files of W1 **in place**; touch no file outside W1's write set (two other agents are editing W2 and W3 at the same time). Do not create files the plan does not name. No commits, no pushes; do not delete anything under `_trim/`.
- A removed passage is not copied anywhere: its single home is the one the plan names, and you leave a reference `file.md § heading` only where a reader of the current file needs it. Where the plan removes a whole file, remove it with `git rm` semantics (delete the working file); it stays reachable as `git show 6800482:<path>`.
- Never restate another file's content; never add introductions, recaps, process descriptions or closing summaries.
- Corrections of stale or mis-tagged statements assigned to W1 are made at the place of the statement, with the correcting source named.
- Every unique-content item assigned to W1 must be present and findable after your edits; every link you emit must point to a heading that will exist after all write sets finish (use the plan's link obligations).
- Where the plan is wrong or impossible on a point (a line range that does not match, a home that does not exist), do the smallest sound thing and record it.

When done, write `/home/user/devbox-setup/research_notes/_trim/03_done_W1.md`, tables only: per file — words before → after, operations applied; every cluster / unique item / stale row assigned to W1 with its status (done at `file § heading` / deviated: why); links emitted that depend on W2–W4; open points for the link check.
````

## 29. Agent: Trim execute W2 upstream

- time: 2026-12-06T20:13:31.404Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly, then read `/home/user/devbox-setup/research_notes/_trim/02_goals_and_cut_plan.md` in full: it is the plan you execute. You are executing agent for **write set W2 (the upstream design layer)** exactly as that plan's step 3 defines it: the target files (including the new `02_planner_detail.md` and `03_design_space.md` if the plan assigns them to W2, built from the block-by-block source tables of line ranges), per-file operations, cluster homes, unique-item homes, stale corrections and link obligations assigned to W2. Use `/home/user/devbox-setup/research_notes/_trim/01_review_design_upstream.md` for the row-level detail the plan refers to. The plan says some sections of `00_owner_brief.md` are to be taken from `_trim/` material — follow it.

Before editing, read in the vendored FPF (locations in the brief; by line range) the Solution and Conformance Checklist of **F.19, A.6.3.CSC, C.11.DUA, C.39.QR, A.15.10, NSTD.1–NSTD.3 and NSTD.6**, and apply the plan's shortening rules (its table 7) — they are the binding form of those patterns for this run. A.7 is mandatory on what you leave behind.

Rules of execution:
- Edit the corpus files of W2 **in place**; touch no file outside W2's write set (two other agents are editing W1 and W3 at the same time). Do not create files the plan does not name. No commits, no pushes; do not delete anything under `_trim/`.
- Where the plan moves a block of unique residue out of a planner file or out of `03_consolidated_candidates.md` into a target file, move the block itself (cut and place, shortened by the rules), not a retelling of it; where it removes a whole file, delete the working file — it stays reachable as `git show 6800482:<path>`, and the target file says so once.
- A removed passage is not copied anywhere else: its single home is the one the plan names. Never restate another file's content; never add introductions, recaps, process descriptions or closing summaries.
- The owner's verbatim statements in `00_owner_brief.md` stay byte-identical; the orchestrator's readings stay marked as readings.
- Corrections of stale or superseded statements assigned to W2 are made at the place of the statement, with the correcting source named; a candidate feature removed later in the run must not read as live.
- Every unique-content item assigned to W2 must be present and findable after your edits; every link you emit must point to a heading that will exist after all write sets finish (use the plan's link obligations).
- Where the plan is wrong or impossible on a point (a line range that does not match, a home that does not exist), do the smallest sound thing and record it.

When done, write `/home/user/devbox-setup/research_notes/_trim/03_done_W2.md`, tables only: per file — words before → after, operations applied; every cluster / unique item / stale row assigned to W2 with its status (done at `file § heading` / deviated: why); links emitted that depend on W1, W3, W4; open points for the link check.
````

## 30. Agent: Trim execute W3 downstream

- time: 2026-12-06T20:13:41.669Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly, then read `/home/user/devbox-setup/research_notes/_trim/02_goals_and_cut_plan.md` in full: it is the plan you execute. You are executing agent for **write set W3 (the downstream design layer)** exactly as that plan's step 3 defines it: the target files, per-file operations, cluster homes, unique-item homes, the findings ledger consequences, stale corrections and link obligations assigned to W3. Use `/home/user/devbox-setup/research_notes/_trim/01_review_design_downstream.md` for the row-level detail the plan refers to.

**You do not touch `Kadmos spec design/06_acceptance.md` or `research_notes/README.md`** — they belong to write set W4, which runs after you.

Before editing, read in the vendored FPF (locations in the brief; by line range) the Solution and Conformance Checklist of **F.19, A.6.3.CSC, C.11.DUA, C.39.QR, A.15.10, NSTD.1–NSTD.3 and NSTD.6**, and apply the plan's shortening rules (its table 7) — they are the binding form of those patterns for this run. A.7 is mandatory on what you leave behind.

Rules of execution:
- Edit the corpus files of W3 **in place**; touch no file outside W3's write set (two other agents are editing W1 and W2 at the same time). Do not create files the plan does not name. No commits, no pushes; do not delete anything under `_trim/`.
- A review finding lives once. Where the plan says a finding is spent, its text goes and what remains is what the plan specifies; where it still binds (as a drawback, a dependency, an owner question or a condition of acceptance), it is stated once in the home the plan names and referenced by id elsewhere. The disposition table of `05_revised_candidates.md` must not retell findings.
- A removed passage is not copied anywhere else: its single home is the one the plan names. Never restate another file's content; never add introductions, recaps, process descriptions or closing summaries.
- Corrections of stale, corrected or contradictory statements assigned to W3 are made at the place of the statement, with the correcting source named (including `SPEC-00003` being under `oikos`, not nomos; `TERM-00042` being a vector illustration; the identifier-carrier point about D-006 limiting only `aliases`); every number that rests on review 2's assumed rate carries its assumption mark.
- Section numbers and headings that `06_acceptance.md` refers to (for example `05` § 9.3 and the Q-ids it defines) must keep resolving; if the plan renumbers something `06` cites, record it for W4.
- Every unique-content item assigned to W3 must be present and findable after your edits; every link you emit must point to a heading that will exist after all write sets finish (use the plan's link obligations).
- Where the plan is wrong or impossible on a point (a line range that does not match, a home that does not exist), do the smallest sound thing and record it.

When done, write `/home/user/devbox-setup/research_notes/_trim/03_done_W3.md`, tables only: per file — words before → after, operations applied; every cluster / ledger finding / unique item / stale row assigned to W3 with its status (done at `file § heading` / deviated: why); links emitted that depend on W1, W2, W4; everything W4 must know (renumbered sections, ids `06` cites, open points for the link check).
````

## 31. Agent: Trim execute W4 assembly

- time: 2026-12-06T20:28:20.840Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly, then read `/home/user/devbox-setup/research_notes/_trim/02_goals_and_cut_plan.md` in full: it is the plan you execute. You are executing agent for **write set W4** exactly as that plan's step 3 defines it — `Kadmos spec design/06_acceptance.md`, `research_notes/README.md`, and the link check over the whole corpus. Write sets W1–W3 have finished; read their records `/home/user/devbox-setup/research_notes/_trim/03_done_W1.md`, `03_done_W2.md`, `03_done_W3.md` (deviations, links that depend on you, notes for W4) and `/home/user/devbox-setup/research_notes/_trim/01_review_design_downstream.md` for row-level detail on `06` and the README.

Before editing, read in the vendored FPF (locations in the brief; by line range) the Solution and Conformance Checklist of **A.15.10, C.39.QR, F.19, A.6.3.CSC, C.11.DUA, NSTD.1–NSTD.3 and NSTD.6**, and apply the plan's shortening rules (its table 7). A.7 is mandatory on what you leave behind.

**State you must work with**
- Five superseded files are still in the tree: `Kadmos spec design/02_planner_A_identity_first.md`, `02_planner_B_prose_first.md`, `02_planner_C_meaning_first.md`, `02_planner_D_agents_first.md`, `03_consolidated_candidates.md`. Their unique residue has been moved into `02_planner_detail.md` and `03_design_space.md`. **Do not delete them and do not attempt to**: their removal waits for the owner's explicit approval. The README must say this plainly in one line (superseded, residue moved, kept until the owner approves removal, originals also at `git show 6800482:<path>`), and the headers of `02_planner_detail.md` and `03_design_space.md`, which currently say the files are removed, must be corrected to match — that one header sentence in each of those two files is the only thing you may touch outside your write set, besides link repairs described below.
- Commits `de23ae0` and `31e89d5` on the branch are the orchestrator's intermediate snapshots; ignore them. Make no commits and no pushes yourself.

**`06_acceptance.md`**
- Lines 1–137 stay **byte-identical** to commit `6800482` (the owner stopped reading at line 137, the paragraph «Три написания составного идентификатора», and will send questions against that text). Verify at the end with `git show 6800482:"research_notes/Kadmos spec design/06_acceptance.md" | head -137 | cmp - <(head -137 "<file>")` or an equivalent and report the result.
- Below line 137: section numbers, headings and the sub-headings other files link to by title («Три написания составного идентификатора», «S9 — общая процедура», «S9 по шагам», «Вариант 1», «Вариант 2», «Вариант 3») stay. Make only the edits the plan assigns (the new § 8 with corrections to the read part and the question correspondence O → Q → Q-A…Q-J → В1–В6; the assumption tag the plan names; whatever else table 2 and table 5 of the plan assign to `06`). Corrections that concern lines 1–137 go into § 8, each as: location | what is wrong | what is correct | source — no rewriting of the read text.

**`README.md`** — rebuild it as the resume note (A.15.10) and the one-step entry to the corpus, in Russian, short:
- where the owner stopped (file, section, paragraph, line) and what is awaited from them;
- the next operation;
- owner statements: link to their verbatim home in `00_owner_brief.md`; do not record the orchestrator's reading as an owner statement (the downstream review found this at the old lines 41–42: the owner's words name the *agent* product manager) and remove the contradiction with `06` on the Obsidian test (old lines 83–84);
- the three options and В1–В6: reachable in one step — by a link to their home in `06`, with at most a one-line label each, not a retelling;
- the corpus map: one row per file — what question it answers, for which use (U1–U5) — reflecting the files as they now are;
- how the corpus was cut and where the originals are (`6800482`), in two or three lines; the rules for a next run are in `00_owner_brief.md § 9` — link, do not repeat.

**Link check over the whole corpus** (`/home/user/devbox-setup/research_notes/` except `_trim/`, and `/home/user/devbox-setup/reports/`):
- every reference of the forms `file.md § heading`, `file § n.m`, `file.md:line`, a quoted sub-heading title, a finding id (R1-…, R2-…), a cluster-independent id used in the corpus (G/T/S/C/O numbers, Q-ids, В-ids, E-facts, UQ-style ids if any leaked from `_trim/`) must resolve to something that exists now; write a small script for it rather than checking by eye, and keep the script in `_trim/`;
- no corpus file may reference a `_trim/` file (they are scaffolding and will be removed) — anything needed from `_trim/` must already live in the corpus per the plan; report any leak;
- repair a broken reference by correcting the pointer at the place of the reference (this is the one kind of edit you may make in W1–W3 files); known cases from the records: `05 § 2.7` cited for `vault_auditor` while the word sits in § 2.10; W1's note that the six-writer table of the research note on roles (§ A2) and the Inferences of the FPF note (Q8) now exist only in history — decide per the plan's checks whether a named use needs them and, if so, point to `git show 6800482:<path>` at the place a reader would look, otherwise leave them cut and record it; the O-number mapping in the roles note § 8 must agree with your question-correspondence table in `06 § 8`.
- absolute paths `/home/user/devbox-setup/...` inside the corpus that point at removed-or-renamed sections count as references too.

When done, write `/home/user/devbox-setup/research_notes/_trim/03_done_W4.md`, tables only: files and operations with words before → after; result of the byte-identity check on `06` lines 1–137; link-check totals (checked / resolved / repaired / unresolved with location); `_trim/` leaks; every plan row assigned to W4 with its status; deviations; a final table of words per corpus file now (run `wc -w`) against the plan's target, and the corpus total.
````

## 32. Agent: Trim result review

- time: 2026-12-06T20:39:34.591Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly (do not restate; tables, not accounts).

You are the independent reviewer of the **result** of the trim run (review step of the owner's algorithm: FPF A.7, STR.18, E.23 — read each pattern's Solution and Conformance Checklist at the locations in the brief). You took no part in planning or executing it.

**Inputs**
- The plan and its checks K1–K10 with the question table for K8: `/home/user/devbox-setup/research_notes/_trim/02_goals_and_cut_plan.md` (step 1 for the checks; step 3 tables 3, 4, 5 for the homes of every duplicate cluster, unique item and stale row).
- The executors' records: `_trim/03_done_W1.md` … `03_done_W4.md`; the link-check script `_trim/check_links.py`.
- The corpus as it is now: `/home/user/devbox-setup/research_notes/` (except `_trim/`) and `/home/user/devbox-setup/reports/`. Five files in `Kadmos spec design/` (`02_planner_A_identity_first.md`, `02_planner_B_prose_first.md`, `02_planner_C_meaning_first.md`, `02_planner_D_agents_first.md`, `03_consolidated_candidates.md`) are superseded and stay only until the owner approves their removal — exclude them from the live corpus, but use them and `git show 6800482:<path>` as the reference for what existed before.

**What to establish — by your own inspection of the files, not from the executors' records**
1. **Each check K1–K10**: pass / fail / partly, with the observation that shows it. For K8 actually perform the look-ups from `research_notes/README.md` and count the steps.
2. **Loss** (the owner's "ни один из артефактов не должен быть потерян", satisfied by Git for whole files but not an excuse for losing needed content from the live set): take every unique-content item of the plan's table 4 and confirm it is present at the stated home in substance, not merely as a heading or pointer. Sample at least one third at random plus every item the executors recorded as deviated or partial; report each miss. Separately check that nothing a named use needs now exists only in the five superseded files or only in history without a pointer.
3. **Remaining restatement** (E.23: observed defect → located cause): independently look for content still stated in more than one live file or twice in one file — especially between `05_revised_candidates.md` and `06_acceptance.md`, between `03_design_space.md` and `05`, between `02_planner_detail.md` and `03_design_space.md`, between the report and the eight research notes, and between the README and anything. Use a script for a first pass (for example shared 8-word sequences and near-duplicate table rows between every pair of live files) and then read the hits; report pairs with location on both sides and which side should yield. Also list remaining metatext (text about the documents or the run rather than the subject) outside `00_owner_brief.md § 9` and the README's short note.
4. **Protected reading**: `06_acceptance.md` lines 1–137 byte-identical to `6800482` (run the comparison yourself); all 702 baseline lines keep their numbers; headings and sub-heading titles other files cite still exist; § 8 corrections are each traceable to a source and do not alter what the owner already read; В1–В6, the three options and the reading position reachable in one step from the README.
5. **A.7 on the result**: statuses not merged — owner statement vs orchestrator's reading (README and `00_owner_brief.md`); option vs decision; preference vs verdict; conditional acceptance with its condition; superseded vs wrong vs unverified; a withdrawn candidate feature reading as live; a number resting on an assumed rate without its mark; the five superseded files described consistently everywhere (not "removed").
6. **STR.18 on the result**: does each live file now serve a named use that no other file serves; is any file kept only as trail without a use; is the README's "next operation" a real next operation for a new session; are the corrections that were discovered during the run (`SPEC-00003` under `oikos`; `TERM-00042` a vector illustration; D-006 limiting only `aliases`; what is editable in a landed note; the repoint rule taking precedence over D-062 point 3 and D-064 clause 3) applied everywhere the statement occurs in the live corpus — grep for each.
7. **The two open points the last executor reported**: (a) the live corpus is ≈105,000 words against the plan's ceiling of 92,000, eleven of eighteen files more than 15 % over target — find where the excess is, file by file, and say for each whether it is unique content the plan under-estimated (leave), restatement that survived (cut: where), or shortening rules not applied (shorten: where); (b) the "Clusters" column in `00_owner_brief.md § 9` carries 18 ids (DR-/DU-/DD-) defined only in `_trim/`, which will be removed — say what should happen to that column so that § 9 stays useful for U5 without dangling ids.
8. Run `_trim/check_links.py` yourself and spot-check twenty resolved references for whether the target says what the pointer claims.

**What to write** — one file, `/home/user/devbox-setup/research_notes/_trim/04_review_result.md`, tables only: the K-check table; findings numbered `TR-n` with severity (blocking: needed content lost, protected reading altered, a false status; serious: restatement or stale statement remaining, ceiling miss with a located cause; minor), location, what is wrong, the exact repair (file, section, operation) — written so an executing agent can apply it without judgement about scope; the word-excess table of point 7; what you could not check. Do not edit the corpus.
````

## 33. Agent: Trim fixes: research layer

- time: 2026-12-06T20:48:47.234Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly. Then read `/home/user/devbox-setup/research_notes/_trim/04_review_result.md` in full (the independent review of the trim result: findings TR-n with exact repairs, and the per-file word-excess table with causes), and from `/home/user/devbox-setup/research_notes/_trim/02_goals_and_cut_plan.md` the shortening rules (step 3, table 7) and the homes of unique items (table 4).

You are the repair agent for the **research layer**: `/home/user/devbox-setup/reports/Спецификация и онтология в Kadmos.md` and the eight files in `/home/user/devbox-setup/research_notes/Спецификация и онтология в Kadmos/`. Another agent repairs the design layer at the same time; touch no file outside your nine.

Apply, in place:
1. **Every TR finding whose location is in your nine files**, by the repair the review states — the blocking one first (the report saying options are "chosen" in `06 § 2`: nothing is chosen; the owner has three options before them and has not decided).
2. **The size repairs of the word-excess table for your files**: where the cause is "shortening rules not applied", apply the plan's shortening rules now (they bind F.19, A.6.3.CSC, C.11.DUA, C.39.QR, NSTD.1–3 and NSTD.6 — read those patterns' Solution and Checklist at the locations in the brief before cutting); where the cause is "restatement survived", the yielding side named by the review gives way to a reference `file.md § heading`. Where the cause is "plan under-estimate" (unique content), leave the content; for the two cases the review refers to the owner (the Inferences and Gaps of the FPF note; § 8 of the roles note), leave them as they are and record them as awaiting the owner.
3. Do not lose a unique-content item: after each cut confirm the items homed in that file (plan table 4) are still there in substance.
4. Keep every heading that another file links to; after your edits run `python3 /home/user/devbox-setup/research_notes/_trim/check_links.py --live` (see its `-h`) and repair anything you broke.

No commits, no pushes, no deletions of files, nothing new under the corpus. Never restate another file; no introductions or summaries.

When done, write `/home/user/devbox-setup/research_notes/_trim/05_fix_research.md`, tables only: TR id → done at (file § heading) / not done: why; per file words before → after (`LC_ALL=C.UTF-8 wc -w`); items left for the owner; link-check result.
````

## 34. Agent: Trim fixes: design layer

- time: 2026-12-06T20:48:59.979Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly. Then read `/home/user/devbox-setup/research_notes/_trim/04_review_result.md` in full (the independent review of the trim result: findings TR-n with exact repairs, and the per-file word-excess table with causes), and from `/home/user/devbox-setup/research_notes/_trim/02_goals_and_cut_plan.md` the shortening rules (step 3, table 7) and the homes of unique items (table 4).

You are the repair agent for the **design layer**: in `/home/user/devbox-setup/research_notes/Kadmos spec design/` the live files `00_owner_brief.md`, `01_goals.md`, `02_planner_detail.md`, `03_design_space.md`, `04_review_1_distinctions_and_facts.md`, `04_review_2_strategy_and_quality.md`, `05_revised_candidates.md`, `06_acceptance.md`, and `/home/user/devbox-setup/research_notes/README.md`. Another agent repairs the research layer at the same time; touch no file outside these nine. The five superseded files (`02_planner_A…D`, `03_consolidated_candidates.md`) are not yours to edit or delete.

Apply, in place:
1. **Every TR finding whose location is in your nine files**, by the repair the review states. In particular: the owner-attribution of a reviser's clause mapping in `06` is repaired by a new row in `06 § 8` and not by editing lines 1–702; the stale "extension" reading in `00_owner_brief.md § 7` (the repoint rule takes precedence over D-062 point 3 and D-064 clause 3 — it does not extend them) — the owner's verbatim quotations in `00` stay byte-identical, only the orchestrator's reading is corrected; the three broken tables in `05 § 8`; the stale hook/auditor design in `02_planner_detail.md § 11 / § 13`; withdrawn version-1 features reading as live in `03_design_space.md § 2`; the surviving restatement pairs, where the side the review names gives way to a reference; TR-20 — replace the "Clusters" column ids in `00_owner_brief.md § 9` by the per-layer counts the finding gives and delete the sentence saying the ids resolve nowhere.
2. **The size repairs of the word-excess table for your files**: where the cause is "shortening rules not applied" (the review names `05 §§ 5.3–5.5`, `§ 6`, `§ 11` among others), apply the plan's shortening rules now (they bind F.19, A.6.3.CSC, C.11.DUA, C.39.QR, A.15.10, NSTD.1–3 and NSTD.6 — read those patterns' Solution and Checklist at the locations in the brief before cutting); where the cause is "restatement survived", the yielding side gives way to a reference `file.md § heading`. Where the cause is "plan under-estimate" (unique content), leave it.
3. **Protected reading — absolute**: `06_acceptance.md` lines 1–702 of commit `6800482` keep their line numbers and text, except the single `[Д]` already appended at line 537; lines 1–137 stay byte-identical. All additions to `06` go into § 8 at the end. Verify at the end: `git show 6800482:"research_notes/Kadmos spec design/06_acceptance.md" | head -137 | cmp - <(head -137 "/home/user/devbox-setup/research_notes/Kadmos spec design/06_acceptance.md")` and a `diff` of the first 702 lines showing only line 537.
4. Do not lose a unique-content item: after each cut confirm the items homed in that file (plan table 4) are still there in substance.
5. Keep every heading and sub-heading title another file links to; after your edits run `python3 /home/user/devbox-setup/research_notes/_trim/check_links.py --live` (see its `-h`) and repair anything you broke. The README stays the one-step entry: reading position, what is awaited, next operation, links to the three options and В1–В6, the file map, the line about the five superseded files awaiting the owner's approval for removal.

No commits, no pushes, no deletions of files, nothing new under the corpus. Never restate another file; no introductions or summaries.

When done, write `/home/user/devbox-setup/research_notes/_trim/05_fix_design.md`, tables only: TR id → done at (file § heading) / not done: why; per file words before → after (`LC_ALL=C.UTF-8 wc -w`); result of the two `06` comparisons; link-check result.
````

## 35. Agent: Trim acceptance

- time: 2026-12-06T20:59:58.966Z

````text
Read `/home/user/devbox-setup/research_notes/_trim/00_trim_brief.md` first and follow its rules exactly (do not restate; tables, not accounts).

You are the acceptance agent of the trim run (last step of the owner's algorithm: FPF A.7 and STR.18 — read each pattern's Solution and Conformance Checklist at the locations in the brief). You are independent of the planner, the executors, the reviewer and the repair agents. You decide whether the trimmed corpus is acceptable to hand to the owner, and you say plainly what is not achieved.

**Inputs**
- Checks K1–K10 and the K8 question table: `/home/user/devbox-setup/research_notes/_trim/02_goals_and_cut_plan.md` step 1; the homes of unique items, clusters and stale rows: its step 3 tables 3–5.
- The review of the result and the repairs: `_trim/04_review_result.md`, `_trim/05_fix_research.md`, `_trim/05_fix_design.md`.
- The corpus as it is now: `/home/user/devbox-setup/research_notes/` (except `_trim/`) and `/home/user/devbox-setup/reports/`. The originals: `git show 6800482:<path>`. Five files in `Kadmos spec design/` (`02_planner_A…D`, `03_consolidated_candidates.md`) are superseded and remain only until the owner approves their removal; they are not part of the live corpus.

**Establish by your own inspection (the records tell you where to look, not what is true)**
1. **Repairs**: for every TR finding, confirm at the stated place that the repair is there and correct; list any that is missing, partial or wrong. TR-1 (blocking) first.
2. **Protected reading** (re-run yourself): `06_acceptance.md` lines 1–137 byte-identical to `6800482`; the first 702 lines differ from the original only at line 537; § 8 holds corrections as rows with a source and changes nothing the owner has read.
3. **A.7 acceptance test** on the live corpus: owner statement vs orchestrator's reading; option vs decision (nothing is chosen); preference vs verdict; conditional acceptance with its condition; superseded vs wrong vs unverified; withdrawn features not reading as live; assumed-rate numbers marked; the five superseded files described the same way everywhere. Grep for the known corrected facts across the live corpus and confirm no uncorrected occurrence remains: `SPEC-00003` (under `oikos`, not nomos); `TERM-00042` (a vector illustration); D-006 (limits only `aliases`); the repoint rule (takes precedence over D-062 point 3 and D-064 clause 3, does not "extend" them); what is editable in a landed note; the working record location.
4. **STR.18 acceptance test**: each live file serves a named use (U1–U5) that no other file serves, with no file kept only as trail; a new session starting from `research_notes/README.md` alone reaches — count the steps — the reading position, what is awaited from the owner, the next operation, the three options, В1–В6, the owner's verbatim statements, the rules for the next run; a useful preparation is not presented as an adoption; what the cut closed off is recoverable (history pointers present where a reader would look).
5. **The owner's actual complaint — repetition**: measure it rather than assert it. With a script, compare every pair of live files for shared word sequences (8-grams) and near-duplicate table rows, and compare each live file against its original for the same within-file measure; report the before/after figures and the five largest remaining overlaps with locations, and say for each whether it is legitimate (a quoted owner statement in its single home, an identifier table) or a remaining restatement. Then read `06_acceptance.md` against `05_revised_candidates.md`, `03_design_space.md` against `05`, and the report against the eight notes specifically for retelling in other words, which a script will not find; give your judgement with examples by location.
6. **Size**: `LC_ALL=C.UTF-8 wc -w` per live file and total, against the original total (≈220,000 words in 21 files) and the plan's ceiling (92,000). The repair agents report the ceiling is missed (roughly 100,000) because the remainder is content the plan marks unique. Check that claim on the three largest overshoots: is it unique content, or content that could still give way? State the finding; do not cut.
7. **Loss**: sample twenty unique-content items of the plan's table 4 not sampled by the reviewer (the review says which it sampled), across both layers, and confirm each in substance at its home.
8. **What remains for the owner**: the removal of the five superseded files; the two items the repair left to the owner; any decision the run could not make.

**What to write** — in Russian (identifiers, file names and FPF ids as they are), one file, `/home/user/devbox-setup/research_notes/_trim/06_acceptance_of_trim.md`, tables only, short: verdict (принято / принято с условиями / не принято) with the conditions; K1–K10 final status; TR repairs confirmed / not; the repetition measurements before → after; size before → after per layer; remaining restatements with location and what should yield; what awaits the owner; what you could not check. Do not edit the corpus. Your hand-back message to the orchestrator, also in Russian: the verdict, the numbers, the remaining defects, what awaits the owner — ten lines or fewer.
````

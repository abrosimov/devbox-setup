# req42 and alternative requirements-specification templates and notations (state: December 2026)

Kind: research finding; no template is recommended. It answers "what do req42 and the alternative requirement templates and notations prescribe, and which concerns does each leave open" for the owner's choice of notation and for whoever checks a claim about a template. Shortened; the fuller text is `git show 6800482:"research_notes/Спецификация и онтология в Kadmos/req42_and_requirements_templates.md"`.

Evidence tags: **[read]** = the primary file was fetched in this session; **[search]** = search-engine summary of the page, wording not checked against the original. What is known only from the researcher's memory is not in this file: it is listed at `git show 6800482:"research_notes/Спецификация и онтология в Kadmos/req42_and_requirements_templates.md"` under each `### Gaps` as *unverified recall*. Network limits: `../../reports/Спецификация и онтология в Kadmos.md § 8` "Что не удалось проверить".

---

## 1. req42: sections, content, notations, version, licence, link to arc42

### Cited Findings

**Section list and numbering (authoritative, from the include list of the master file)**
- The master file `EN/req42-framework.adoc` includes, in this order: `about-req42`, `01_business-goals`, `02_stakeholder`, `03_scope`, `04_product-backlog`, `05_supporting-models`, `06_quality-requirements`, `07_constraints`, `08_domain-terminology`, `09_assets`, `10_teams`, `11_roadmap`, `12_risks-assumptions`. **[read]** — [req42-framework.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/req42-framework.adoc), [EN/adoc directory](https://github.com/Hruschka/req42-framework/tree/main/EN/adoc)
- Every section's help text has the same three parts: Content, Motivation, Notations/Tools. **[read]** — [01_business-goals.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/01_business-goals.adoc)

**What each section must contain (sections I read in the source)**
- **1 Business Goals.** Business objectives of the product or project, brief and transparent to stakeholders; precise enough that everyone knows what will be achieved and by when. Recommended notation: **PAM (Purpose, Advantage, Metric)**; alternatives named: product case, "News from the Future", Product Canvas, Value Proposition. The text insists a project never proceeds without explicit goals or a vision. **[read]** — [01_business-goals.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/01_business-goals.adoc)
- **3 Scope.** The product and all external interfaces to neighbouring systems and human or automated actors. Scope = what you can decide; context = what you can only negotiate; the boundary between them is the thing to define. Start with *business scope* and do not narrow *product scope* too early. Notation: context diagram or context table, optionally an interface table with columns *Interface Name* and *Meaning/Explanation*; interfaces made explicit as inputs/outputs or services provided/required. **[read]** — [03_scope.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/03_scope.adoc)
- **4 Product Backlog.** An ordered list of items at different granularities (epics, features, user stories), ranked against each other by added value relative to effort; the team must define what "added value" means. Quotes the Scrum Guide; "A Product Backlog is never complete". Sentence form for all three levels: "As <role> I want <functionality> so that <advantage>" (compound nouns allowed for the abstract levels). Kept in ALM/ticket tools or wikis; a story map is called "particularly useful". The section text does **not** mention definition of ready, acceptance criteria or estimation. **[read]** — [04_product-backlog.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/04_product-backlog.adoc)
- **5 Supporting Models.** Diagrams, sketches, wireframes that clarify backlog items, each linked to the backlog items it explains, with links working in both directions. Notations named: flowcharts, activity diagrams, BPMN, state diagrams, data models (ER or class diagrams), UI prototypes, mock-ups, wireframes; tools named include PlantUML via Kroki. "Models don't need to be perfect." **[read]** — [05_supporting-models.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/05_supporting-models.adoc)
- **6 Quality Requirements.** How the product should perform, qualifying the "what". Some (e.g. response time) go into a story or acceptance criterion; most apply across many backlog items, so they need their own place. Notation: "simple textual scenarios", structured by Q42 sections, by the ISO 25010 quality tree, or by the Volere template. Template shape: numbered entries, each pairing a quality requirement/scenario with a **link to the related functional requirements or scope**. **[read]** — [06_quality-requirements.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/06_quality-requirements.adoc)
- **8 Domain Terminology.** "A glossary of technical terms with definitions", meant as the domain's ubiquitous language, because "terms from your domain appear in every epic, feature, or story". Form: alphabetical two-column table, *Term* / *Definition*. Nothing more is prescribed (no synonyms, no relations between terms, no status). **[read]** — [08_domain-terminology.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/08_domain-terminology.adoc)
- **9 Assets.** What sponsors provide so the product owner can work: always time and budget, possibly staff, workspace, infrastructure. Simple lists or tables. **[read]** — [09_assets.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/09_assets.adoc)
- **12 Risks & Assumptions.** A prioritised list of risks and a list of assumptions made as a basis for decisions; used when prioritising requirements by business value against risk reduction. Tables or lists. **[read]** — [12_risks-assumptions.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/12_risks-assumptions.adoc)
- Sections 2 (Stakeholder), 7 (Constraints), 10 (Teams), 11 (Roadmap) exist by file name; I did not read their help text. **[read, names only]** — [EN/adoc directory](https://github.com/Hruschka/req42-framework/tree/main/EN/adoc)

**Version, licence, formats, maintenance**
- `EN/version.properties`: `revnumber=2.0.2-EN`, `revdate=September 2026`, `revremark=(based on asciidoc)`. **[read]** — [version.properties](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/version.properties)
- Licence: Creative Commons Attribution-ShareAlike 4.0 International (template and documentation). **[read]** — [LICENSE.txt](https://raw.githubusercontent.com/Hruschka/req42-framework/main/LICENSE.txt)

**Connection to arc42, and the 2026 "systems42" merge**
- `systems42.org` ("Agentic Engineering with req42 and arc42") describes one specification of eighteen sections: six req42-only, six arc42-only, six common to both. Search summaries name the arc42-only six as Solution Strategy, Building Block View, Deployment View, Runtime View, Crosscutting Concepts, Architecture Decisions; the req42-only six as Vision & Goals, Resources & Staff, Functional Requirements, Supporting Models, Team Structure, Roadmap; the shared six as Quality Requirements, Constraints, Scope & Context, Stakeholders, Domain Terms, Risks & Assumptions. The site says it is open source with public release planned for early 2027. **[search; two different search summaries, one of which could not confirm the req42-only and shared names]** — [systems42.org](https://systems42.org/)

### Inferences
- The shared six in systems42 are exactly the sections where req42 and arc42 already overlapped: req42 3 ↔ arc42 3 (context and scope), req42 6 ↔ arc42 1.2 + 10 (quality goals, quality requirements), req42 7 ↔ arc42 2 (constraints), req42 8 ↔ arc42 12 (glossary), req42 2 ↔ arc42 1.3 (stakeholders), req42 12 ↔ arc42 11 (risks). Decisions with rationale live only on the arc42 side (section 9); req42 has no decision log of its own, only "assumptions made as a basis for decisions".
- For a vault of atomic notes, req42 maps cleanly at the *folder* level (one folder or index note per section; one note per goal, stakeholder, interface, backlog item, quality scenario, constraint, term, risk, assumption) but gives no field list for any of those notes. The only structural rules it states are: backlog items are ordered; supporting models link both ways to backlog items; each quality requirement links to the functional requirements or scope it qualifies.
- Sections 9–11 (assets, teams, roadmap) describe the product owner's working conditions and can be dropped or kept outside a specification vault without breaking the rest.
- req42 has no notion of requirement versions, change history, or deltas; "the backlog is never complete" is its whole statement on change.

### Gaps
- The systems42 section names come from search summaries only; the site must be read before relying on them.

---

## 2. Volere Requirements Specification Template and the atomic requirement shell ("snow card")

### Cited Findings
- Snow card fields: requirement number, requirement type, event/use case numbers, description, rationale, originator, fit criterion, customer satisfaction, customer dissatisfaction, priority, conflicts, supporting materials, history. **[search]** — [Volere template PDF copy, UIC](https://www.cs.uic.edu/~i440/VolereTemplate.pdf), [Robertson on atomic requirements](https://www.cse.chalmers.se/~feldt/courses/reqeng/robertson_on_atomic_requirements_in_volere.pdf)
- Fit criterion: "a measurement of the requirement that makes it possible to test non-subjectively whether a solution fits the original requirement"; if none can be found, the requirement is ambiguous or poorly understood. **[search]** — [Robertson on atomic requirements](https://www.cse.chalmers.se/~feldt/courses/reqeng/robertson_on_atomic_requirements_in_volere.pdf)
- Customer satisfaction and dissatisfaction are each rated 1–5: benefit if a fitting solution is delivered, damage if it is not. **[search]** — [Volere template PDF copy, UIC](https://www.cs.uic.edu/~i440/VolereTemplate.pdf)
- Licence: free copying for non-commercial use with copyright acknowledged and free for students; commercial use requires a one-time fixed fee. **[search]** — [Volere template PDF copy, UIC](https://www.cs.uic.edu/~i440/VolereTemplate.pdf)
- req42 itself names the Volere template as one of three ways to structure quality requirements. **[read]** — [06_quality-requirements.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/06_quality-requirements.adoc)

### Inferences
- The snow card translates almost one-to-one into note frontmatter plus two prose sections (description, rationale). "Conflicts" and "event/use case numbers" become links; "history" is what Git already records, so the field can shrink to a pointer to the introducing change.
- The split "why (rationale) / what (description) / how we will know (fit criterion)" is the single most reusable idea for agent-maintained notes, because each part can be checked separately: a note without a fit criterion is detectably incomplete.
- The fee for commercial use makes verbatim adoption of the template text a licensing question; adopting the field *ideas* is not.

### Gaps
- The current edition number and the official 27-section list were not confirmed.

---

## 3. ISO/IEC/IEEE 29148:2018, IEEE 830, IREB CPRE Foundation Level

### Cited Findings
- ISO/IEC/IEEE 29148:2018 was last reviewed and confirmed in 2024 and remains current. **[search]** — [ISO 72089](https://www.iso.org/standard/72089.html)
- Table of contents: characteristics of individual requirements are clause 5.2.5, characteristics of a set of requirements 5.2.6; SRS guidance is clause 8.5 with an example outline. **[search]** — [iteh sample of 29148:2018](https://cdn.standards.iteh.ai/samples/72089/62bb2ea1ef8b4f33a80d984f826267c1/ISO-IEC-IEEE-29148-2018.pdf)
- A third-party restatement of the SRS outline: 1 Introduction (1.1 Purpose, 1.2 Scope, 1.3 Product overview, definitions), 2 References, 3 Specific requirements (3.1 Functions, …). **[search; third-party]** — [G7DAO SRS-Template.md](https://github.com/G7DAO/idea-submission-guidelines/blob/main/SRS-Template.md)
- IREB CPRE Foundation Level syllabus: version 3.2.0, valid since 2024-02-26; a companion handbook exists. **[search]** — [IREB downloads, syllabi](https://www.ireb.org/en/downloads/tag:syllabi), [CPRE Foundation](https://www.ireb.org/en/cpre/foundation)

### Inferences
- For a note vault, 29148 is useful as a *lint rule set* for one requirement note and for the set, not as a document structure.

### Gaps
- The standard's text and the IREB syllabus were not read: the characteristics of a requirement, its attributes and the SRS outline are not sourced here.

---

## 4. Sentence-level notations for one requirement

### Cited Findings
- EARS (Easy Approach to Requirements Syntax) was developed by Alistair Mavin and colleagues at Rolls-Royce while analysing airworthiness regulations for a jet-engine control system; presented at RE'09 (2009). **[search]** — [Jama EARS FAQ](https://www.jamasoftware.com/blog/faq-adopting-ears-notation-to-improve-requirements-engineering/), [EARS paper copy](https://ccy05327.github.io/SDD/08-PDF/Easy%20Approach%20to%20Requirements%20Syntax%20(EARS).pdf)
- EARS patterns and keywords: ubiquitous (always active, "The system shall …"); event-driven (`WHEN` trigger; initiated when and only when the event occurs or is detected); state-driven (`WHILE` state); optional feature (`WHERE` feature present); unwanted behaviour / fault handling (`IF` condition `THEN` requirement). Most sources describe five patterns; a Jama page lists six (the sixth being the complex combination). **[search]** — [Sheffield slides](https://staffwww.dcs.shef.ac.uk/people/A.Simons/research/seminars/FES_Dissemination_Sheffield2018.pdf), [Jama EARS FAQ](https://www.jamasoftware.com/blog/faq-adopting-ears-notation-to-improve-requirements-engineering/)
- A 2024 study in *Requirements Engineering* (Springer) compared five template systems (EARS, MASTeR, Adv-EARS, Boilerplates, SPIDER) by their meta-models and found different levels of formality, modularity and expressiveness. **[search]** — [Springer s00766-024-00427-0](https://link.springer.com/article/10.1007/s00766-024-00427-0)
- Planguage (Gilb): keyword-driven specification where Gist = short description, Scale = scale of measure, Meter = the process or device used to measure on the Scale, Plan = level at which success can be claimed, Must = level needed to avoid failure, Stretch = valued but challenging level, Past = benchmark, Wish = a desired dated level; keywords carry qualifiers in square brackets and may record Authority. **[search]** — [syque Planguage overview](https://syque.com/quality_tools/tools/Tools104.htm), [Gilb tutorial ICEIS 2004](https://iceis.scitevents.org/ICEIS2004/tutorials/gilb%20tut.pdf), [ACCU, How to Quantify Quality](https://accu.org/journals/overload/13/70/gilb_299)
- RFC 2119 keywords as used by OpenSpec: MUST/SHALL = absolute requirement, SHOULD = recommended with exceptions, MAY = optional. **[read]** — [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md)
- User-story sentence as prescribed by req42 for epics, features and stories alike: "As <role> I want <functionality> so that <advantage>". **[read]** — [04_product-backlog.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/04_product-backlog.adoc)
- Quality scenario, arc42 short form: Context/Background, Source/Stimulus, Metric/Acceptance Criteria. **[search]** — [docs.arc42.org section 10](https://docs.arc42.org/section-10/)

### Inferences
- The notations sort by what they make checkable: EARS fixes the *trigger/precondition* of a behaviour; Planguage and the Volere fit criterion fix the *measure*; Given/When/Then fixes an *example*; RFC 2119 fixes the *obligation level*. They are complementary: a behaviour note can carry an EARS or SHALL statement plus scenarios, a quality note a Planguage-style scale/meter/levels block.
- EARS and `### Requirement:` + `#### Scenario:` headings are the forms current coding agents are already prompted with, so they cost the least to adopt.

### Gaps
- The exact EARS sentence templates, MASTeR, the INCOSE writing rules, Gherkin, the SEI quality-attribute scenario and ISO/IEC 25010:2023 were not sourced in this session.

---

---

## 6. AI-era spec-driven development formats (2025–2026)

### Cited Findings

**OpenSpec (Fission-AI), MIT**
- `openspec/specs/` is the source of truth describing how the system currently behaves, organised by **domain** — a feature area (`auth/`), component (`api/`) or bounded context (`ordering/`) — each with a `spec.md`. A spec has `## Purpose` and one or more `### Requirement:` sections; each requirement has `#### Scenario:` sections in Given/When/Then (the README example uses WHEN/THEN bullets). **[read]** — [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md), [OpenSpec README](https://github.com/Fission-AI/OpenSpec)
- A change is a folder `openspec/changes/<name>/` with `proposal.md` (intent, scope in and out, approach), `design.md` (technical approach, architecture decisions), `tasks.md` (checklist), `specs/` (delta specs mirroring the domain layout) and optional `.openspec.yaml` metadata (`schema`, `created`, `skip_specs`, `retire_capabilities`, `x-*`). **[read]** — [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md)
- Delta sections: **ADDED** (appended on archive), **MODIFIED** (replaces the existing requirement), **REMOVED** (deleted; with `retire_capabilities: true` an emptied spec file is deleted), plus **Purpose** for a brand-new spec. On archive the deltas merge into the main specs and the change folder moves to `changes/archive/` with a date prefix (e.g. `2025-01-23-add-dark-mode`), preserving proposal, design and tasks. The concepts document does not describe a RENAMED section. **[read]** — [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md)
- Content rule: a spec contains observable behaviour, inputs/outputs/error conditions, external constraints (security, privacy, reliability, compatibility) and testable scenarios; it excludes internal class or function names, library choices, step-by-step implementation and execution plans. Quick test: "if the implementation can change without changing externally visible behavior, the detail likely does not belong in the spec". Two rigour levels: Lite (default) and Full (cross-team, API/contract, migration, security/privacy, high-ambiguity changes). **[read]** — [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md)

**GitHub Spec Kit, MIT**
- Feature spec template: header (Feature Branch `###-feature-name`, Created, Status, Input); `## User Scenarios & Testing` with `### User Story N - [Title] (Priority: PN)`, each with "Why this priority", "Independent Test" and numbered Given/When/Then acceptance scenarios, plus `### Edge Cases`; `## Requirements` with `### Functional Requirements` numbered `FR-001…` in "System MUST …" form and inline `[NEEDS CLARIFICATION: …]` markers, plus `### Key Entities`; `## Success Criteria` with measurable, technology-agnostic `SC-001…`; `## Assumptions`. **[read]** — [spec-template.md](https://raw.githubusercontent.com/github/spec-kit/main/templates/spec-template.md)
- Commands on the current README: `/speckit-constitution`, `/speckit-specify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-implement`, `/speckit-converge` (implement and converge repeat until `Converged`); project memory in `.specify/memory/`; extensions write to `.specify/bugs/<slug>/` and `.specify/assessments/<slug>/`. The README links a how-to on "evolving existing specs" and a blog post on maintaining capability-level specifications; a news item refers to "Spec Kit 1.0" dated October 16, 2026. **[search]** (taken from a page summary; the 1.0 date was not cross-checked) — [github/spec-kit](https://github.com/github/spec-kit)
- As released, Spec Kit prefers a small spec per feature and not one large spec for the whole project; there is no consensus on whether it counts as spec-anchored (Martin Heller, InfoWorld). **[search]** — [InfoWorld, four tools for SDD](https://infoworld.com/article/4171332/four-cutting-edge-tools-for-spec-driven-development.html)

**AWS Kiro**
- Each spec lives in `.kiro/specs/<feature>/` with `requirements.md` (user stories with acceptance criteria in EARS: "WHEN … THE SYSTEM SHALL …"), `design.md` and `tasks.md`. Feature specs run Requirements-First or Design-First with review between phases; Quick Spec yields the same artifacts without approval gates; bug fixes have a separate Bugfix Spec type. **[search]** — [Kiro specs docs](https://kiro.dev/docs/specs/), [Kiro feature specs](https://kiro.dev/docs/specs/feature-specs/), [Kiro concepts](https://kiro.dev/docs/specs/concepts)

**BMAD-METHOD, MIT**
- Current line is v7 (v6.12 frozen except bug fixes). Two lanes: Fast Lane (small change straight to the build-and-verify agent) and Full Depth (clarify → plan and design → slice → build and verify), with named persona agents; artifacts described as briefs, specifications, architecture and a "ticket tree" where "the ticket … is the spec at each level". **[read]** — [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD)

**Critiques and classification**
- Birgitta Böckeler, "Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl" (martinfowler.com, dated 15 October 2025 per several summaries) distinguishes **spec-first** (spec written before code for the task), **spec-anchored** (spec kept and maintained after the task) and **spec-as-source** (spec is the primary artifact; humans do not edit code). Summaries report: Kiro turned a small bug into four user stories with sixteen acceptance criteria; Spec Kit produced so many Markdown files for a medium feature that reviewing them was worse than reviewing code; Tessl is the only one explicitly aiming at spec-as-source. **[search; all from secondary summaries, original not read]** — [martinfowler.com article](https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html), [summary 1](https://github.com/phunatix/llm-wiki/blob/main/wiki/summaries/understanding-sdd-kiro-spec-kit-tessl--summary.md), [summary 2](https://daniliants.com/insights/understanding-spec-driven-development-kiro-spec-kit-and-tessl/)

### Inferences
- What these tools get right for a living spec: (1) a stable heading grammar per requirement that agents can parse and diff (`### Requirement:` / `#### Scenario:`, `FR-nnn`, EARS lines); (2) explicit unresolved-question markers in place (`[NEEDS CLARIFICATION]`) and an Assumptions section; (3) OpenSpec's separation of *current truth* (per domain) from *change in flight* (proposal + delta) with the change record archived, which gives requirement history without versioning each note by hand.
- What they get wrong or leave open: per-feature specs (Spec Kit, Kiro) pile up and nobody consolidates them into a current description of the system; none of them has a glossary or domain-model artifact (Spec Kit's "Key Entities" is per feature; OpenSpec has none); quality requirements have no dedicated form; rationale lives in `design.md`/`proposal.md` and leaves the main spec when the change is archived; traceability to tests is by convention (scenarios are expected to be testable) with no enforced link.
- OpenSpec's whole-requirement MODIFIED delta (the full new text replaces the old) is coarse but robust for agents; it implies requirement notes should be small enough that replacing one whole is cheap — the same pressure as atomic notes.

### Gaps
- OpenSpec's RENAMED delta section: recalled from earlier versions of its docs, not present in the concepts document read today.
- No controlled evaluation of any of these tools was found; the arXiv paper was not read.

---

## 7. Cross-cutting comparison: glossary, open questions, decisions, change history, multiple domains, traceability

### Cited Findings

| Concern | req42 2.0.2 | Volere | Spec Kit | OpenSpec |
|---|---|---|---|---|
| Glossary | Section 8, flat Term/Definition table, "ubiquitous language" [req42 §8](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/08_domain-terminology.adoc) | Section 4 "Naming Conventions and Terminology" [Volere v16](https://www.cs.uic.edu/~i442/VolereMaterials/templateArchive16/c%20Volere%20template16.pdf) | none; per-feature "Key Entities" [spec-template](https://raw.githubusercontent.com/github/spec-kit/main/templates/spec-template.md) | none described [concepts](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md) |
| Open questions, assumptions, risks | Section 12: prioritised risks + assumptions; no open-questions list [req42 §12](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/12_risks-assumptions.adoc) | sections 18–27 are project issues incl. Waiting Room (26) [Volere v16](https://www.cs.uic.edu/~i442/VolereMaterials/templateArchive16/c%20Volere%20template16.pdf) | inline `[NEEDS CLARIFICATION]`, `## Assumptions`, `### Edge Cases` [spec-template](https://raw.githubusercontent.com/github/spec-kit/main/templates/spec-template.md) | scope in/out in `proposal.md` [concepts](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md) |
| Decisions and rationale | none in req42; arc42 side has Architecture Decisions [systems42](https://systems42.org/) | per-requirement Rationale field [Robertson](https://www.cse.chalmers.se/~feldt/courses/reqeng/robertson_on_atomic_requirements_in_volere.pdf) | "Why this priority" per story [spec-template](https://raw.githubusercontent.com/github/spec-kit/main/templates/spec-template.md) | `design.md` per change, archived [concepts](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md) |
| Change history, versioning | "never complete"; nothing prescribed [req42 §4](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/04_product-backlog.adoc) | History field per requirement [Volere copy](https://www.cs.uic.edu/~i440/VolereTemplate.pdf) | one spec per feature branch; "evolving existing specs" how-to exists [spec-kit](https://github.com/github/spec-kit) | ADDED/MODIFIED/REMOVED deltas merged on archive; dated archive [concepts](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md) |
| Multiple domains/subsystems | not addressed in the sections read; context diagram only [req42 §3](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/03_scope.adoc) | work scope vs product scope; event/use-case partitioning [Volere copy](https://www.cs.uic.edu/~i440/VolereTemplate.pdf) | per feature | one `spec.md` per domain / bounded context [concepts](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md) |
| Traceability | models ↔ backlog items both ways; quality requirement → functional requirements/scope [req42 §5](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/05_supporting-models.adoc), [§6](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/06_quality-requirements.adoc) | fit criterion as the test hook; event/use-case numbers; conflicts [Robertson](https://www.cse.chalmers.se/~feldt/courses/reqeng/robertson_on_atomic_requirements_in_volere.pdf) | "Independent Test" + Given/When/Then per story; SC ids [spec-template](https://raw.githubusercontent.com/github/spec-kit/main/templates/spec-template.md) | scenarios "that can be tested or explicitly validated"; tasks checklist [concepts](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md) |

### Inferences
- A base structure for an agent-maintained vault can take: section skeleton and goal/scope/glossary/quality "drawers" from req42 (optionally in its systems42 form with the shared six sections); the per-note field set from the Volere shell; sentence forms from EARS or SHALL + scenarios; the per-domain partition and delta/archive mechanism from OpenSpec; the decision log from arc42 section 9 (ADRs); the quality vocabulary from Q42 hashtags or ISO 25010.
- req42's CC BY-SA 4.0 licence means a derived template published outside the organisation must carry the same licence and attribution; internal use is unaffected.

### Gaps
- Kiro, BMAD, Tessl, 29148 and IREB are left out of the table because I could not read enough primary text to fill their cells honestly.

---

## 8. Common core across templates, and empirical evidence

### Cited Findings
- Common core, by presence in the sources read: goals (req42 §1; Volere purpose; OpenSpec `## Purpose`; Spec Kit success criteria), scope boundary (req42 §3; Volere work/product scope; OpenSpec proposal scope in/out), functional requirements with acceptance form (req42 stories; Volere description + fit criterion; Spec Kit FR + Given/When/Then; OpenSpec Requirement + Scenario; Kiro story + EARS), quality requirements (req42 §6; Volere non-functional sections; OpenSpec "external constraints"), assumptions (req42 §12; Spec Kit `## Assumptions`). — [req42 master file](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/req42-framework.adoc), [spec-template.md](https://raw.githubusercontent.com/github/spec-kit/main/templates/spec-template.md), [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md), [Volere copy](https://www.cs.uic.edu/~i440/VolereTemplate.pdf)
- Specific to one family: assets/teams/roadmap (req42 only); satisfaction/dissatisfaction ratings and Waiting Room (Volere only); spec deltas and capability retirement (OpenSpec only); constitution/project-memory file (Spec Kit); hashtag quality labels (arc42 Q42). — same sources, plus [docs.arc42.org section 10](https://docs.arc42.org/section-10/)
- NaPiRE ("Naming the Pain in Requirements Engineering") is a family of practitioner surveys on RE status quo, problems, causes and effects; the 2014/15 analysis used data from 228 companies in 10 countries. **[search]** — [arXiv 1611.10288](https://arxiv.org/abs/1611.10288)
- Reported most critical problems: communication flaws and incomplete/hidden or underspecified requirements (Brazilian analysis of 74 organisations; Brazil–Germany comparison; Austria–Brazil study on incomplete/hidden requirements). **[search]** — [arXiv 1611.09132](https://arxiv.org/pdf/1611.09132), [arXiv 1612.00163](https://arxiv.org/pdf/1612.00163), [arXiv 1611.08833](https://arxiv.org/pdf/1611.08833)

### Inferences
- The NaPiRE top problems are failures of *shared understanding*, which templates address only through three devices: a glossary, stated assumptions, and a visible list of open questions. req42 has the first two as flat lists; Spec Kit has the best in-place marker for the third.
- No evidence found that any one document outline outperforms another; the evidence that exists concerns sentence templates and problem frequencies.

### Gaps
- NaPiRE cause rankings and rounds from 2018 onward were not retrieved; no empirical study of req42 or arc42 template usefulness was found; no quantitative results from the original EARS study were retrieved.

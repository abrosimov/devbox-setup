# req42 and alternative requirements-specification templates and notations (state: December 2026)

Research conditions that limit these notes: this session's network allowed only `github.com` / `raw.githubusercontent.com` for direct fetches. `req42.de`, `volere.org`, `martinfowler.com`, `kiro.dev`, `alistairmavin.com`, `context7.com` (and by extension arc42.org, ireb.org, napire.org, which were not attempted after repeated failures) could not be opened. Everything about those sites comes from web-search result summaries, not from reading the page. Each finding says which of the two it is: **[read]** = I fetched the primary file; **[search]** = search-engine summary of the page, wording not checked against the original. Things I know only from background knowledge are kept out of "Cited Findings" and listed under "Gaps" as *unverified recall*, so the report writer can decide whether to use them.

---

## 1. req42: sections, content, notations, version, licence, link to arc42

### Takeaway
req42 (Hruschka and Meuten) is a 12-section template whose authoritative source is the AsciiDoc repository `Hruschka/req42-framework`; the current English version is 2.0.2-EN dated September 2026, under CC BY-SA 4.0. It is a container of "drawers" for a product owner and prescribes almost nothing at the level of a single requirement statement beyond the user-story sentence and "textual scenario" for qualities; five of its twelve sections (assets, teams, roadmap, and partly stakeholders and risks) are project-management content, not specification content.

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
- The repository is the "golden master": AsciiDoc source in `EN/` and `DE/`, generated download formats (docx, Markdown, DocBook and others) built with the arc42-generator into `dist/`, plus Sparx Enterprise Architect EAP files that cannot be generated. EN and DE are maintained by the founders. 121 commits, 30 stars, no GitHub Releases entries; a documentation website is "under construction". **[read]** — [repository page](https://github.com/Hruschka/req42-framework), [README.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/README.adoc)
- Books: "Practical Guide to Agile Requirements Engineering" (Leanpub, English) and "Das Praxishandbuch für Agiles Requirements Engineering" (Leanpub, German), with chapters on business goals, stakeholders, scope, product backlog, quality requirements. **[search]** — [Leanpub EN](https://leanpub.com/agile_requirements_enginering), [Leanpub DE](https://leanpub.com/AgileRE)
- A trade summary (software-architektur.tv episode 283 with Hruschka) describes req42 as twelve "drawers" for agile requirements, built as the counterpart of arc42, with requirements structured hierarchically as epics, features, stories. **[search]** — [software-architektur.tv 283](https://software-architektur.tv/zusammenfassung/283.html)

**Connection to arc42, and the 2026 "systems42" merge**
- `tpo42-templates` (Jens Rehsack) combines the two in AsciiDoc with docToolchain: arc42 chapters *include* tagged regions from req42 files (e.g. the business-goals chapter with a `vision` tag) so each fact has a single source; it uses req42 chapters business goals, stakeholders, product backlog, quality requirements, constraints, domain terminology, teams, roadmap, and ships a `.claude/skills/` directory. **[read]** — [tpo42/tpo42-templates](https://github.com/tpo42/tpo42-templates)
- `systems42.org` ("Agentic Engineering with req42 and arc42") describes one specification of eighteen sections: six req42-only, six arc42-only, six common to both. Search summaries name the arc42-only six as Solution Strategy, Building Block View, Deployment View, Runtime View, Crosscutting Concepts, Architecture Decisions; the req42-only six as Vision & Goals, Resources & Staff, Functional Requirements, Supporting Models, Team Structure, Roadmap; the shared six as Quality Requirements, Constraints, Scope & Context, Stakeholders, Domain Terms, Risks & Assumptions. The site says it is open source with public release planned for early 2027. **[search; two different search summaries, one of which could not confirm the req42-only and shared names]** — [systems42.org](https://systems42.org/)
- arc42 quality: since January 2023 arc42 offers the Q42 quality model, which labels quality requirements with hashtags #flexible, #efficient, #usable, #operable, #testable, #secure, #safe, #reliable; each dimension relates to 10–30+ specific characteristics and the dimensions deliberately overlap. One Q42 article says 9 adjectives, the home page says 8. The site reports 114 example quality requirements related to 28 quality standards. **[search]** — [docs.arc42.org section 10](https://docs.arc42.org/section-10/), [arc42 quality model article](https://quality.arc42.org/articles/arc42-quality-model), [quality.arc42.org](https://quality.arc42.org/)
- arc42 section 10 favours a short scenario form with three parts: Context/Background, Source/Stimulus, Metric/Acceptance Criteria; the long (SEI/Bass) form adds scenario id and name and more parts. **[search]** — [docs.arc42.org section 10](https://docs.arc42.org/section-10/)

### Inferences
- The shared six in systems42 are exactly the sections where req42 and arc42 already overlapped: req42 3 ↔ arc42 3 (context and scope), req42 6 ↔ arc42 1.2 + 10 (quality goals, quality requirements), req42 7 ↔ arc42 2 (constraints), req42 8 ↔ arc42 12 (glossary), req42 2 ↔ arc42 1.3 (stakeholders), req42 12 ↔ arc42 11 (risks). Decisions with rationale live only on the arc42 side (section 9); req42 has no decision log of its own, only "assumptions made as a basis for decisions".
- For a vault of atomic notes, req42 maps cleanly at the *folder* level (one folder or index note per section; one note per goal, stakeholder, interface, backlog item, quality scenario, constraint, term, risk, assumption) but gives no field list for any of those notes. The only structural rules it states are: backlog items are ordered; supporting models link both ways to backlog items; each quality requirement links to the functional requirements or scope it qualifies.
- Sections 9–11 (assets, teams, roadmap) describe the product owner's working conditions and can be dropped or kept outside a specification vault without breaking the rest.
- req42 has no notion of requirement versions, change history, or deltas; "the backlog is never complete" is its whole statement on change.

### Gaps
- I could not open `req42.de` or the Leanpub book. Not verified: whether the book or site defines a "definition of ready" (the product-backlog template text does not), the exact content of sections 2, 7, 10, 11, and what changed between 1.x and 2.0.x.
- The systems42 section names come from search summaries only; the site must be read before relying on them.
- arc42 template current version number and the exact text of its section 1.2/9/10/12 were not fetched (the raw GitHub path I tried returned 404).
- *Unverified recall:* req42's stakeholder section is usually a table of name/role, contact, and expectations/influence; constraints are split into organisational and technical; the roadmap is a coarse release/epic timeline.

---

## 2. Volere Requirements Specification Template and the atomic requirement shell ("snow card")

### Takeaway
Volere is the most complete model of an *atomic requirement note*: a fixed card of about a dozen fields whose distinctive ones are rationale, fit criterion, and the satisfaction/dissatisfaction pair. Its 27-section template separates requirements knowledge (sections 1–17) from project issues (18–27) and has explicit homes for assumptions, open issues, and a parking lot, which req42 lacks.

### Cited Findings
- Snow card fields: requirement number, requirement type, event/use case numbers, description, rationale, originator, fit criterion, customer satisfaction, customer dissatisfaction, priority, conflicts, supporting materials, history. **[search]** — [Volere template PDF copy, UIC](https://www.cs.uic.edu/~i440/VolereTemplate.pdf), [Robertson on atomic requirements](https://www.cse.chalmers.se/~feldt/courses/reqeng/robertson_on_atomic_requirements_in_volere.pdf)
- Fit criterion: "a measurement of the requirement that makes it possible to test non-subjectively whether a solution fits the original requirement"; if none can be found, the requirement is ambiguous or poorly understood. **[search]** — [Robertson on atomic requirements](https://www.cse.chalmers.se/~feldt/courses/reqeng/robertson_on_atomic_requirements_in_volere.pdf)
- Customer satisfaction and dissatisfaction are each rated 1–5: benefit if a fitting solution is delivered, damage if it is not. **[search]** — [Volere template PDF copy, UIC](https://www.cs.uic.edu/~i440/VolereTemplate.pdf)
- Section 4 is "Naming Conventions and Terminology"; sections 26 and 27 are "Waiting Room" and "Ideas for Solutions". Version 16 added more connections between the requirements-knowledge sections 1–17 and the project-issue sections 18–27 and ships with a requirements knowledge model. **[search]** — [Volere template v16 copy](https://www.cs.uic.edu/~i442/VolereMaterials/templateArchive16/c%20Volere%20template16.pdf), [Requirements Knowledge V2](https://www.cs.uic.edu/~i442/VolereMaterials/templateArchive16/d%20Requirements%20Knowledge%20V2.pdf)
- Editions: first edition 1995; Edition 13 August 2007; Edition 15 March 2010; version 16 in circulation. "Mastering the Requirements Process", 4th edition, published September 2024, carries the template as an appendix. **[search]** — [Pearson, 4th edition](https://www.pearson.com/en-us/subject-catalog/p/mastering-the-requirements-process-getting-requirements-right/P200000011135/9780137969586), [O'Reilly appendix A](https://www.oreilly.com/library/view/mastering-the-requirements/9780137969647/appa.xhtml)
- Licence: free copying for non-commercial use with copyright acknowledged and free for students; commercial use requires a one-time fixed fee. **[search]** — [Volere template PDF copy, UIC](https://www.cs.uic.edu/~i440/VolereTemplate.pdf)
- req42 itself names the Volere template as one of three ways to structure quality requirements. **[read]** — [06_quality-requirements.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/06_quality-requirements.adoc)

### Inferences
- The snow card translates almost one-to-one into note frontmatter plus two prose sections (description, rationale). "Conflicts" and "event/use case numbers" become links; "history" is what Git already records, so the field can shrink to a pointer to the introducing change.
- The split "why (rationale) / what (description) / how we will know (fit criterion)" is the single most reusable idea for agent-maintained notes, because each part can be checked separately: a note without a fit criterion is detectably incomplete.
- The fee for commercial use makes verbatim adoption of the template text a licensing question; adopting the field *ideas* is not.

### Gaps
- `volere.org` was unreachable, so the current edition number and the official section list were not confirmed.
- *Unverified recall* of the full 27-section list (matches the three section numbers confirmed above): Project drivers — 1 Purpose of the Project, 2 Stakeholders; Project constraints — 3 Mandated Constraints, 4 Naming Conventions and Terminology, 5 Relevant Facts and Assumptions; Functional requirements — 6 Scope of the Work, 7 Business Data Model and Data Dictionary, 8 Scope of the Product, 9 Functional Requirements; Non-functional requirements — 10 Look and Feel, 11 Usability and Humanity, 12 Performance, 13 Operational and Environmental, 14 Maintainability and Support, 15 Security, 16 Cultural, 17 Compliance; Project issues — 18 Open Issues, 19 Off-the-Shelf Solutions, 20 New Problems, 21 Tasks, 22 Migration to the New Product, 23 Risks, 24 Costs, 25 User Documentation and Training, 26 Waiting Room, 27 Ideas for Solutions. Older editions number sections 2–3 differently (client/customer/stakeholders and users as separate sections).
- *Unverified recall:* newer snow cards also carry a "dependencies" field next to "conflicts"; the search summary listed only "conflicts".

---

## 3. ISO/IEC/IEEE 29148:2018, IEEE 830, IREB CPRE Foundation Level

### Takeaway
29148:2018 is still the current standard (confirmed in 2024) and is the reference for what a well-formed single requirement and a well-formed set look like; its document outlines are heavyweight and document-shaped. The IREB syllabus is at 3.2.0. I could confirm structure and status, not the wording of the lists.

### Cited Findings
- ISO/IEC/IEEE 29148:2018 was last reviewed and confirmed in 2024 and remains current. **[search]** — [ISO 72089](https://www.iso.org/standard/72089.html)
- Table of contents: characteristics of individual requirements are clause 5.2.5, characteristics of a set of requirements 5.2.6; SRS guidance is clause 8.5 with an example outline. **[search]** — [iteh sample of 29148:2018](https://cdn.standards.iteh.ai/samples/72089/62bb2ea1ef8b4f33a80d984f826267c1/ISO-IEC-IEEE-29148-2018.pdf)
- A third-party restatement of the SRS outline: 1 Introduction (1.1 Purpose, 1.2 Scope, 1.3 Product overview, definitions), 2 References, 3 Specific requirements (3.1 Functions, …). **[search; third-party]** — [G7DAO SRS-Template.md](https://github.com/G7DAO/idea-submission-guidelines/blob/main/SRS-Template.md)
- IREB CPRE Foundation Level syllabus: version 3.2.0, valid since 2024-02-26; a companion handbook exists. **[search]** — [IREB downloads, syllabi](https://www.ireb.org/en/downloads/tag:syllabi), [CPRE Foundation](https://www.ireb.org/en/cpre/foundation)
- The IREB Advanced Level RE@Agile handbook v2.0 is co-authored by Hruschka and Meuten (with Lauenroth, Rogers, Gärtner), which ties req42's content to the IREB body of knowledge. **[search]** — [RE@Agile handbook v2.0 PDF](https://future-network-cert.at/sites/default/files/2023-03/handbook_cpre_al_re%40agile_en_v2.0.pdf)

### Inferences
- For a note vault, 29148 is useful as a *lint rule set* for one requirement note and for the set (see recall list below), not as a document structure.

### Gaps
- Standard text is paywalled and the IREB PDFs were unreachable. *Unverified recall* that the report writer should check before use:
  - 29148:2018 characteristics of an individual requirement: necessary, appropriate, unambiguous, complete, singular, feasible, verifiable, correct, conforming. Of a set: complete, consistent, feasible, comprehensible, able to be validated.
  - 29148 requirement attributes (examples): identification, version number, owner, stakeholder priority, risk, rationale, difficulty, type.
  - 29148 SRS outline, section 3: 3.1 Functions, 3.2 Performance requirements, 3.3 Usability requirements, 3.4 Interface requirements, 3.5 Logical database requirements, 3.6 Design constraints, 3.7 Software system attributes, 3.8 Supporting information; then 4 Verification, 5 Appendices (assumptions and dependencies, acronyms). Three document types: StRS (stakeholder), SyRS (system), SRS (software).
  - IEEE 830-1998 was superseded by 29148 (2011 edition); its outline was Introduction / Overall description / Specific requirements.
  - IREB CPRE FL 3.x: three kinds of requirements (functional requirements, quality requirements, constraints); nine principles (value orientation, stakeholders, shared understanding, context, problem–requirement–solution, validation, evolution, innovation, systematic and disciplined work); work products range from single requirements through sets to documents; glossary rules (one central glossary, one responsible person, mandatory use, consistent structure, sources recorded, agreed with stakeholders); traceability of three kinds (backward to origins, forward to design/code/tests, between requirements).

---

## 4. Sentence-level notations for one requirement

### Takeaway
EARS is the notation the AI-era tools converged on (Kiro uses it directly); OpenSpec and Spec Kit use RFC 2119 keywords plus Given/When/Then scenarios. A 2024 comparative study found the template systems differ in formality, modularity and expressiveness; I found no retrievable quantitative result from the original EARS study in this session.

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
- `alistairmavin.com` unreachable; exact EARS templates as *unverified recall*: Ubiquitous "The <system> shall <response>"; State-driven "While <precondition>, the <system> shall <response>"; Event-driven "When <trigger>, the <system> shall <response>"; Optional "Where <feature is included>, the <system> shall <response>"; Unwanted "If <trigger>, then the <system> shall <response>"; Complex "While <precondition>, when <trigger>, the <system> shall <response>". Recall that the RE'09 case study rewrote a set of airworthiness requirements and reported reductions in ambiguity, vagueness, wordiness and similar defect classes; figures not retrieved.
- Not researched online this session, *unverified recall* only:
  - MASTeR (SOPHIST, Rupp): "[When/If <condition>] THE SYSTEM <system name> SHALL/SHOULD/WILL [PROVIDE <whom> WITH THE ABILITY TO | BE ABLE TO] <process verb> <object>", with separate templates for functional, property, environment and process requirements.
  - INCOSE Guide to Writing Requirements (v4, 2023): a set of characteristics of well-formed need and requirement statements and about 40 writing rules (e.g. use definite articles, active voice, one thought per statement, no vague terms, no escape clauses, no open-ended clauses, units stated, defined terms used consistently).
  - RFC 8174 (2017) clarifies that RFC 2119 keywords have their special meaning only in UPPERCASE.
  - INVEST (Wake): Independent, Negotiable, Valuable, Estimable, Small, Testable. Job story (Klement): "When <situation>, I want to <motivation>, so I can <expected outcome>".
  - Gherkin: Feature / Rule / Background / Scenario / Scenario Outline + Examples, steps Given/When/Then/And/But. Specification by Example (Adzic, 2011): key examples become executable specifications and living documentation.
  - SEI six-part quality attribute scenario: source of stimulus, stimulus, artifact, environment, response, response measure.
  - ISO/IEC 25010:2023 product quality model has nine characteristics: functional suitability, performance efficiency, compatibility, interaction capability (was usability), reliability, security, maintainability, flexibility (was portability), safety (new).
  - Planguage keywords Record, Trend, Goal/Tolerable (newer names for Plan/Must) and Rationale were not confirmed by the search.

---

## 5. Structure-level alternatives (story maps, impact maps, use cases, goal models, problem frames, pitches, PR-FAQ, PRDs)

### Takeaway
I did not research these online in this session; the only sourced facts are what req42 itself says about them. Treat the rest as background recall to be verified.

### Cited Findings
- req42 calls the story map, "a two-dimensional view of the backlog", particularly useful for the product backlog section. **[read]** — [04_product-backlog.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/04_product-backlog.adoc)
- req42 lists Product Canvas, Value Proposition, product case and "News from the Future" (a press-release-from-the-future form, like PR-FAQ) as alternative goal notations to PAM. **[read]** — [01_business-goals.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/01_business-goals.adoc)
- req42 places process, state and data models (activity diagrams, BPMN, state diagrams, ER/class diagrams) under "supporting models" attached to backlog items, not as the primary structure. **[read]** — [05_supporting-models.adoc](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/adoc/05_supporting-models.adoc)

### Inferences
- req42 treats the domain model as an attachment to backlog items and the glossary as a flat term list. A vault that has dedicated domain-modelling agents inverts this: the domain model and glossary become first-class, and backlog items reference them. req42 gives no structure for that; Volere section 7 (business data model and data dictionary) and DDD-style bounded contexts (as in OpenSpec's per-domain specs, see section 6) are the nearer models.

### Gaps
- Not researched; *unverified recall*:
  - User story mapping (Patton): backbone of user activities → tasks left to right in narrative order, details stacked below, horizontal slices as releases.
  - Impact mapping (Adzic): Goal (why) → Actors (who) → Impacts (how behaviour changes) → Deliverables (what).
  - Cockburn fully dressed use case: name, scope, level, primary actor, stakeholders and interests, preconditions, minimal and success guarantees, trigger, main success scenario, extensions, technology and data variations. Use-Case 2.0 (Jacobson, Spence, Bittner, 2011): use-case slices as the unit of work; "Use-Case 3.0" guide published by Jacobson and Cockburn later (date and content not verified).
  - KAOS: goals refined by AND/OR into requirements (assigned to software agents) and expectations (assigned to environment agents), plus obstacles; i*/GRL: actors, goals, softgoals, tasks, resources, dependencies and contributions.
  - Problem Frames (Jackson): machine, problem domains, requirement; the specification is derived from requirement plus domain assumptions ("S, K ⊢ R"). Relevant here because it separates *domain knowledge notes* from *requirement notes* from *specification notes*.
  - Shape Up pitch: problem, appetite, solution, rabbit holes, no-gos. Amazon PR-FAQ: one-page press release plus external and internal FAQ. Typical PRD: problem, goals and non-goals, users/personas, requirements, success metrics, open questions, timeline.
  - C4 (Brown) pairs with arc42 sections 3 (context) and 5 (building blocks).

---

## 6. AI-era spec-driven development formats (2025–2026)

### Takeaway
The tools differ on one axis that matters for a living specification: Spec Kit and Kiro produce one spec per *feature or change* (a record of intent that accumulates), while OpenSpec keeps one spec per *domain/capability* as the description of current behaviour and expresses each change as a delta (ADDED/MODIFIED/REMOVED requirements) merged into it on archive. Published criticism (Böckeler, Thoughtworks Radar "Assess") centres on review burden and overkill for small changes, and on the unproven state of spec-as-source.

### Cited Findings

**OpenSpec (Fission-AI), MIT**
- `openspec/specs/` is the source of truth describing how the system currently behaves, organised by **domain** — a feature area (`auth/`), component (`api/`) or bounded context (`ordering/`) — each with a `spec.md`. A spec has `## Purpose` and one or more `### Requirement:` sections; each requirement has `#### Scenario:` sections in Given/When/Then (the README example uses WHEN/THEN bullets). **[read]** — [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md), [OpenSpec README](https://github.com/Fission-AI/OpenSpec)
- A change is a folder `openspec/changes/<name>/` with `proposal.md` (intent, scope in and out, approach), `design.md` (technical approach, architecture decisions), `tasks.md` (checklist), `specs/` (delta specs mirroring the domain layout) and optional `.openspec.yaml` metadata (`schema`, `created`, `skip_specs`, `retire_capabilities`, `x-*`). **[read]** — [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md)
- Delta sections: **ADDED** (appended on archive), **MODIFIED** (replaces the existing requirement), **REMOVED** (deleted; with `retire_capabilities: true` an emptied spec file is deleted), plus **Purpose** for a brand-new spec. On archive the deltas merge into the main specs and the change folder moves to `changes/archive/` with a date prefix (e.g. `2025-01-23-add-dark-mode`), preserving proposal, design and tasks. The concepts document does not describe a RENAMED section. **[read]** — [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md)
- Content rule: a spec contains observable behaviour, inputs/outputs/error conditions, external constraints (security, privacy, reliability, compatibility) and testable scenarios; it excludes internal class or function names, library choices, step-by-step implementation and execution plans. Quick test: "if the implementation can change without changing externally visible behavior, the detail likely does not belong in the spec". Two rigour levels: Lite (default) and Full (cross-team, API/contract, migration, security/privacy, high-ambiguity changes). **[read]** — [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md)
- Commands: default profile `/openspec-explore`, `/openspec-propose <name>`, `/openspec-apply-change`, `/openspec-archive-change`; expanded profile adds new/continue/ff/verify/bulk-archive/onboard. Its own positioning: Spec Kit is "thorough but heavyweight" with rigid phase gates; Kiro ties the user to its IDE and models (project's own claims). **[read]** — [OpenSpec README](https://github.com/Fission-AI/OpenSpec)

**GitHub Spec Kit, MIT**
- Feature spec template: header (Feature Branch `###-feature-name`, Created, Status, Input); `## User Scenarios & Testing` with `### User Story N - [Title] (Priority: PN)`, each with "Why this priority", "Independent Test" and numbered Given/When/Then acceptance scenarios, plus `### Edge Cases`; `## Requirements` with `### Functional Requirements` numbered `FR-001…` in "System MUST …" form and inline `[NEEDS CLARIFICATION: …]` markers, plus `### Key Entities`; `## Success Criteria` with measurable, technology-agnostic `SC-001…`; `## Assumptions`. **[read]** — [spec-template.md](https://raw.githubusercontent.com/github/spec-kit/main/templates/spec-template.md)
- Commands on the current README: `/speckit-constitution`, `/speckit-specify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-implement`, `/speckit-converge` (implement and converge repeat until `Converged`); project memory in `.specify/memory/`; extensions write to `.specify/bugs/<slug>/` and `.specify/assessments/<slug>/`. The README links a how-to on "evolving existing specs" and a blog post on maintaining capability-level specifications; a news item refers to "Spec Kit 1.0" dated October 16, 2026. **[read; the 1.0 date is as reported by the page summary and was not cross-checked]** — [github/spec-kit](https://github.com/github/spec-kit)
- As released, Spec Kit prefers a small spec per feature and not one large spec for the whole project; there is no consensus on whether it counts as spec-anchored (Martin Heller, InfoWorld). **[search]** — [InfoWorld, four tools for SDD](https://infoworld.com/article/4171332/four-cutting-edge-tools-for-spec-driven-development.html)

**AWS Kiro**
- Each spec lives in `.kiro/specs/<feature>/` with `requirements.md` (user stories with acceptance criteria in EARS: "WHEN … THE SYSTEM SHALL …"), `design.md` and `tasks.md`. Feature specs run Requirements-First or Design-First with review between phases; Quick Spec yields the same artifacts without approval gates; bug fixes have a separate Bugfix Spec type. **[search]** — [Kiro specs docs](https://kiro.dev/docs/specs/), [Kiro feature specs](https://kiro.dev/docs/specs/feature-specs/), [Kiro concepts](https://kiro.dev/docs/specs/concepts)

**BMAD-METHOD, MIT**
- Current line is v7 (v6.12 frozen except bug fixes). Two lanes: Fast Lane (small change straight to the build-and-verify agent) and Full Depth (clarify → plan and design → slice → build and verify), with named persona agents; artifacts described as briefs, specifications, architecture and a "ticket tree" where "the ticket … is the spec at each level". **[read]** — [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD)

**Critiques and classification**
- Birgitta Böckeler, "Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl" (martinfowler.com, dated 15 October 2025 per several summaries) distinguishes **spec-first** (spec written before code for the task), **spec-anchored** (spec kept and maintained after the task) and **spec-as-source** (spec is the primary artifact; humans do not edit code). Summaries report: Kiro is the lightest and mostly spec-first; Tessl is the only one explicitly aiming at spec-as-source, with a 1:1 spec-to-code-file mapping, in beta; Kiro turned a small bug into four user stories with sixteen acceptance criteria; Spec Kit produced so many Markdown files for a medium feature that reviewing them was worse than reviewing code; she compares spec-as-source with model-driven development and warns that LLM non-determinism may add to MDD's old problems; the word "Verschlimmbesserung" is used for the risk. **[search; all from secondary summaries, original not read]** — [martinfowler.com article](https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html), [summary 1](https://github.com/phunatix/llm-wiki/blob/main/wiki/summaries/understanding-sdd-kiro-spec-kit-tessl--summary.md), [summary 2](https://daniliants.com/insights/understanding-spec-driven-development-kiro-spec-kit-and-tessl/)
- Thoughtworks Technology Radar lists spec-driven development in the **Assess** ring. **[search]** — [Thoughtworks Radar](https://www.thoughtworks.com/radar/techniques/spec-driven-development)
- Heller (InfoWorld, 2026) doubts any current tool implements spec-as-source. **[search]** — [InfoWorld](https://infoworld.com/article/4171332/four-cutting-edge-tools-for-spec-driven-development.html)
- An arXiv paper "Spec-Driven Development: …" (2602.00180, February 2026) exists; content not read. **[search]** — [arXiv 2602.00180](https://arxiv.org/html/2602.00180)

### Inferences
- What these tools get right for a living spec: (1) a stable heading grammar per requirement that agents can parse and diff (`### Requirement:` / `#### Scenario:`, `FR-nnn`, EARS lines); (2) explicit unresolved-question markers in place (`[NEEDS CLARIFICATION]`) and an Assumptions section; (3) OpenSpec's separation of *current truth* (per domain) from *change in flight* (proposal + delta) with the change record archived, which gives requirement history without versioning each note by hand.
- What they get wrong or leave open: per-feature specs (Spec Kit, Kiro) pile up and nobody consolidates them into a current description of the system; none of them has a glossary or domain-model artifact (Spec Kit's "Key Entities" is per feature; OpenSpec has none); quality requirements have no dedicated form; rationale lives in `design.md`/`proposal.md` and leaves the main spec when the change is archived; traceability to tests is by convention (scenarios are expected to be testable) with no enforced link.
- OpenSpec's whole-requirement MODIFIED delta (the full new text replaces the old) is coarse but robust for agents; it implies requirement notes should be small enough that replacing one whole is cheap — the same pressure as atomic notes.

### Gaps
- `kiro.dev`, `martinfowler.com`, Tessl and Agent OS sites not read. Kiro steering files (`product.md`, `tech.md`, `structure.md`) are *unverified recall*. Nothing found or read on Tessl's and Agent OS's file formats beyond the Böckeler summaries.
- BMAD v7 artifact names differ from what I recall for v4–v6 (PRD → architecture → sharded epics/stories); the v7 README no longer uses those terms, so older descriptions of BMAD may be out of date.
- OpenSpec's RENAMED delta section: recalled from earlier versions of its docs, not present in the concepts document read today.
- No controlled evaluation of any of these tools was found; the arXiv paper was not read.

---

## 7. Cross-cutting comparison: glossary, open questions, decisions, change history, multiple domains, traceability

### Takeaway
No single template covers all six concerns. req42 is strongest on goals, scope and glossary presence but weakest on change history and decisions; Volere is strongest on the atomic requirement, assumptions and open issues; OpenSpec is the only one with a defined change/delta mechanism and per-domain partitioning; arc42 is the only one in the family with a decision log.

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

### Takeaway
The elements present in every template examined are: purpose/goals, stakeholders or actors, scope and context boundary, functional requirements with a testable acceptance form, quality requirements, constraints, terminology, and assumptions/risks. Empirical survey data (NaPiRE) put incomplete/hidden requirements and communication flaws at the top of reported problems, which argues for explicit glossary, assumption and open-question handling more than for any particular document outline.

### Cited Findings
- Common core, by presence in the sources read: goals (req42 §1; Volere purpose; OpenSpec `## Purpose`; Spec Kit success criteria), scope boundary (req42 §3; Volere work/product scope; OpenSpec proposal scope in/out), functional requirements with acceptance form (req42 stories; Volere description + fit criterion; Spec Kit FR + Given/When/Then; OpenSpec Requirement + Scenario; Kiro story + EARS), quality requirements (req42 §6; Volere non-functional sections; OpenSpec "external constraints"), assumptions (req42 §12; Spec Kit `## Assumptions`). — [req42 master file](https://raw.githubusercontent.com/Hruschka/req42-framework/main/EN/req42-framework.adoc), [spec-template.md](https://raw.githubusercontent.com/github/spec-kit/main/templates/spec-template.md), [OpenSpec concepts.md](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/concepts.md), [Volere copy](https://www.cs.uic.edu/~i440/VolereTemplate.pdf)
- Specific to one family: assets/teams/roadmap (req42 only); satisfaction/dissatisfaction ratings and Waiting Room (Volere only); spec deltas and capability retirement (OpenSpec only); constitution/project-memory file (Spec Kit); hashtag quality labels (arc42 Q42). — same sources, plus [docs.arc42.org section 10](https://docs.arc42.org/section-10/)
- NaPiRE ("Naming the Pain in Requirements Engineering") is a family of practitioner surveys on RE status quo, problems, causes and effects; the 2014/15 analysis used data from 228 companies in 10 countries. **[search]** — [arXiv 1611.10288](https://arxiv.org/abs/1611.10288)
- Reported most critical problems: communication flaws and incomplete/hidden or underspecified requirements (Brazilian analysis of 74 organisations; Brazil–Germany comparison; Austria–Brazil study on incomplete/hidden requirements). **[search]** — [arXiv 1611.09132](https://arxiv.org/pdf/1611.09132), [arXiv 1612.00163](https://arxiv.org/pdf/1612.00163), [arXiv 1611.08833](https://arxiv.org/pdf/1611.08833)
- Template-notation evidence: the 2024 Springer comparison of EARS, MASTeR, Adv-EARS, Boilerplates and SPIDER is a meta-model comparison (formality, modularity, expressiveness), not a field experiment. **[search]** — [Springer s00766-024-00427-0](https://link.springer.com/article/10.1007/s00766-024-00427-0)
- Expert criticism of heavy specs in the AI-era tools: Böckeler's observations on review burden and small-change overkill (see section 6). **[search]** — [martinfowler.com article](https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html)

### Inferences
- The NaPiRE top problems are failures of *shared understanding*, which templates address only through three devices: a glossary, stated assumptions, and a visible list of open questions. req42 has the first two as flat lists; Spec Kit has the best in-place marker for the third.
- No evidence found that any one document outline outperforms another; the evidence that exists concerns sentence templates and problem frequencies.

### Gaps
- NaPiRE cause rankings (e.g. for moving targets) and newer NaPiRE rounds (2018 onward) were not retrieved; `napire.org` not attempted after the network failures.
- No empirical study of req42 or arc42 template usefulness was found.
- No quantitative results from the original EARS study were retrieved.
- To redo the blocked parts, these hosts must be allowed in the session's network settings: `req42.de`, `www.volere.org`, `martinfowler.com`, `kiro.dev`, `alistairmavin.com`, `context7.com`, and probably `arc42.org`, `docs.arc42.org`, `quality.arc42.org`, `www.ireb.org`, `napire.org`, `systems42.org`.

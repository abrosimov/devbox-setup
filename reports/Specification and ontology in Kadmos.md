# Kadmos already constrains the form of the future specification

Kind: an index over the eight research notes, plus what exists only in the report: the check of FPF against D-054 (§ 3), the check of the notes' proposals against kadmos decisions (§ 5), questions to the owner and the list of what was not verified (§ 8). It answers the question "which note holds a finding and what supports it" for whoever checks a claim of the design run. A section without text points to the place where the finding is recorded; there are no decisions here; the recommended options (no choice made) — `D/06_acceptance.md § 2`. Full text of the report: `git show 6800482:"reports/Спецификация и онтология в Kadmos.md"`.

`N/` — `../research_notes/Specification and ontology in Kadmos/`; `D/` — `../research_notes/Kadmos spec design/`.

**How to read the confidence marks.** Every substantive claim carries one of four labels: **[read]** — the primary file or page was read in this session (the local repositories `/home/user/kadmos`, HEAD `408316f`, and `/home/user/devbox-setup`, branch `claude/practical-carson-8cq3w9`, HEAD `649eeea`; external files from GitHub); **[search]** — only an extract from search results is known, the wording was not compared with the original; **[memory]** — the researcher's knowledge, not checked in the session; **[inference]** — a conclusion from the facts listed. Paths without a prefix belong to kadmos; the paths `AG/`, `SK/`, `CMD/`, `BIN/` are `roles/devbox/files/dot_ai/agents/`, `…/dot_ai/skills/`, `…/dot_ai/commands/`, `roles/devbox/files/dot_claude/bin/` in devbox-setup. The PR number 229 was not confirmed through git (no `gh` call was made); the branch name and the commits match the task description.

## 1. Kadmos has 17 note kinds and none for a specification

### What actually exists

→ `N/kadmos_entity_model.md § 1, § 3, § 4`

### Accepted decisions that constrain the design

→ `N/kadmos_entity_model.md § 5, § 6`; `N/identifier_schemes.md § A1`

### What is planned and what contradicts itself

→ `N/kadmos_entity_model.md § 3, § 5`

### Where devbox-setup is out of date relative to kadmos

→ `N/current_agents_and_artifacts.md § 2`

## 2. Three agents write monoliths into a directory that no longer exists

→ `N/current_agents_and_artifacts.md § 1, § 3, § 5, § 7`

## 3. req42 gives boxes, Volere a card, OpenSpec a delta

### No template covers all six concerns

→ `N/req42_and_requirements_templates.md § 7, § 6`

### "Requirements as text" tools converge on one item schema

→ `N/requirements_as_linked_notes.md § 1`

### What FPF gives — with a warning about the edition

→ `N/fpf_patterns.md` "Edition warning", Q1, Q2, Q5

One divergence of FPF from kadmos must be named outright: the research note derives from the E.15 classes that correcting typos and wording in place (Δ-0/Δ-1) is admissible, whereas D-054 requires a successor even to correct a fact. Under kadmos rules the Δ classes are fit as a *mark of the kind of change on the successor*, but not as a permission to edit **[inference]**.

## 4. Candidate entities and the link vocabulary

### Requirements and their neighbours

→ `N/kadmos_entity_model.md § 3`; `N/fpf_patterns.md` Q4; recommended options for the set of kinds (no choice made) — `D/06_acceptance.md § 2`

### Terms, concepts, designations

→ `N/glossary_ontology_evolution.md § 1`; `N/kadmos_entity_model.md § 4`

### Relations between concepts and between contexts

→ `N/glossary_ontology_evolution.md § 3, § 5`; `N/fpf_patterns.md` Q1

### Links to decisions and open questions

→ `N/requirements_as_linked_notes.md § 3`; `N/fpf_patterns.md` Q6

## 5. Evolution with immutable notes

→ `N/kadmos_entity_model.md § 5`; `N/glossary_ontology_evolution.md § 6`; `N/requirements_as_linked_notes.md § 5`; `N/identifier_schemes.md § B5`

There are three different statements about repointing links. Kadmos today does not repoint links in landed bodies **[read]** (`N/kadmos_entity_model.md § 5`). The owner established that a link's target may change (`D/00_owner_brief.md § 7`). The candidate mechanism — `D/05_revised_candidates.md § 2.2`.

The criterion "revision or new identity" and the consequence for kadmos (the same requirement across successors is found only by walking the `supersedes` chain) — `N/identifier_schemes.md § B5`, `N/requirements_as_linked_notes.md § 5`. The notes disagree: one concludes that "for immutable notes a single typed id is enough, since nothing gets renamed", the other that the absence of a chain key is the main hole; both conclusions are right at their own level: a note's address needs no second layer, but an *item* does, if coverage and links from code are to survive refinements **[inference]**.

Three more proposals from the notes collide with accepted decisions and are therefore listed as candidates, not as findings. Storing only `supersedes` on the new note and deriving the reverse direction contradicts D-064, which requires `superseded_by` on the predecessor (frontmatter may be edited). Fields `valid_from`/`valid_to` for distinguishing "the world changed" from "we corrected the record" have no precedent in kadmos; transaction time is indeed given for free by Git, and in requirements management tools no bitemporal modelling was found at all — weak evidence of absence. Pinning a link to a version of a definition (`uses_terms: ctx/concept@version`) runs into D-065: "No version travels in a link". The empirical evidence on link decay — `N/requirements_as_linked_notes.md § 5`. No studies were found of agents *maintaining* a requirements graph or a glossary over time.

## 6. Identifiers: three keys, and none survives a successor

### How the scheme works today

→ `N/identifier_schemes.md § A1`

### Pains: acknowledged by documents and inferred

→ `N/identifier_schemes.md § A1, § A3`

### What external practice says

→ `N/identifier_schemes.md § B1–§ B8`

### Matrix of options

→ `N/identifier_schemes.md § B9`

### Recommendation — only where the evidence holds it

→ recommended options for the identifier scheme (no choice made) — `D/06_acceptance.md § 2`

## 7. Role: the sources do not know a spec writer without the right to decide

### What the TPM does now

→ `N/product_vs_spec_writer_roles.md § A1`; `N/current_agents_and_artifacts.md § 1`

### What the sources say about separating the roles

→ `N/product_vs_spec_writer_roles.md § B1–§ B4`

### Matrix of options

→ `N/product_vs_spec_writer_roles.md` "Options matrix"

## 8. What the owner must decide and what could not be verified

### Decisions before design begins

Questions of the research stage; the current questions to the owner — `D/06_acceptance.md § 5`.

The number `O…` after a question is the row of `D/01_goals.md § 8` that adopted it; a question without a number did not go into it.

The first group concerns kadmos. Is a separate deliberation needed, or a direct instruction from the owner "ahead of cases" on the model of D-035 — or are the schemes of the descendants read first (daidalos: `INV-`/`SC-` with chains; apme: `docs/names/glossary.md`, `docs/concepts/`; nomos: claim atoms, the specification family), which are the 3–5 cases under D-007 and were not read in this research (O4). What is the atom — requirement, invariant, scenario, concept, rule — and is there a composite root ("a directory that is the specification") with its own lifecycle as against its parts. How a specification note differs from a `standard` and from a `decision`, which already "records a change of rule, vocabulary, boundary, name or schema". What answer CAD-FR-19 gets after D-065: do `covers`, `exercises`, `implements`, `verifies` remain frontmatter fields, given that the relations on code anchors were removed. Is `external-feature-requirement` reworked into a general requirement kind or does it remain a separate kind of cross-repository request (O9). What value of `type` the new kinds get, if the meaning of the `type`/`subtype` pair is not defined.

The second group is the glossary and the ontology. What is a "domain": a value of `bounded_context`, a subdirectory under the kind's home, or a separate vault; is a context entity and a context map needed (O3). Is the `term` contract extended with a status and replacement fields, and is `term` added to the root implication. Where do the preferred label and the synonyms go, if `aliases` is taken by the handle and the slug and H1 are frozen (D-006 restricts to Latin only `aliases`, not a preferred-label field: `N/kadmos_entity_model.md § 4`; `D/04_review_1_distinctions_and_facts.md § 1`); how "English only" documents (D-013) combine with a Russian-language subject domain (O10). Are succession relations finer than `supersedes` needed (rename, split, merge, withdrawal from use; "exact replacement" versus "consider"). Is a term–term link admissible as an edge field or only as a connecting note, and which closed relation vocabulary is adopted. Is the contradiction of D-040 against D-064 about a weaker mutation mode in a descendant resolved — on it depends whether a high-churn glossary can live in a `mutable` directory (O1).

The third group is identifiers. Is an item key shared by a chain of successors needed, and what then do code anchors and coverage fields carry — the revision note or the item (O2). Does the link by path (D-065) remain, or is a link by identifier with an equivalent `stale` signal admitted (O5). Which minting mechanism is adopted (two-phase minting per the direction of 2026-07-22, ranges, a short random suffix) and who owns the minting tool, if kadmos by definition holds no executable code (O8). Three or five digits for the new kinds, and what about the width migration. Is CAD-FR-30 (how each frontmatter key is formed) resolved before this or together with it.

The fourth group is roles and devbox-setup. Who writes requirements on a lean machine (O11). Does the interview happen in the main session or stay with the subagent (O7). Is the product role extended to strategy, metrics and prioritisation, and is the owner ready for new note kinds for that (O6). Does `architect` get write tools, or does the orchestrator write its notes. Who owns the quality metrics (currently declared under the TPM, written by the expert) and the glossary (currently under the modeller, who gets skipped). How one invariant is split between the expert (prose) and the modeller (predicate) with an immutable body — are these two notes with replacement, or one note written twice before landing. Does `bdd-spec-writer` exist. Does the subagent write the notes itself, or does the main session write them, as it does today for feedback notes. Which `step` values are added to the `Agent-Run` trailer. Does Antigravity stay on the old layout (`resolve_context.py` in `dot_agy/bin` still emits `PROJECT_DIR`) (O12). Independently of everything else, `config` and `tla-plus` need to be brought in line with D-065 — this is the only item that is a correction of a divergence rather than a design choice.

### What could not be verified

The session's network reached only `github.com`, `raw.githubusercontent.com` and web search (for one researcher `www.anthropic.com` and `claude.com` also opened); the GitHub REST API via `curl` was forbidden by the permission system. The consequences for each note are as follows.

*The kadmos entity model and the current agents* — entirely from the local repositories, **[read]**. Not verified: the definition of the `vault.v0` language and the capabilities of Lynkeus (repository out of scope); whether the vault is currently validated; the descendants' schemes; how Obsidian resolves two files with the same base name in different dated directories; whether Lynkeus enforces handle uniqueness; real instances of `spec.md`, `domain_analysis.md`, `domain_model.md`; how often the modeller is skipped; the contents of `check_stale_patterns`, `pre_edit_file_ownership_guard.py`, the skills `agent-base-protocol` and `response-templates`, the agents `adr_*`; the PR number 229.

*req42 and requirement templates* — req42, Spec Kit, OpenSpec, BMAD **[read]** from GitHub; Volere, 29148, IREB, EARS, Planguage, Kiro, arc42/Q42, systems42, Böckeler's critique, NaPiRE — **[search]**. Only **[memory]**: the full list of the 27 Volere sections, the characteristics and attributes of 29148, the exact EARS phrase templates and the figures of the original study, MASTeR, the INCOSE rules, Gherkin, ISO 25010:2023, and also all the structural alternatives (story mapping, impact mapping, use cases, KAOS, Problem Frames, PR-FAQ).

*Requirements as linked notes* — Doorstop, StrictDoc, OFT, TRLC, LOBSTER, OSLC RM, MADR, OpenSpec **[read]**; Sphinx-Needs, mlx.traceability, GitLab, Xray, SysML v1/v2, ReqIF, DO-178C, Nygard, Fowler, Y-statements, Zettelkasten, Matuschak, Breadcrumbs, Dataview, Bases, DOORS and all the empirical work on traceability (including the figures of Mäder and Egyed and an F1 of about 80 % for link recovery by models) — **[search]**, not one figure checked against the paper.

*Glossary and ontology* — SSSOM, OpenMetadata, DataHub, qSKOS, ROBOT, OBO, Contextive (README), ddd-crew, gist **[read]**; ISO 704 only from its table of contents; ISO 1087, 10241-1, 16642, 12620, 25964, TBX, the SKOS Primer and SKOS-XL, OWL 2, SHACL, PROV-O, PAV, DCMI, Evans, EventStorming, Domain Storytelling, Context Mapper, ORM, OntoClean, UFO, METHONTOLOGY, NeOn, Stojanovic, Klein, KGCL, the mechanics of SNOMED RF2, Apache Atlas, the IREB glossary rules, Adams — **[memory]**; wording, clause numbers and version numbers need re-checking before normative citation. No controlled measurement of a glossary's effect on requirement defects was found; a glossary removes only lexical ambiguity.

*Identifiers* — kadmos, the OBO policy, the TypeID specification, StrictDoc (partly) **[read]**; GO, SNOMED, ARK/NOID, Alembic, Doorstop, Sphinx-Needs, OFT, SysML v2, Denote, jj, Wikidata lexemes, log4brains, MADR #28, the BoundaryML benchmark and practitioner reports on UUIDs — **[search]**; W3C "Cool URIs", SKOS, Wikidata Q/P, MeSH, LOINC, RFC 9562, ULID, KSUID, NanoID, Stripe, Crockford, Kubernetes, ReqIF, the URN RFCs, Rust RFC, KEP, PEP, Django, Rails, org-roam, Dendron, Polarion/DOORS — **[memory]**. The birthday arithmetic for short random suffixes and the token estimates are the researcher's calculations; no tokenizer was run.

*Roles* — the devbox-setup files, MetaGPT, BMAD v7, VoltAgent, wshobson, Spec Kit, OpenSpec, Agent OS, Superpowers, the MAST README, three Anthropic texts **[read]**; the Scrum Guide, scrum.org, SAFe, Cagan, Torres, MAST (paper), Cognition, Kiro — **[search]**; Shape Up, Amazon, BABOK, the details of IREB and Wiegers, Volere, INCOSE, DDD, DAMA, OBO governance, the anti-patterns "Clerk"/"Story Writer"/"proxy", the MAST category shares, all metric and prioritisation frameworks — **[memory]**.

*FPF* — only the vendored snapshot; no comparison with upstream was made, the file `references/upstream-snapshot.json` was not opened; the bodies of the patterns F.1, F.0.2, F.14–F.16, C.3.3, C.3.5, A.6.RCD, A.19.CHR, B.4, C.27, C.11, E.17.2, C.41 and of all DPFs (including Semantic Integration Engineering and Knowledge-Corpus Access Engineering, the closest to the subject) were not read.

For a verification pass, the following must be added to the network allowlist: `req42.de`, `www.volere.org`, `arc42.org`, `docs.arc42.org`, `quality.arc42.org`, `systems42.org`, `www.ireb.org`, `iiba.org`, `napire.org`, `alistairmavin.com`, `martinfowler.com`, `kiro.dev`, `tessl.io`, `context7.com`; `www.w3.org`, `www.iso.org`, `www.omg.org`, `open-services.net`, `docs.oasis-open-projects.org`, `www.rfc-editor.org`, `obofoundry.org`, `geneontology.org`, `docs.snomed.org`, `www.wikidata.org`, `wikipedia.org`, `linkml.io`, `mapping-commons.github.io`, `oops.linkeddata.es`, `docs.contextive.tech`, `contextmapper.org`; `strictdoc.readthedocs.io`, `sphinx-needs.readthedocs.io`, `doorstop.readthedocs.io`, `boundaryml.com`, `thomvaill.github.io`, `zettelkasten.de`, `protesilaos.com`, `www.orgroam.com`, `wiki.dendron.so`, `cognitect.com`; `arxiv.org`, `scrumguides.org`, `www.scrum.org`, `svpg.com`, `basecamp.com`, `scaledagileframework.com`, `producttalk.org`, `incose.org`, `cognition.ai`, `openai.com`. Separately from the network, read access is needed to the repositories of Lynkeus and of the descendants (daidalos, apme, nomos).

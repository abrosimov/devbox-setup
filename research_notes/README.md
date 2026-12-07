# The project specification in kadmos: entry and return point

Kind: the orchestrator's note for resuming the work. It holds neither the owner's words nor decisions:
both lie behind the links. `D/` — `Kadmos spec design/`, `N/` — `Specification and ontology in Kadmos/`.

## 1. What we are looking for and what is open

We are looking for the owner's choice: how to keep a project specification as short notes in a kadmos
vault, and how to change kadmos and the three agents for that. The choice has not been made; nothing
has been implemented.

The owner is reading `D/06_acceptance.md` and stopped at § 2.0, paragraph **"Three spellings of a
composite identifier"**, line 137 (the paragraph concerns Options 2 and 3). The Russian text the owner
read is `git show 7ffc64e:"research_notes/Kadmos spec design/06_acceptance.md"`; in it, lines 1–137
are byte-for-byte the same as at commit `6800482`, and below them one line (537) was changed and
section 8 was added. The English translation keeps the file line-for-line, so line 137 still marks
the same place.

What we expect from the owner: questions and clarifications on `D/06_acceptance.md`, then answers to
V1–V6.

## 2. The next operation

It is started by a message from the owner. Method:

1. Answer from the corpus, starting at the place the question names.
2. If the corpus has no answer, say so and check in the `kadmos` and `devbox-setup` repositories;
   do not fill the gap by invention.
3. If the answer changes text the owner has read, record the correction as a line in
   `D/06_acceptance.md § 8`, without rewriting lines 1–137.
4. After the choice — the changes in kadmos and in the agents, in the order of `D/06_acceptance.md § 4`.

## 3. What has which status

| Status | Where |
|---|---|
| The owner's words, verbatim | `D/00_owner_brief.md § 2` (task, keys, TPM role, constraints), `§ 7` (immutability and links), `§ 8` (trimming the corpus) |
| The orchestrator's reading | the other sections of `D/00_owner_brief.md` |
| Acceptance recommendations, not decisions | `D/06_acceptance.md § 1` (verdicts), `§ 2` (three options), `§ 4` (order of adoption), the last paragraph "My preference" |
| Not verified | `D/06_acceptance.md § 6`; limits of the research — `../reports/Specification and ontology in Kadmos.md § 8` |
| Corrections to the part already read | `D/06_acceptance.md § 8` |

**Three options** — `D/06_acceptance.md § 2`: "Option 1" (KN + A2), "Option 2" (NE-w + A2),
"Option 3" (NE-n + A2); comparison — `§ 3`.

**Questions to the owner** — `D/06_acceptance.md § 5`: V1 the concept identifier and its spelling · V2 the
form of identifiers in descendant vaults · V3 who asks the product questions · V4 where a dependent
note's undecided state is visible · V5 the judgement after a rewording · V6 the vault of the work
profile. Which earlier question became which — `D/06_acceptance.md § 8`.

## 4. Map of the corpus

Files `00`–`06` are in the order of the run, not of authority: the owner's words are strongest of all;
when they disagree, `D/05_revised_candidates.md` prevails over `02_planner_detail.md` and
`03_design_space.md`.
Uses: the owner's choice (U1), resuming (U2), implementation (U3), checking the basis (U4),
setting up the next run (U5).

| File | Which question it answers | For what |
|---|---|---|
| `D/00_owner_brief.md` | what the owner asked and ruled; how the runs were set up | U1 U2 U4 U5 |
| `D/01_goals.md` | what the numbers K, S, G, T, C, O mean that the other files refer to | U2 U3 U4 |
| `D/02_planner_detail.md` | which implementation details the planners proposed beyond `05` | U3 |
| `D/03_design_space.md` | which axes, combinations and forms were considered and what did not work | U4 U1 |
| `D/04_review_1_distinctions_and_facts.md` | what the repositories say (facts E1–E18); which findings still stand | U3 U4 |
| `D/04_review_2_strategy_and_quality.md` | which assumption about the rate of change the numbers rest on; which findings still stand | U4 |
| `D/05_revised_candidates.md` | how the shared base, the agent arrangements, K0 and the forms are built; what reverses the comparison; the fate of each finding | U3 U4 |
| `D/06_acceptance.md` | what is recommended to the owner and which questions he answers | U1 U2 |
| `N/kadmos_entity_model.md` | what kadmos holds and has already decided | U3 U4 |
| `N/identifier_schemes.md` | how kadmos identifies notes; what external practice shows | U3 U4 |
| `N/current_agents_and_artifacts.md` | what the three agents write today and who reads it | U3 |
| `N/product_vs_spec_writer_roles.md` | what in the TPM's work is judgement and what is mechanics; which role options were rejected | U3 U4 |
| `N/req42_and_requirements_templates.md` | what requirement templates prescribe and what they leave open | U4 U1 |
| `N/requirements_as_linked_notes.md` | how plain-text tools keep an item, links, changes, checks, code anchors | U3 U4 |
| `N/glossary_ontology_evolution.md` | what a glossary entry needs: relations, mappings, change kinds, checks | U3 U4 |
| `N/fpf_patterns.md` | which FPF patterns bear on the matter and where they are in the vendored edition | U3 U4 U5 |
| `../reports/Specification and ontology in Kadmos.md` | which note holds a finding; where the notes disagree with kadmos decisions | U4 U5 |

Superseded and awaiting deletion: `D/02_planner_A_identity_first.md`, `D/02_planner_B_prose_first.md`,
`D/02_planner_C_meaning_first.md`, `D/02_planner_D_agents_first.md`, `D/03_consolidated_candidates.md` —
what remained of them was moved to `D/02_planner_detail.md` and `D/03_design_space.md`; they stay in the
tree until the owner explicitly approves the deletion; the same texts — `git show 6800482:"research_notes/Kadmos spec design/<file>"`.

## 5. How the corpus was trimmed

Verbatim repetition was removed (8-grams shared between files: 7.89 % → 2.08 % of words); restatement
in other words remained in four places, and the volume is 100,645 words against a ceiling of 92,000 and
the previous 220,567.
The acceptance of the trim, the plan, the reviews and the verbatim prompts of every agent of the run —
`git show 233fcd3:research_notes/_trim/<file>` (`06_acceptance_of_trim.md`, `prompts.md`); this
directory is not in the tree. The text before the trim —
`git show 6800482:"<path>"`. The causes of the repetition and the rules for the next run —
`D/00_owner_brief.md § 9`.

Which commits of kadmos and devbox-setup were read — the header of `../reports/Specification and ontology in Kadmos.md`.

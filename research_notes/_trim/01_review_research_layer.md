# 01 — review of the research layer

## 0. Keys

| key | meaning |
|---|---|
| P | `reports/Спецификация и онтология в Kadmos.md` |
| K | `kadmos_entity_model.md` |
| I | `identifier_schemes.md` |
| A | `current_agents_and_artifacts.md` |
| R | `product_vs_spec_writer_roles.md` |
| Q | `req42_and_requirements_templates.md` |
| L | `requirements_as_linked_notes.md` |
| G | `glossary_ontology_evolution.md` |
| F | `fpf_patterns.md` |
| 00, 01, PA–PD, 03, R1, R2, 05, 06 | files of `research_notes/Kadmos spec design/` (owner brief, goals, planners A–D, consolidated, reviews 1–2, revised, acceptance) |
| words | whitespace-separated tokens; section rows exclude their `### Takeaway`, which is counted once per file |
| used by design run? | "yes: X:n" = explicit citation at that line; "keyword only" = the source name occurs in the planner, the note is not cited; "via X" = used through the note it restates |
| DR-n / S-n | rows of tables 2 and 4 |

## 1. Section map

| file | section (heading, lines) | words | kind | uses | used by design run? | canonical home if restated | verdict | reason |
|---|---|---|---|---|---|---|---|---|
| P | preamble (tag legend, provenance, lead) (1-6) | 344 | method-trail + restates P §1–§8 | U2,U4 | yes: 01 cites report | — | keep shortened | keep legend + branch/commit; lead restates body |
| P | §1 Что есть на самом деле (7-16) | 321 | restates K §1,§3,§4 | U3 | via K | K §1, §3, §4 | replace by link | DR-29; carries descendant inference (S-4) |
| P | §1 Принятые решения… (17-28) | 512 | restates K §2,§5,§6 | U3,U4 | via K | K §5, §6; I §A1 | replace by link | DR-1, DR-2; S-5 uncorrected |
| P | §1 Что запланировано… (29-34) | 211 | restates K §3,§5 | U3 | via K | K §3; K §5 "Documents that contradict…" | replace by link | DR-3 |
| P | §1 Где devbox-setup устарел (35-38) | 99 | restates A §2 | U3 | via A (06 M0) | A §2 | replace by link | DR-4 |
| P | §2 Три агента… (39-52) | 633 | restates A §1,§3,§5,§7 | U3 | via A | A §1, §3, §5, §7 | replace by link | DR-5 |
| P | §3 Ни один шаблон… (53-77) | 907 | restates Q §1–§7 (table = Q §7) | U4 | no | Q §7; Q §6 | replace by link | DR-8, DR-9, DR-18, DR-25 |
| P | §3 Инструменты «требования как текст»… (78-81) | 147 | restates L §1 | U4 | no | L §1 | replace by link | DR-12 |
| P | §3 Что даёт FPF… (82-93) | 575 | restates F Q1–Q5,Q9 + unique reconciliation (E.15 Δ vs D-054) | U4 | partly: PA:73 edition | F preamble, Q1, Q2, Q5 | keep shortened | keep only the reconciliation; DR-20 |
| P | §4 Требования и их соседи (94-103) | 264 | inference; restates K §3, Q §2, F Q4 | U4 | superseded by 05/06 | K §3; F Q4 | replace by link | candidate list superseded by design run |
| P | §4 Термины, понятия, обозначения (104-109) | 241 | restates G §1,§2; K §4 | U3 | via G | G §1; K §4 | replace by link | DR-14, DR-15; S-6 |
| P | §4 Отношения между понятиями… (110-119) | 471 | restates G §3,§5; F Q1,Q3 | U3 | via G/F | G §3, §5; F Q1 | replace by link | DR-16 |
| P | §4 Связи со решениями… (120-123) | 186 | restates L §3; F Q6 | U4 | no | L §3; F Q6 | replace by link | DR-10 |
| P | §5 Эволюция при неизменяемых заметках (124-137) | 700 | restates K §5, G §6, I §B5, L §5 + unique cross-note reconciliations (P:136) | U3,U4 | yes: 06 (revision in key, change vocabulary) | K §5; G §6; L §5 | keep shortened | keep reconciliation paragraphs only; DR-2, DR-11, DR-13 |
| P | §6 Как устроена схема сегодня (138-147) | 353 | restates I §A1 | U3 | via I | I §A1 | replace by link | DR-1 |
| P | §6 Боли… (148-153) | 321 | restates I §A1, §A3 | U4 | via I | I §A1 "Parallel branches"; I §A3 | replace by link | DR-7 |
| P | §6 Что говорит внешняя практика (154-167) | 583 | restates I §B1–§B8 | U4 | via I | I §B1–§B8 | replace by link | DR-13, DR-21, DR-22 |
| P | §6 Матрица вариантов (168-188) | 773 | restates I §B9 (same matrix) | U4 | via I | I §B9 | replace by link | DR-24 |
| P | §6 Рекомендация… (189-194) | 278 | inference, superseded | U4 | superseded: 06 chosen scheme | 06_acceptance (chosen id scheme) | replace by link | S-8; history in git |
| P | §7 Что TPM делает сейчас (195-219) | 508 | restates R §A1; A §1 | U3 | via R | R §A1; A §1 | replace by link | DR-5, DR-6 |
| P | §7 Что говорят источники… (220-227) | 494 | restates R §B1–§B4 | U4 | via R | R §B1–§B4 | replace by link | DR-17, DR-23 |
| P | §7 Матрица вариантов (228-249) | 740 | restates R § Options matrix | U4 | via R | R § Options matrix | replace by link | DR-24 |
| P | §8 Решения до начала проектирования (250-261) | 527 | unique list (owner questions), partly answered | U1 | yes: 00_owner_brief, 06 | 06_acceptance for answered items | keep shortened | keep only items still open after 06 |
| P | §8 Что не удалось проверить (262-281) | 576 | gaps list + method-trail (host allowlist, per-note tag inventory) | U4,U5 | no | this section is the single home (DR-26) | keep shortened | only place that re-tags I/G items as search; drop allowlist to U5 line |
| P | Заключение (282-287) | 271 | restates P preamble, §8 | none | no | P §8 | cut | second summary of the same report |
| K | preamble (1-4) | 66 | method-trail (source repo, commit) | U4 | — | — | keep | provenance |
| K | §1 note kinds (5-72) | 1503 | unique finding (kind table) + restates I §A1 (schema carrier, handles) | U3,U4 | yes: PA:37, PB:53, 06 | I §A1 for id fields | keep shortened | DR-1: drop id/handle bullets |
| K | §2 link/relation types (73-103) | 829 | unique finding (link grammar, resolution outcomes) | U3 | yes: 06 (kadmos-links stale/renamed) | — | keep | home of links half of DR-1; S-5 |
| K | §3 requirement entity (104-156) | 1208 | unique finding (CAD-FR list) + inference (K:151) | U3,U4 | yes: 06 (CAD-FR-19/24/32) | — | keep | home DR-3; S-4 |
| K | §4 vocabulary/ (157-183) | 856 | unique finding | U3 | yes: 06 (D-005 term fields) | — | keep | home DR-16 (kadmos side) |
| K | §5 mutation/retention/lifecycle (184-225) | 1090 | unique finding + inference | U3,U4 | yes: 06 (D-062/D-064 override) | — | keep | home DR-2; S-5 |
| K | §6 decisions and open questions (226-284) | 1105 | unique finding (decision gists, OQ list) | U3,U4 | yes: PA:917, 06 | — | keep shortened | gists repeat §1–§5 wording |
| K | §7 what kadmos does not do (285-305) | 432 | unique finding | U4 | not found | — | keep shortened | small; overlaps §6 deferred items |
| K | §8 gaps for the extension (306-337) | 691 | inference; restates §3–§6 Inferences | U4 | yes: 00, 01 (as input); superseded by 05/06 | 06_acceptance for (b),(d) | keep shortened | DR-27, DR-28; S-5, S-6 |
| K | all `### Takeaway` blocks (8) (in each ##) | 466 | restates own `### Cited Findings` | U2 (index only) | no | the section each opens | cut | DR-28 |
| I | preamble (legend) (1-10) | 127 | method-trail | U4 | — | — | keep shortened | legend merges read/search (S-1) |
| I | §A1 kadmos today (11-88) | 2004 | unique finding | U3,U4 | yes: PA:56,243,562,571,596,953; 06 K7 | — | keep | home DR-1 (ids), DR-7 |
| I | §A2 devbox-setup id conventions (89-110) | 329 | restates A §2, §7 | U3 | yes: PA:159,555 | A §2; A §7 "id-style" table | replace by link | DR-3, DR-4, DR-5 |
| I | §A3 pain points (111-140) | 543 | inference; restates §A1, K §5 | U4 | yes: 06 K7 | I §A1; K §5 | keep shortened | DR-2, DR-7; S-5 |
| I | §B1 opaque vs meaningful (141-166) | 683 | evidence table | U4 | keyword only: PA, PC, PD (OBO/SNOMED) | G §6 for obsoletion; G §2 for SKOS | keep shortened | DR-13, DR-14; S-1 |
| I | §B2 counters and concurrency (167-197) | 741 | evidence table | U4 | no (MADR/Doorstop 0 hits) | L §1 for tool id formats | keep shortened | collision evidence unique; DR-10, DR-12 |
| I | §B3 decentralised ids (198-227) | 808 | unique finding | U4 | yes: PA:34 | — | keep shortened | rejected family; home DR-21 |
| I | §B4 hierarchical/namespaced (228-254) | 596 | evidence table | U4 | indirect: 06 (domain in key) | G §3, §5 for context homonyms | keep shortened | DR-16 |
| I | §B5 versions in the key (255-281) | 478 | unique finding | U3,U4 | yes: PA:34,208,872; 06 | L §5 for OFT mechanism | keep | DR-11 (criteria half) |
| I | §B6 dual/triple identifiers (282-305) | 516 | evidence table | U4 | yes: PB:1371 | L §1 (StrictDoc MID/UID); I §B3 (jj) | keep shortened | DR-12, DR-21 |
| I | §B7 human and LLM factors (306-331) | 598 | unique finding (blog-level) | U4 | yes: PA:505,1069 | — | keep | home DR-22 |
| I | §B8 glossary identity (332-357) | 538 | restates G §1,§2,§6; F Q1 | U4 | no | G §1, §2, §6; F Q1 | replace by link | DR-13–DR-16, DR-20; S-7 |
| I | §B9 comparison matrix (358-399) | 1334 | options matrix (evidence column unique) + gaps/method-trail | U4 | yes: PA; superseded by 05/06 choice | — | keep shortened | home DR-24 (ids); drop allowlist (DR-26) |
| I | all `### Takeaway` blocks (12) (in each ##) | 787 | restates own `### Cited Findings` | U2 (index only) | no | the section each opens | cut | DR-28 |
| A | preamble (1-4) | 45 | method-trail (branch, paths) | U4 | — | — | keep | provenance |
| A | §1 three agents today (5-64) | 1701 | unique finding | U3 | yes: PD:11 | — | keep | home DR-5 |
| A | §2 config skill homes (65-104) | 925 | unique finding | U3 | yes: 06 M0 | — | keep | home DR-4; S-3 |
| A | §3 consumers (105-163) | 1348 | unique finding (file:line inventory) | U3 | yes: PD; 06 (migration size, lean) | — | keep | migration input |
| A | §4 Codex adapters (164-182) | 261 | unique finding | U3 | keyword only (Codex in 01–06) | — | keep | small, single home |
| A | §5 PR #229 for the vault (183-207) | 710 | unique finding + restates K §5 | U3 | yes: PD (Agent-Run), 06 (agent_artifacts) | K §5 for lifecycle | keep shortened | DR-2 |
| A | §6 evals and tests (208-228) | 219 | unique finding | U3 | not found | — | keep | small, single home |
| A | §7 inconsistencies (229-261) | 1222 | restates §1–§3,§5 + unique id-style table | U3,U4 | yes: 06 M0 | A §1, §2, §3 | keep shortened | DR-4, DR-5, DR-6 |
| A | all `### Takeaway` blocks (7) (in each ##) | 355 | restates own `### Cited Findings` | U2 (index only) | no | the section each opens | cut | DR-28 |
| R | preamble (legend, scope) (1-7) | 169 | method-trail | U4 | — | — | keep shortened | keep legend |
| R | §A1 TPM today: judgement vs mechanics (8-44) | 962 | restates A §1 + unique finding (line-range split) | U3,U4 | yes: PA:294, PD:12 | A §1 for inventory | keep shortened | DR-5 |
| R | §A2 overlap with other agents (45-78) | 810 | restates A §1,§2; K §3 | U3 | via A | A §1, §2; K §3 | replace by link | DR-3, DR-4, DR-5; S-10 |
| R | §A3 ownership, skills precedent, lean (79-107) | 592 | unique finding | U3 | yes: PD; 06 (lean exclude) | — | keep | home DR-6 |
| R | §B1 human role models (108-144) | 1268 | evidence table (mostly recall) | U4 | no (IREB/Scrum 0 hits) | G §8 for IREB glossary rule | keep shortened | DR-17; S-10 |
| R | §B2 spec writer separate? (145-173) | 680 | evidence table + inference | U4 | indirect: 06 (read-only auditor) | L §3 for ADR practice | keep shortened | DR-10, DR-17 |
| R | §B3 multi-agent pipelines (174-221) | 1678 | evidence table | U4 | keyword only: PD (OpenSpec, BMAD) | Q §6 for file formats | keep shortened | DR-8, DR-9, DR-19; role structure unique |
| R | §B4 agent-vs-skill criterion (222-252) | 609 | unique finding + inference | U4 | indirect: 06 (skill for mechanics) | — | keep | home DR-23 |
| R | §B5 PM beyond requirements (253-291) | 780 | inference (new kinds table) | U1,U4 | no | — | keep shortened | unused preparation; one table carries it |
| R | § Options matrix (292-332) | 1273 | options matrix + restates §A3, §B3, §B4 | U4 | yes: 05/06 (role options) | — | keep shortened | home DR-24 (roles); recap blocks are DR-23, DR-6 |
| R | all `### Takeaway` blocks (9) (in each ##) | 656 | restates own `### Cited Findings` | U2 (index only) | no | the section each opens | cut | DR-28 |
| Q | preamble (legend) (1-6) | 125 | method-trail | U4 | — | — | keep shortened | keep legend |
| Q | §1 req42 (7-55) | 1364 | unique finding | U3,U4 | no (0 hits for req42 in 01–06) | — | keep shortened | owner asked about req42; long section list |
| Q | §2 Volere (56-81) | 541 | unique finding | U4 | keyword only: PB (fit criterion) | — | keep shortened | home DR-18 |
| Q | §3 29148 / IEEE 830 / IREB (82-106) | 385 | evidence + gaps list (203 w) | U4 | no | G §8 for IREB glossary | keep shortened | gaps exceed findings; DR-17 |
| Q | §4 sentence-level notations (107-138) | 677 | evidence + gaps list (301 w) | U3 | keyword only: 01, PB (EARS) | — | keep shortened | home DR-19; gaps exceed findings |
| Q | §5 structure-level alternatives (139-163) | 388 | evidence (83 w) + gaps list (214 w) | none | no | — | cut | findings thinner than gaps; no use named |
| Q | §6 AI-era formats (164-207) | 1119 | unique finding | U4 | keyword only: PD (OpenSpec) | — | keep shortened | home DR-8, DR-9; S-9 |
| Q | §7 cross-cutting comparison (208-232) | 394 | evidence table; restates §1–§6 | U1,U4 | no | — | keep | home DR-25; compact |
| Q | §8 common core, empirical evidence (233-255) | 404 | inference + evidence; repeats §4 (EARS study) | U4 | no | Q §4 | keep shortened | DR-28 |
| Q | all `### Takeaway` blocks (8) (in each ##) | 481 | restates own `### Cited Findings` | U2 (index only) | no | the section each opens | cut | DR-28 |
| L | preamble (1-4) | 73 | method-trail | U4 | — | — | keep shortened | keep tag meaning |
| L | §1 plain-text requirement tools (5-68) | 1527 | unique finding (tool schemas) | U3,U4 | keyword only: PA (OpenFastTrace) | — | keep shortened | home DR-12; StrictDoc/Doorstop/Sphinx-Needs unused |
| L | §2 interchange standards, relation types (69-102) | 653 | evidence table | U3 | no | — | keep shortened | link-vocabulary input |
| L | §3 decision records (103-128) | 529 | evidence | U4 | no (MADR/Nygard 0 hits) | — | keep shortened | home DR-10 |
| L | §4 atomic-note methods (129-152) | 422 | evidence | U4 | no (B.5.WN used instead) | F Q7 (B.5.WN) | keep shortened | unused preparation |
| L | §5 change over time (153-186) | 843 | unique finding + inference | U3,U4 | yes: PA, 06 (revision in id) | — | keep | home DR-11; S-7 |
| L | §6 coverage, checks, LLM traceability (187-213) | 451 | unique finding (check set) | U3 | no | — | keep | input for auditor checks |
| L | §7 code-to-spec anchors (214-240) | 512 | unique finding | U3 | yes: 06 (anchors) | — | keep | single home |
| L | all `### Takeaway` blocks (7) (in each ##) | 415 | restates own `### Cited Findings` | U2 (index only) | no | the section each opens | cut | DR-28 |
| G | preamble (legend) (1-4) | 105 | method-trail | U4 | — | — | keep shortened | legend merges read/search (S-2) |
| G | §1 terminology science (5-31) | 938 | unique finding | U3 | yes: PD (ISO 1087), 06 (term fields) | — | keep | home DR-15 |
| G | §2 semantic-web vocabularies (32-69) | 770 | evidence | U3,U4 | yes: PA:128 | — | keep shortened | home DR-14; S-2 |
| G | §3 software-practice approaches (70-106) | 1204 | evidence | U4 | keyword only: PB, PC, PD (bounded context) | K §4 for the kadmos rule | keep shortened | DR-16 |
| G | §4 ontology-engineering methods (107-134) | 826 | evidence | U4 | keyword only: PC (competency) | — | keep shortened | unused after planners; repeats arXiv 2507.14552 with §7 |
| G | §5 multi-domain semantics (135-165) | 775 | unique finding | U3 | yes: PC, PD (SSSOM); 06 (mapping with loss) | — | keep | home DR-16 (external) |
| G | §6 evolution over time (166-210) | 1517 | unique finding + inference (467 w) | U3,U4 | yes: 06 (change vocabulary) | — | keep shortened | home DR-13; S-7 |
| G | §7 quality rules, LLM-assisted construction (211-244) | 1243 | unique finding + inference (461 w) | U3 | no | — | keep shortened | rule set needed for auditor; inferences long |
| G | §8 requirements to terms (245-272) | 763 | evidence + inference | U4 | no | — | keep shortened | home DR-17; S-7 |
| G | all `### Takeaway` blocks (8) (in each ##) | 572 | restates own `### Cited Findings` | U2 (index only) | no | the section each opens | cut | DR-28 |
| F | preamble (edition warning) (1-7) | 136 | unique finding | U4 | yes: PA:73 | — | keep | only home of edition warning |
| F | Q1 bounded contexts and meaning (8-96) | 2581 | evidence: verbatim quotes of vendored Spec + inference | U3,U4 | yes: PC (F.9, F.17, F.18), PA:123 | vendored Spec by pattern id | keep shortened | keep ids, lines, inferences; quotes have a home in repo |
| F | Q2 lexical discipline (97-150) | 1698 | same | U3,U4 | yes: PA, PC (F.13); 06 (change vocabulary) | vendored Spec | keep shortened | home DR-20 |
| F | Q3 kinds, typing (151-208) | 1680 | same | U4 | keyword only: PC (C.2.1) | vendored Spec | keep shortened | unused after planners |
| F | Q4 requirement-like notions (209-283) | 2166 | same | U3,U4 | keyword only: PC (A.6.B, A.2.8, F.10) | vendored Spec | keep shortened | not in 03–06 |
| F | Q5 evolution (284-344) | 1606 | same | U3,U4 | keyword only: PC (E.15) | vendored Spec | keep shortened | S-7 |
| F | Q6 decision/option patterns (345-368) | 667 | same | U4 | no (E.9, A.11: 0 hits) | vendored Spec; F Q4, Q5 | keep shortened | half is cross-reference to Q4/Q5 |
| F | Q7 authoring/publication (369-415) | 1321 | same | U3 | yes: 01, PA, PB (B.5.WN only) | vendored Spec | keep shortened | E.17/E.8 part unused |
| F | Q8 how an agent applies FPF (416-447) | 984 | restates repo files (SKILL.md, USING-FPF.md) | U5 | no | `roles/devbox/files/dot_ai/skills/fpf-thinking/SKILL.md` | replace by link | source is in the repo |
| F | Q9 limits and warnings (448-481) | 945 | inference (borrow list) + evidence | U4,U5 | partly: PA (edition risk) | F preamble for edition risk | keep shortened | repeats Q1–Q7 borrow points |
| F | all `### Takeaway` blocks (9) (in each ##) | 830 | restates own `### Cited Findings` | U2 (index only) | no | the section each opens | cut | DR-28 |

## 2. Duplicate clusters

| id | subject | places | single home | why there |
|---|---|---|---|---|
| DR-1 | kadmos id scheme today (note_id, handle, counter, widths, link targets, `kadmos://`) | K §1, §2, §5, §6; I §A1; P §6 "Как устроена…", P §1 "Принятые решения…" | I §A1 (ids, minting); K §2 (links, resolution) | longest file:line evidence; planners cite I §A1 |
| DR-2 | immutability and supersession rules | K §5; I §A1 "Paths and slugs", §A3; A §5; R §B2; P §1, §5 | K §5 | reads the decisions directly |
| DR-3 | CAD-FR-19 delivery units and fields | K §3; A §2; I §A1, §A2; R §A2; P §1, §4 | K §3 | holds the whole request list |
| DR-4 | `config`/`tla-plus` skills stale against D-065; `bdd-spec-writer` absent | A §2, §7; I §A2; R §A2; P §1 "Где devbox-setup устарел", §8 | A §2 | first-hand read with file:line |
| DR-5 | TPM/DE/DM output formats, id-style disagreement, dangling `PROJECT_DIR`, no launching command | A §1, §3, §7; R §A1, §A2; I §A2; P §2, §7 | A §1 (formats), A §7 (id-style table) | R says itself it defers to A (R:6) |
| DR-6 | lean profile excludes | A §3, §7; R §A3, § Options matrix; P §7 | R §A3 | ties excludes to ownership mechanics |
| DR-7 | TASK-00080 collision, fabricated ids, CAD-FR-30 | I §A1, §A3, §B7; P §6 (twice), P §6 "Рекомендация" | I §A1 "Parallel branches" | incident quotes live only there |
| DR-8 | OpenSpec deltas, domain specs, heading identity | Q §4, §6, §7; L §3, §5; R §B3; P §3 | Q §6 | format description; L §5 keeps only the change mechanism |
| DR-9 | Spec Kit / Kiro / BMAD | Q §6; R §B3, §B5; P §3, §7 | Q §6 (formats); R §B3 (role structure) | two different questions, one home each |
| DR-10 | decision records (Nygard, MADR, supersession, numbering) | L §3; I §B2, §B5; R §B2; P §4, §6 | L §3; I §B2 for numbering collisions | — |
| DR-11 | OpenFastTrace revision in id | L §1, §5, §7; I §B2, §B5, §B9; P §3, §5 | L §5 (mechanism); I §B5 (new id vs revision) | used by 06 through both |
| DR-12 | StrictDoc / Doorstop / Sphinx-Needs id formats | L §1; I §B2, §B6; P §3 | L §1 | schema-level description |
| DR-13 | OBO / GO / SNOMED obsoletion, ids never reused | G §6; I §B1, §B5, §B8; P §5, §6 | G §6 (lifecycle); I §B1 (id structure) | — |
| DR-14 | SKOS labels and mappings | G §2, §5; I §B1, §B8; P §4 | G §2 | I tags the same facts `[prior]` |
| DR-15 | ISO 1087 / 704 / TBX concept-oriented entry | G §1; I §B8; P §4 | G §1 | — |
| DR-16 | context-local meaning, homonyms, "two terms in two contexts", CAD-FR-14 | K §4, §6; G §3, §5; I §A1, §B4, §B8; A §2, §7; F Q1; P §1, §4 | K §4 (kadmos rule); G §5 (external practice) | — |
| DR-17 | IREB glossary rules, single maintainer | G §8; Q §3; R §B1, §B2; P §7 | G §8 | — |
| DR-18 | Volere shell, fit criterion | Q §2, §7; L §3; R §B1; P §3, §4 | Q §2 | — |
| DR-19 | EARS patterns, Kiro EARS | Q §4, §6, §8; R §B3 | Q §4 | — |
| DR-20 | F.13 continuity relations, F.9 bridge kinds, C.2.1 identity, edition warning | F preamble, Q1, Q2, Q5, Q9; K §4; I §B8; P §3 | F Q2 (F.13), Q1 (F.9), preamble (edition) | line-numbered citations |
| DR-21 | jj change id vs commit id | I §A1, §A2, §B3, §B5, §B6; P §5, §6 | I §B3 | five mentions in one file |
| DR-22 | LLM agents and id reproduction | I §B7; P §6 | I §B7 | — |
| DR-23 | skills vs subagents, multi-agent cost | R §B3, §B4, § Options matrix "External evidence"; P §7 | R §B4 | — |
| DR-24 | options matrices copied whole | I §B9 ↔ P §6 "Матрица вариантов"; R § Options matrix ↔ P §7 "Матрица вариантов" | the notes | evidence column exists only there |
| DR-25 | template comparison table | Q §7 ↔ P §3 | Q §7 | — |
| DR-26 | blocked hosts, allowlist to add, tag inventories | every note preamble and `### Gaps`; I §B9 Gaps; Q §8 Gaps; P preamble, §8 "Что не удалось проверить"; `research_notes/README.md` "Что не проверено" | P §8 "Что не удалось проверить" | one statement per corpus serves U4/U5 |
| DR-27 | descendant schemas not read; they are the D-007 cases | K §3, §6, §8; P §1, §8, Заключение; README | K §8 | — |
| DR-28 | in-file repetition | all 68 `### Takeaway` blocks; K §4/§5 Inferences ↔ K §8; I §A1 ↔ §A3 ↔ §B5 Inferences; A §2 ↔ §7; L §1 ↔ §5 ↔ §7 (OFT); G §4 ↔ §7 (arXiv 2507.14552), §5 ↔ §6 (statuses); Q §4 ↔ §8 (EARS study), §1 ↔ §7; F Q6 ↔ Q4/Q5, Q9 ↔ Q1–Q7 | the `### Cited Findings` of the section | — |
| DR-29 | report restates the eight notes | P §1→K; §2→A; §3→Q, L, F; §4→K, G, L, F; §5→K, G, I, L; §6→I; §7→R; §8→all Gaps | the notes | report-only content is listed in table 3 |

## 3. Unique content at risk

| location | what (pointer only) | use that needs it |
|---|---|---|
| K §1 | kind-by-kind table | U3 |
| K §3 | CAD-FR request list with statuses | U3, U4 |
| K §5 "Documents that contradict current rules" | list | U3, U4 |
| K §6 | decision gists, open-question list | U3, U4 |
| I §A1 "Parallel branches" | incident quotes, planned two-phase mint | U4 |
| I §A1 | note_id census | U4 |
| I §B3 | collision arithmetic | U4 (why random ids were rejected) |
| I §B7 | LLM id evidence and its grade | U4 |
| I §B9 | evidence column of the matrix | U4 |
| A §3 | consumer inventory with file:line | U3 (migration) |
| A §5 | `Agent-Run` trailer, `step` values, `agent_artifacts/` | U3 |
| A §7 | id-style disagreement table | U3 |
| A §4, §6 | Codex pins, test pins | U3 |
| R §A1 | TPM line-range split judgement/mechanics | U3 |
| R §A3 | ownership hook and globs facts | U3 |
| R §B5 | new-kinds table | U1, U4 |
| R § Options matrix | rejected role options with evidence | U4 |
| Q §1 | req42 section contents, licence | U3, U4 |
| Q §7 | comparison table | U1, U4 |
| L §5 | pitfalls list | U3 |
| L §6 | check set | U3 (auditor) |
| L §7 | anchor rules | U3 |
| G §1 | minimal entry | U3 |
| G §5 | mapping-note minimum | U3 |
| G §6 | change-kind taxonomy | U3, U4 |
| G §7 | lint rule set, LLM failure modes | U3 (auditor) |
| F preamble | edition warning | U4 |
| F Q1, Q2 | F.2/F.9/F.13/F.17 citations with line numbers | U3, U4 |
| F Q9 Inferences | borrow / do-not-borrow list | U4, U5 |
| P preamble | tag legend, researched branch and commit | U4 |
| P §3 "Что даёт FPF…" | E.15 classes against D-054 | U4 |
| P §5 (P:136 and the paragraph before) | three note proposals that collide with kadmos decisions; "one id is enough" against "chain key is the gap" | U4 |
| P §8 "Решения до начала проектирования" | owner questions not yet answered by 06 | U1 |
| P §8 "Что не удалось проверить" | re-tagging of I and G items as search-only | U4 |

## 4. Stale or mis-tagged statements

| id | location | what is wrong | what corrects it |
|---|---|---|---|
| S-1 | I:7 (legend) and every `[fetched]` in I §B1–§B8 (e.g. I:148–150, 177–182, 208, 211, 234, 261, 338) | `[fetched]` covers both "read" and "returned by search"; search-only items carry the same tag as read ones | P §8 "Что не удалось проверить" (re-tags them); the note is uncorrected |
| S-2 | G:3 (legend) and the 41 `[V]` marks | `[V]` covers page read and search extract; G:47 LinkML is `[V]` while G:3 lists linkml.io as blocked | P §8 "Что не удалось проверить" |
| S-3 | A:92 | `K/vocabulary/` called empty | K §4 (it holds `.vault-spec.txtpb`) |
| S-4 | K:151; P §1 "Что есть на самом деле" (P:13 tail) | state of descendants (daidalos, apme, nomos) written as fact; source is illustrative vectors and one request | 06_acceptance §1.3; K §8 Gaps says the schemas were not read |
| S-5 | K:218, K:327; K §2; I §A3; P:21, P §5 | "links in landed bodies are not repointed" presented as a fixed constraint | `research_notes/README.md` "Что установил владелец"; 00_owner_brief §7; 06_acceptance §2.0 |
| S-6 | K:319, K §8(b); P:108 tail, P:256 | D-006 read as blocking a preferred label / non-Latin id field | 06_acceptance §1.3 (D-006 constrains `aliases` only); K:172, K:236 state the decision correctly |
| S-7 | G:62, G:199, G:263 (`valid_from`/`valid_to`, `@version`); L §5 Inferences ("store only `supersedes`"); L:57 ("one id enough"); F Q5 Inferences (in-place Δ-0/Δ-1 edits); I:350, I:387 (D-015 as standing) | inference stated without the kadmos decision it collides with (D-054, D-064, D-065), or a decision treated as closed that the owner reopened | P:136 and P §3 "Что даёт FPF…" for the collisions; 00_owner_brief §2 for D-015 |
| S-8 | P:191–193 (recommendation; context kept out of handle and path; row 12 needs D-065 revised) | superseded by the chosen scheme | 06_acceptance (id scheme decision) |
| S-9 | Q:180 area, Q §6 (Spec Kit version/date) | tagged `[read]`, taken from a page summary | no correction exists; re-tag as search |
| S-10 | R:51–56; R §B1 table | "All [read]" over line references taken from A (R:6); cells mixing a `[search]` quote with `[recall]` detail | A §1 for the line references; no correction for §B1 |
| S-11 | I §B1 (SKOS `[prior]`) against G §2 (SKOS `[V]`) | same facts, two evidence statuses | P §8 "Что не удалось проверить" (search extracts) |
| S-12 | F Q1–Q9 line numbers | valid only for the vendored edition read; "≈" lines ±5 | F preamble; F:480 |
| S-13 | A:183, A:205 | PR number unconfirmed | stated in place (A:205); not a defect, listed for U4 |

## 5. Totals (words)

| file | keep | keep shortened | replace by link | cut | total |
|---|---|---|---|---|---|
| P | 0 | 2722 | 8042 | 271 | 11035 |
| K | 4049 | 3731 | 0 | 466 | 8246 |
| I | 3080 | 5348 | 867 | 787 | 10082 |
| A | 4499 | 1932 | 0 | 355 | 6786 |
| R | 1201 | 6810 | 810 | 656 | 9477 |
| Q | 394 | 4615 | 0 | 869 | 5878 |
| L | 1806 | 3204 | 0 | 415 | 5425 |
| G | 1713 | 6428 | 0 | 572 | 8713 |
| F | 136 | 12664 | 984 | 830 | 14614 |
| all | 16878 | 47454 | 10703 | 5221 | 80256 |

## 6. FPF patterns applied, and limits of this review

| item | effect on this file |
|---|---|
| E.23 | verdicts name the located duplicate and its home (DR-n) instead of grading sections as "long"; 20 of 25 report rows came out as "replace by link" or "cut" |
| STR.18 | "used by design run?" separates explicit citation, keyword-only and no use; unused sections were kept only where a U3/U4 receiver is named |
| A.7 | legends of I and G were checked as claims about status, which produced S-1, S-2, S-11; my own "used" column is graded in the key, not asserted flat |
| limit | "used by design run?" rests on a grep of 01–06 for note names and source names plus a full read of README and 06; planners, reviews and 05 were not read in full |
| limit | line numbers in table 4 are exact where given as `X:n`; where a § is given the sentence was not line-located |
| limit | "keep shortened" words are whole-section counts; no estimate of the size after shortening is made |

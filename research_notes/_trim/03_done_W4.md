# W4 done — entry layer and link check

`D/` = `research_notes/Kadmos spec design/`, `N/` = `research_notes/Спецификация и онтология в Kadmos/`, P = `reports/Спецификация и онтология в Kadmos.md`, RM = `research_notes/README.md`. Words = `LC_ALL=C.UTF-8 wc -w` (equals `len(text.split())`; plain `wc -w` in this shell's POSIX locale undercounts Cyrillic: RM reads 356 instead of 807). "Before" is commit `6800482`. Script: `research_notes/_trim/check_links.py` (`-v` every row, `--live` without the five superseded files).

## 1. Files and operations

| File | Words before → after | Operation |
|---|---|---|
| `D/06_acceptance.md` | 7,422 → 7,962 | line 537: `[Д]` appended (DS-30); § 8 appended after the last line of the baseline (lines 1–702 keep their numbers): 8.1 four corrections to lines 1–137 as place / wrong / correct / source, 8.2 question correspondence, 8.3 the C6 count |
| RM | 1,046 → 807 | rewritten as resume note and router: position, awaited input, next operation, status table of links, options and В1–В6 as labels with links, map of 17 files, superseded line, how the corpus was cut |
| `D/02_planner_detail.md` | 5,373 (header only) | one header sentence: planner files are superseded and stay until the owner approves removal |
| `D/03_design_space.md` | 8,284 (header only) | the same sentence for the planner files and the consolidated file |
| `D/00_owner_brief.md` | 2,439 → 2,471 | § 9, one sentence: cluster ids DR-, DU-, DD- are rows of maps that are not in the corpus (pointer status stated at the place of reference) |
| `N/product_vs_spec_writer_roles.md` | 6,122 → 6,128 | three line pointers into `kadmos_entity_model.md` replaced by section pointers (table 4) |
| `_trim/check_links.py` | new | the link check |

## 2. Byte identity of `06` lines 1–137

| Check | Result |
|---|---|
| `git show 6800482:"research_notes/Kadmos spec design/06_acceptance.md" \| head -137 \| cmp - <(head -137 "<file>")` | identical (no output, exit 0) |
| sha256 of the 137 lines, both sides | `513be4a2996cdea532fff7af177d568ecad94243d6886667b0ac031222b3c628` |
| `diff` of the baseline against `head -702` of the file | one line differs: 537 |
| headings, baseline against now | one added: `## 8. Поправки к прочитанной части и соответствие вопросов`; none removed, order and numbers kept |
| sub-heading titles other files link to («Три написания составного идентификатора», «S9 — общая процедура», «S9 по шагам», «Вариант 1», «Вариант 2», «Вариант 3») | present; 41 title references resolve |

## 3. Link check totals

Live files = corpus without `_trim/` and without the five superseded files.

| Class | What | Live: checked | Live: resolved | Superseded files: checked / unresolved |
|---|---|---|---|---|
| sect | `<file> § n`, `<file> § heading`, short keys (`05 § 2.7`), marks `[R §n]`, `brief §n` | 534 | 534 | 33 / 0 |
| own | bare `§ n`, "section n" read against the file it stands in | 149 | 149 | 42 / 1 |
| title | quoted sub-heading titles | 41 | 41 | — |
| ext | `<kadmos file> § heading`, checked in `/home/user/kadmos` | 26 | 26 | — |
| hist | `git show 6800482:"<path>"`, path at the commit | 26 | 26 | — |
| line | line ranges of history references and of `Source:` lines | 38 | 38 | 2 / 0 |
| path | absolute paths and corpus file names | 452 | 452 | 33 / 0 |
| id | R1-…, R2-…, Р1-…, Р2-… in `05 § 11`; G, T, S, C, O, K numbers; E-facts; Q-A…Q-J; В1–В6 | 856 | 856 | not checked |
| total | | 2,122 | 2,122 | 110 / 1 |

| Other outcome | Count | Location | Detail |
|---|---|---|---|
| repaired | 3 | `N/product_vs_spec_writer_roles.md` lines 108, 166, 196 | `kadmos_entity_model.md:186-187`, `:288`, `:229` pointed at `### Takeaway` blocks W1 removed → `§ 5`, `§ 7`, `§ 6` |
| corrected status sentences | 3 | `D/02_planner_detail.md` header; `D/03_design_space.md` header; `D/00_owner_brief.md § 9` | "removed from the tree" was false; cluster ids had no stated home |
| unresolved, live | 0 | — | — |
| unresolved, superseded | 1 | `D/02_planner_C_meaning_first.md:31` "goals §1.5" | false alarm of the script: it means `01_goals.md § 1.5`, which exists; file not editable |
| not checked | 1 | `N/current_agents_and_artifacts.md:218` `domain_model.md § "Ubiquitous Language"` | an agent artefact template, not a corpus file |
| quoted claim, not a title | 1 | `D/05_revised_candidates.md:1191` | names a claim of R2 § 3.2 whose text W3 removed; the row is its ledger entry |
| names a superseded file | 15 | `D/02_planner_detail.md`, `D/03_design_space.md`, R1, R2 headers; RM | resolve while the files stay; each also has the history form |

| Not covered by the script | Checked how |
|---|---|
| row-level pointers (rule n, step n, row X, F-n, X-, Y-, N-, M-, LN- numbers) | not checked |
| whether the target says what the pointer claims | sample of 28 resolved rows read; the known cases of table 4 |
| `file:line` references into devbox-setup and kadmos files | not checked (repository evidence, not corpus links) |

## 4. Known cases from the records

| Case | Finding | Action |
|---|---|---|
| `05 § 2.7` cited for `vault_auditor` (`N/glossary_ontology_evolution.md:173`, `N/requirements_as_linked_notes.md:160`) | the role is defined in `05 § 2.7` "Vault audit" (line 286 now); § 2.10 only lists it in step M2 | none; pointer correct |
| six-writer table of the roles note § A2 | `N/product_vs_spec_writer_roles.md § A2` already carries `git show 6800482:"…"` lines 53–61; range verified (header, rule, seven rows); line 163 "(§ A2)" lands on it | none |
| FPF note Q8 Inferences | cited by no surviving file; no verdict, rule or open question rests on it; the note's header gives the return path | left cut |
| O-numbers in P § 8 | twelve numbers read against `D/01_goals.md § 8` and `06 § 8.2`: same subject at each | none |
| `D/03_design_space.md § 2, § 3` "withdrawn: `05 § 11`" | `05 § 11` does not name Y3, Y4, Y8; it resolves them through rows R1-F6, R1-F10, R1-F15, R1-KN-2; `pinned_to`, `code_follows` are stated removed in `05 § 2.1` | left; resolves in two steps |
| `05` header defines edition, stem, holder; `05 § 2.5` carries `anchors: carry \| move`; R1 heading `R1-F14`; `06 § 5` В6 | present | none |
| `[R §n]` marks of `D/01_goals.md` | resolve to P headings, which link on to the notes (two steps) | none |

## 5. `_trim/` leaks

| Kind | Count | Location | State |
|---|---|---|---|
| path or name `_trim` in a corpus file | 0 | — | — |
| ids defined only under `_trim/` (DR-, DU-, DD-) | 18 | `D/00_owner_brief.md § 9`, column "Clusters", lines 204–214 | the plan's own row for `00 § 9` requires the column; the ids resolve nowhere once `_trim/` goes; the sentence above the table now says so; removing the column is a W2-file decision |
| UQ-, DQ-, DS-, RU-, US-, OV- ids | 0 | — | — |

## 6. Plan rows assigned to W4

| Row | Status |
|---|---|
| table 3.1 RM (600 words) | done; 807 (table 8) |
| table 3.1 `06` (7,900) | done; 7,962 |
| 3.2 RM: 1–25, 92–123 rewritten; 26–44 → `00 § 2, § 7, § 8`; 45–59 → `06 § 2`; 60–80 → `06 § 5`; 81–91 → `06 § 6`, P § 8 | done |
| 3.2 `06`: lines 1–137 untouched; one edit below; § 8 | done |
| OV-8 | done: no shortening below line 137 |
| OV-11 | done: the four RM sections are links |
| OV-12 | done: nothing renamed |
| DS-9, DS-11, DS-16, DS-17 | done at `06 § 8.1` (DS-11 listed with lines 57, 252–254, 620, 655, left unresolved, tied to В4) |
| DS-15 | done at `06 § 8.3`, not re-derived |
| DS-30 | done at `06:537` |
| DS-18…DS-22 | done: sentences absent from RM |
| DS-23 | done: position by section, paragraph title, line |
| DQ-1…DQ-7 | done: text unchanged in `06` |
| DQ-8, UQ-10 | done at `06 § 8.2` |
| DQ-32, DQ-33 | done at RM § 1, § 4 |
| DD-25, DD-27 | done at RM § 4, § 1 |
| § 3.6 links: `06 § 8` → `05 § 9.3`, `05 § 11`, `01 § 8` | done |
| § 3.6 links: RM → every file of table 3.1; `06 § 2`, `§ 5`, `§ 8`; `00 § 2`, `§ 7`, `§ 8`; removed paths as history | done; five paths, not six |
| rules A1, A2, N2 | done in RM § 1–§ 4 |
| rule N4 | done: Q-D…Q-I → `06 § 8.2`; DS-11 "не разрешено" |
| K4 | passes, with the deviation on sub-headings (table 7) |
| K5 | passes: position; links present; options and questions as tags and topic labels only |
| K6 | passes for live files (table 3); leak of table 5 open |
| K9 | fails: 104,929 against 92,000 (table 8) |

## 7. Deviations

| Point | Plan or task | Done | Why |
|---|---|---|---|
| place of `06 § 8` | not stated | after the closing paragraph «Моё предпочтение», at the end of the file | every baseline line keeps its number, not only 1–137 |
| 8.1–8.3 | sub-sections | bold run-in labels, not headings | K4 allows one added heading; the script resolves `06 § 8.2` to the label |
| size of `06 § 8` | ≤ 450 words | 540 by `wc -w`, 385 without table marks | 19 table rows |
| size of RM | 600 (max 690) | 807 | the map has 17 rows and the task adds the superseded line and the status table |
| RM and В1–В6 | K5: no question text | a topic label of three to six words per question | the task asks for a one-line label each |
| RM map | DD-25: one word per file | a question and the uses per file | the task asks for both |
| U1–U5 in RM | — | spelled out in one line | `D/01_goals.md § 1.5` uses U for something else |
| edits outside the write set | two header sentences and link repairs | also one sentence in `D/00_owner_brief.md § 9` | it states where the cluster ids resolve (nowhere), at the place of reference |
| five superseded files | removal | not removed, not attempted | waits for the owner's approval |
| "six removed paths" (§ 3.6) | six | five listed | PA, PB, PC, PD and `03` are five |
| `06 § 8.2` column "Синтез" | Q1–Q9 of `03 § 10` | given with the history reference | that file is superseded |

## 8. Words per corpus file now

| File | Words now | Plan target | Within ±15 % |
|---|---|---|---|
| RM | 807 | 600 | no (+35 %) |
| `D/00_owner_brief.md` | 2,471 | 2,300 | yes |
| `D/01_goals.md` | 8,132 | 7,300 | yes |
| `D/02_planner_detail.md` | 5,373 | 5,300 | yes |
| `D/03_design_space.md` | 8,284 | 7,300 | yes |
| `D/04_review_1_distinctions_and_facts.md` | 3,981 | 3,300 | no (+21 %) |
| `D/04_review_2_strategy_and_quality.md` | 3,280 | 2,900 | yes |
| `D/05_revised_candidates.md` | 15,728 | 12,200 | no (+29 %) |
| `D/06_acceptance.md` | 7,962 | 7,900 | yes |
| `N/kadmos_entity_model.md` | 7,710 | 6,100 | no (+26 %) |
| `N/identifier_schemes.md` | 7,247 | 5,750 | no (+26 %) |
| `N/current_agents_and_artifacts.md` | 6,158 | 5,500 | yes |
| `N/product_vs_spec_writer_roles.md` | 6,128 | 4,600 | no (+33 %) |
| `N/req42_and_requirements_templates.md` | 3,589 | 2,900 | no (+24 %) |
| `N/requirements_as_linked_notes.md` | 4,269 | 3,700 | no (+15.4 %) |
| `N/glossary_ontology_evolution.md` | 6,439 | 5,200 | no (+24 %) |
| `N/fpf_patterns.md` | 5,289 | 3,900 | no (+36 %) |
| P | 2,082 | 1,600 | no (+30 %) |
| **live corpus** | **104,929** | 88,350 (K9: ≤ 92,000) | no |
| five superseded files, still in the tree | 80,612 | 0 | — |
| tree total | 185,541 | — | baseline 220,567 |

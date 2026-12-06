# W2 done: upstream design layer

Folder `D/` = `research_notes/Kadmos spec design/`. Words by `wc -w`; "before" is commit `6800482`.

## 1. Files

| File | Words before → after | Target (±15 %) | Operations applied |
|---|---|---|---|
| `D/00_owner_brief.md` | 1,527 → 2,439 | 2,300 | header replaced by "Answers" and "Kind" lines; § 3 point 3 cut to one line; § 4 report line annotated (index since the trim run); § 8 added (three owner quotations byte-identical to `_trim/00_trim_brief.md` lines 19–22, reading marked as reading); § 9 added (nine causes, two reviewer observations); §§ 2 and 7 untouched (diff against `6800482` shows no change there) |
| `D/01_goals.md` | 8,668 → 7,988 | 7,300 | header: "Answers", "Kind", authority line limited to D-015; FPF-pattern list cut; stale corrections US-2…US-7 at their places; § 7 replaced by heading and one history line; § 8 gained the "Outcome" column and the link to `06_acceptance.md § 8`; § 9 reduced |
| `D/02_planner_detail.md` (new) | 0 → 5,225 | 5,300 | built block by block from table 1a: §§ 1–14, source lines named per section, one history statement in the header |
| `D/03_design_space.md` (new) | 0 → 8,131 | 7,300 | built block by block from table 1b: §§ 1, 1.1, 2, 3, 4, 5.1–5.5, 6, 7, 8, 9.1–9.6, source lines named per section, one history statement in the header |
| `D/02_planner_A_identity_first.md` | 11,274 → 11,274 | removed | **not removed: `rm` was denied by the permission system (two attempts); not worked around** |
| `D/02_planner_B_prose_first.md` | 15,357 → 15,357 | removed | the same |
| `D/02_planner_C_meaning_first.md` | 13,360 → 13,360 | removed | the same |
| `D/02_planner_D_agents_first.md` | 17,347 → 17,347 | removed | the same |
| `D/03_consolidated_candidates.md` | 22,029 → 22,029 | removed | the same |

## 2. Clusters with a home in W2

| Cluster | Status |
|---|---|
| DU-1 | done at `01_goals.md` header and § 0; `02_planner_detail.md` and `03_design_space.md` headers name only the marks they add |
| DU-2 | done at `00_owner_brief.md § 7` (untouched) |
| DU-3 | done at `03_design_space.md § 6` |
| DU-4 | done at `01_goals.md § 2.1`; `03_design_space.md § 7` |
| DU-5 | done at `03_design_space.md § 9.6` |
| DU-7 | done at `01_goals.md` (numbers kept; no section renumbered) |
| DU-11 | done at `02_planner_detail.md § 1` |
| DU-21 | done at `02_planner_detail.md § 10` |
| DU-23 | done at `02_planner_detail.md § 11` |
| DU-30 | done at `03_design_space.md § 5.1` |
| DU-32 | done at `03_design_space.md § 3` |
| DU-36 | done at `03_design_space.md § 8` |
| DU-38 | done at `03_design_space.md § 4` (N10) |

## 3. Unique items

| Item | Status |
|---|---|
| UQ-1 | done at `00_owner_brief.md § 2` |
| UQ-2 | done at `00_owner_brief.md § 7` |
| UQ-3 | done at `00_owner_brief.md § 4, § 5, § 6` |
| UQ-4 | done at `01_goals.md § 1.1–1.4` |
| UQ-5 | done at `01_goals.md § 2.1, § 2.2` |
| UQ-6 | done at `01_goals.md § 1.5` |
| UQ-7 | done at `01_goals.md § 3` |
| UQ-8 | done at `01_goals.md § 4` |
| UQ-9 | done at `01_goals.md § 5, § 6` |
| UQ-10 | done at `01_goals.md § 8` (Outcome column) |
| UQ-11 | done as history: `01_goals.md § 7` and `00_owner_brief.md § 9` name `01_goals.md` lines 397–447 at `6800482` |
| UQ-12 | done at `03_design_space.md § 9.2` |
| UQ-13 | done at `03_design_space.md § 5.2` |
| UQ-14 | done at `03_design_space.md § 3` (line under the table) |
| UQ-15 | done at `03_design_space.md § 5.3` |
| UQ-16 | done at `03_design_space.md § 9.3` |
| UQ-17 | done at `03_design_space.md § 9.1` |
| UQ-18 | done at `02_planner_detail.md § 1` |
| UQ-19 | done at `02_planner_detail.md § 2` |
| UQ-20 | done at `02_planner_detail.md § 3` |
| UQ-22 | done at `03_design_space.md § 7` (F3, F6) |
| UQ-23 | done at `03_design_space.md § 8` (planner B rows 1, 2, 5, 6) |
| UQ-25 | done at `03_design_space.md § 5.4` |
| UQ-26 | done at `02_planner_detail.md § 4` |
| UQ-27 | done at `03_design_space.md § 9.4` |
| UQ-28 | done at `03_design_space.md § 9.5` |
| UQ-29 | done at `03_design_space.md § 5.1` |
| UQ-31 | done at `02_planner_detail.md § 5` |
| UQ-32 | done at `02_planner_detail.md § 6` |
| UQ-33 | done at `03_design_space.md § 6` |
| UQ-34 | done at `03_design_space.md § 3` (line under the table) |
| UQ-35 | done at `03_design_space.md § 1.1` |
| UQ-36 | done at `03_design_space.md § 9.6` |
| UQ-37 | done at `03_design_space.md § 7` (P4, P7, P8, incompatible pairs) |
| UQ-38 | done at `02_planner_detail.md § 7` |
| UQ-39 | done at `02_planner_detail.md § 8` |
| UQ-40 | done at `02_planner_detail.md § 9` |
| UQ-41 | done at `02_planner_detail.md § 7` (the `show` banner) |
| UQ-42 | done at `02_planner_detail.md § 10` |
| UQ-43 | done at `02_planner_detail.md § 11` |
| UQ-44 | done at `02_planner_detail.md § 12` |
| UQ-45 | done at `02_planner_detail.md § 13` |
| UQ-46 | done at `02_planner_detail.md § 14` |
| UQ-47 | done at `03_design_space.md § 5.5` |
| UQ-48 | done at `03_design_space.md § 8` (planner D item 7) |
| UQ-49 | done at `02_planner_detail.md § 7, § 10` |
| UQ-50 | done at `03_design_space.md § 1` |
| UQ-51 | done at `03_design_space.md § 4` |
| UQ-52 | done at `03_design_space.md § 3` |
| UQ-53, UQ-55 | done at `03_design_space.md § 2` |
| UQ-56 | done at `03_design_space.md § 8` (row F12) |
| DQ-31 | done at `00_owner_brief.md § 9` |

## 4. Stale corrections

| Row | Status |
|---|---|
| US-1 | done at `00_owner_brief.md § 3` point 3 |
| US-2 | done at `01_goals.md § 1.5` (U5), `§ 3` (G6), `§ 4`, `§ 5` (T4), `§ 8` (O1), `§ 9`; `§ 7` left to history |
| US-3 | done at `01_goals.md` header |
| US-4 | done at `01_goals.md § 4` |
| US-5 | done at `01_goals.md § 2.1` (K6) |
| US-6 | done at `01_goals.md § 1.5` (U3) |
| US-7 | done at `01_goals.md § 3` (line after S8) |
| US-10 | done at `03_design_space.md § 1` (X9) |
| US-13 | done at `03_design_space.md § 5.4` (first line) |
| US-18 | done at the headers of `02_planner_detail.md` and `03_design_space.md`; `03_design_space.md § 3` (Y2) |
| US-20 | done at `02_planner_detail.md § 14` |
| US-21 | done at `03_design_space.md § 3` (Y6) |
| US-26 | done at `02_planner_detail.md § 8` |
| US-27 | done at `02_planner_detail.md § 10` |
| US-37 | done at the headers of `02_planner_detail.md` and `03_design_space.md` |
| US-15, US-17, US-23 (Y3, Y4, Y8) | done: rows not moved; one line under the table of `03_design_space.md § 3` |
| N2 basis | done at `03_design_space.md § 4` (N2) |
| US rows marked "leaves with the file" | deviated: the planner files and `03_consolidated_candidates.md` are still in the tree (removal denied), so their stale text is still there |

## 5. Deviations from the plan

| Where | Plan | Done instead | Why |
|---|---|---|---|
| five source files | remove after `02_planner_detail.md` and `03_design_space.md` exist | left in place | `rm` denied by the permission system; both new headers already say the files are removed, which is false until someone deletes them |
| `00_owner_brief.md § 9` | ≤ 350 words | 433 words | the cluster lists the plan requires take about 110 words |
| `00_owner_brief.md § 9` causes 3, 4, 5, 7 | the prompt clause | "not in the corpus" | those prompts are in no file |
| `00_owner_brief.md § 4` | not named | report line annotated: index since the trim run, size as at `6800482` | the line would be false after W1 |
| `01_goals.md § 9` | keeps the not-done list only | keeps "Tentative" (minus U5) and "Not done" | A.7: the tentative marks qualify statements that stay in the file |
| `01_goals.md § 2` intro | shortened | unchanged | no sentence there repeats another file |
| `01_goals.md` kind line | one of the K7 kinds | "goal-setter's definitions and readings" | no K7 kind fits |
| `01_goals.md § 8` | outcome cells marked "(map)" | marks dropped | each cell was checked against `05` and `06` at `6800482` |
| `03_design_space.md § 1`, `§ 2`, `§ 3` | marks only for US-10, 18, 21 | also: one line of withdrawn choices under the X table (X6, X13, X14); dropped fields named in the § 2 intro; marks at Y10 and Y14 | a withdrawn feature must not read as live |
| `03_design_space.md § 5.1` | drawbacks only | the advantages / drawbacks / failure paragraph block kept whole | the three sentences are one block; cutting two changes the reading of the third |
| `03_design_space.md § 5.1` | — | of the kind table only rows `fact-type` and `rule`; counter, path-expansion, competency-question and kadmos-files bullets left out | not in the plan's take list; Y16 carries competency questions |
| `03_design_space.md § 5.5` | source D 1156–1190 | also D 1127 and 1353–1355 | per-domain counters are not inside the named range |
| `03_design_space.md § 9.3` | A 1110–1144 | A 1141–1143 | the remark is those three lines |
| `03_design_space.md` header | tags only | also one line mapping the planners' own letters (W, A, P; A, B, C; 1, 2, 3) to the tags | moved blocks use the planners' letters |
| `03_design_space.md` | 7,300 words | 8,131 | within +15 % (8,395) |
| `02_planner_detail.md § 8` | table from D 122–153 | columns "Home" and "Carries" left out | they repeat `05_revised_candidates.md § 2.5` |

## 6. Links emitted that depend on another write set

| From | Link | Depends on |
|---|---|---|
| `00_owner_brief.md § 8` | `../README.md` | W1 or W4 |
| `00_owner_brief.md § 4` | the report path, described as an index | W1 |
| `01_goals.md` header | `[R §n]` marks resolved through the report index | W1 |
| `01_goals.md` | `04_review_1_distinctions_and_facts.md § 1` (E7, E11) | W3 |
| `01_goals.md` | `05_revised_candidates.md § 2`, `§ 2.2`, `§ 2.3`, `§ 2.5`, `§ 2.9`, `§ 9.2`, `§ 9.3` | W3 |
| `01_goals.md` | `06_acceptance.md § 4`, `§ 4–6`, `§ 8` | W4 |
| `02_planner_detail.md` | `05_revised_candidates.md § 2.1`, `§ 2.2`, `§ 2.3`, `§ 2.4`, `§ 2.5`, `§ 2.6`, `§ 2.7`, `§ 2.8`, `§ 2.10`, `§ 3`, `§ 9.2` (F5) | W3 |
| `02_planner_detail.md § 10` | `04_review_1_distinctions_and_facts.md § R1-F14` | W3 |
| `02_planner_detail.md` | `06_acceptance.md § 1.3`, `§ 2`, `§ 2.0`, `§ 5` (question В6) | W4 |
| `03_design_space.md` | header of `05_revised_candidates.md` (words edition, stem, holder) | W3 |
| `03_design_space.md` | `05_revised_candidates.md § 2`, `§ 2.1`, `§ 2.3`, `§ 2.4`, `§ 2.5`, `§ 2.6`, `§ 2.7`, `§ 2.8`, `§ 3`, `§ 5.1`–`§ 5.5`, `§ 9.2`, `§ 11` | W3 |
| `03_design_space.md` | `04_review_1_distinctions_and_facts.md § 1` (E1, E10, E15, E16) | W3 |
| `03_design_space.md` | `06_acceptance.md § 1.1`, `§ 2.0`, `§ 6` | W4 |

## 7. Open points for the link check

| Point | What to check |
|---|---|
| the five source files | delete them, or change the "removed from the tree" sentence in the headers of `02_planner_detail.md` and `03_design_space.md` |
| `05_revised_candidates.md` header | still defines edition, stem, holder after W3 |
| `05_revised_candidates.md § 9.3` | `01_goals.md § 8` links it; W3 moves five of its rows to `06_acceptance.md § 5` |
| `05_revised_candidates.md § 11` | still names Y3, Y4, Y8, `lineage`, `pinned_to`, `code_follows` as withdrawn |
| `05_revised_candidates.md § 2.5` | still carries `anchors: carry \| move` (cited at X14 and Y10) |
| `04_review_1_distinctions_and_facts.md` | finding R1-F14 kept under a heading the form `§ R1-F14` can reach; facts E1, E7, E10, E11, E15, E16 kept in § 1 |
| `06_acceptance.md § 8` | W4 creates it; `01_goals.md § 8` links it |
| `06_acceptance.md § 5` | question В6 keeps its label |
| headings W3 and K8 expect | present: `02_planner_detail.md § 1, 7, 10, 11, 13, 14`; `03_design_space.md § 2, 4, 8` |
| cluster ids in `00_owner_brief.md § 9` | DR, DU, DD are defined only under `_trim/`; K10 may want a pointer |
| `[R §n]` marks in the moved blocks | `[R glossary §…]`, `[R fpf Q…]`, `[R identifier_schemes A…]` point at research notes that W1 edits |

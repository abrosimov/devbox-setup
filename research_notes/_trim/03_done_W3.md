# W3 done — downstream design layer

R1 = `04_review_1_distinctions_and_facts.md`, R2 = `04_review_2_strategy_and_quality.md`, 05 = `05_revised_candidates.md`, 06 = `06_acceptance.md`. Words: `len(text.split())`.

## 1. Files

| File | Words before | Words after | Plan target (max +15 %) | Operations applied |
|---|---|---|---|---|
| R1 | 9,579 | 3,981 | 3,300 (3,795) | header rewritten (kind, object reviewed in history, `Spent findings: 05 § 11`, verdicts `06 § 1.1`); § 1 kept, E7, E11, E13 corrected in place; § 2 keeps R1-F1, F10, F12, F14, F16, F18, F20 without quotes of `03`, each with a "Now." line; § 3.1, 3.2, 3.5, § 4 → one line `→ 05 § 11`; § 3.3 keeps R1-IS-2, IS-5; § 3.4 keeps R1-DF-1, DF-4, DF-5; § 5 → `06 § 6`, `00_owner_brief.md § 9` |
| R2 | 10,473 | 3,280 | 2,900 (3,335) | header rewritten; § 0.1 reduced to three facts; § 0.2 kept; § 1 keeps R2-F2, F3, F8, F11, F13, F14, F17, F18, F19, F25, F26, F27, F28, F29, each with a "Now." line; other findings deleted (OV-9); § 2.1–2.5, § 3.1–3.4, § 4, § 5, § 7 → heading plus one link line; § 6 cut; `[C L…]` quotes removed |
| 05 | 20,585 | 15,728 | 12,200 (14,030) | header shortened; "Method", "What changed", § 5 intro, § 10 cut; § 1 → R1 § 1; § 7 → `06 § 1.1`; § 9.1 → `06 § 4`; § 8.3 assumption → R2 § 0.2; § 5.1–5.5: worked notes that repeat the fixture → `06 § 2` with the differences listed, "Repaired" lists, "Frontmatter after landing", "Arrangement", "Check against the rules" removed; § 6: S9 row → § 2.6, fixture → `06 § 2`; § 8.1, § 8.3: KN, NE-w, NE-n columns removed; § 9.3: Q-B, Q-C, Q-G, Q-H, Q-J → pointer rows to `06 § 5`; § 11 → finding, disposition, where (reason kept on X and P rows); § 12 "Unverified" → `06 § 6` |

## 2. Deviations from the plan

| Point | What the plan says | What was done | Why |
|---|---|---|---|
| R1 size | ≤ 3,795 words | 3,981 | § 1 is kept whole (≈ 1,700 words) and twelve binding findings keep their evidence; nothing left has another home |
| 05 size | ≤ 14,030 words | 15,728 | the map's "keep" rows alone are ≈ 5,800 words; § 6 (DQ-21), § 8.2, § 9.2, § 11 and the U3 detail of § 5.x have no other home |
| KN term note | → `06 § 2` Вариант 1 | stated in `05 § 5.1` as differences from the term note of `06 § 2` Вариант 2 | 06 carries only NE's term note |
| NE-n requirement note | → `06 § 2` | linked to `06 § 2` Вариант 3 with the spelling-А differences listed in `05 § 5.2` | 06 shows that note in spelling Б |
| Q-B, Q-C, Q-G, Q-H, Q-J | rows → `06 § 5` | kept as one-line pointer rows in `05 § 9.3` (→ В2, В1, В3, В5, В4) | `06 § 1.2` cites Q-G; the id must keep resolving |
| "Root can be added later at a reserved stem" | § 12 "Unverified" → `06 § 6` | kept as residue in `05 § 12` and in § 11.2 row "R2 § 3.2 IS" | the item is not in `06 § 6` |
| § 6 cells "as NE" | leave | rewritten `= NE`, `= KN`, `= K0` with a legend line | removing them empties cells of columns that stay |
| R2 § 6 | cut | heading removed; § 7 keeps its number | sections are not renumbered (plan § 3.0) |
| kadmos commit id in R1 header | not named by the plan | removed | its home is `README.md` (W4) |
| Repository state | no commits by this agent | none made; commit `de23ae0` "WIP: trim…" appeared during the run from another party and contains R1 and R2 as written here; 05 is uncommitted | observed with `git log` |

## 3. Clusters, ledger, unique items

| Item | Status |
|---|---|
| DD-6, DU-15, DU-17, DQ-12, UQ-41 | done at `05 § 2.6` |
| DD-9, DU-21, DQ-17, UQ-54 | done at `05 § 3` |
| DD-14, DU-29 | done at `05 § 8.1`, `§ 8.2` (K0, IS′, DF′, CP′; goals) |
| DD-21 | done at `05 § 2.6` "Landing and the gate, per profile" |
| DD-23, DQ-24 | done at `05 § 11` (every R1 and R2 id of the baseline table present) |
| DD-24 | done: quotes of `03` removed from R1 § 2–3 |
| DU-23, DU-24, DU-25, DQ-15 | done at `05 § 2.10` |
| DU-27 | done at `05 § 5.2` "S9 record" (frontmatter); bodies → `06 § 2` |
| DU-30 | done at `05 § 5.1–5.5` "Drawbacks that remain"; `05 § 3` row "Named drawbacks" |
| DU-37, DQ-21 | done at `05 § 6` |
| DQ-9, 10, 11, 13, 14 | done at `05 § 2.1`–`§ 2.5` |
| DQ-16 | done at `05 § 2.11` |
| DQ-18 | done at `05 § 4` |
| DQ-19 | done at `05 § 5.1`, `§ 5.2` |
| DQ-20, UQ-24 | done at `05 § 5.3`–`§ 5.5`; history reference for planner B lines 939–1142 in `§ 5.5` |
| DQ-22, DQ-23 | done at `05 § 8.2`, `§ 9.2` |
| DQ-25 | done at `05 § 12` |
| DQ-26 | done at R1 § 1 |
| DQ-27 | done: binding at R1 § 2, § 3.3, § 3.4 and R2 § 1; spent at `05 § 11` |
| DQ-28 | done at R1 § 2 "R1-F18" |
| DQ-29, DQ-30 | done at R2 § 0.2, § 0.1 |
| UQ-21, 23, 48, 56 | done: present in `05 § 2`–`§ 5` (kept or shortened rows; not re-located) |
| Spent findings of R1 (F2–F9, F11, F13, F15, F17, F19, KN-1…3, NE-1…4, IS-1, 3, 4, 6, DF-2, 3, CP-1…4) | done: text deleted; resolved at `05 § 11.1` |
| Spent findings of R2 (F1, F4–F7, F9, F10, F12, F15, F16, F20–F24, F30) | done: text deleted; resolved at `05 § 11.2` |

## 4. Stale rows

| Row | Status |
|---|---|
| DS-1 | done at R1 § 1 E11 (only `INV-00007` under `nomos`; `SPEC-00003` under `oikos`; `TERM-00042` under `fpf`; source `kadmos_links_vectors.txtpb` lines 14, 21, 203) |
| DS-2 | done at `05 § 2.9`, `§ 4`, `§ 5.2` "Descendants", `§ 9.2` F7 |
| DS-3 | done at `05 § 5.5` |
| DS-4 | done at `05 § 2.3`, `§ 11.1` row R1-F1, `§ 12` "Tentative" |
| DS-5 | done at `05 § 11.1` row R1-F18, `§ 11.2` row R2-F17, `§ 9.2` F3 |
| DS-6 | done at R1 § 1 E13, R1 § 2 R1-F14, `05 § 2.7`, `05 § 11.1` row R1-F14 |
| DS-7 | done at `05` "Words" |
| DS-8 | done at `05 § 2.4` rule 3 |
| DS-10 | done at `05 § 5.1` "S9 record", `§ 6` row S2 column KN; `§ 8.1`, `§ 8.3` KN columns removed |
| DS-12 | done at `05 § 7` (link only) |
| DS-13 | done at `05 § 3`, `§ 6` legend; "Arrangement" paragraphs of `§ 5.2`, `§ 5.4` removed |
| DS-14 | done at `05 § 5.2` "Lynkeus beyond 2.8" |
| DS-16, DS-31 | done at `05` header, `§ 8.2` first line, `§ 12` "Not done" |
| DS-24…DS-27 | done: the passages left R2 with the spent findings |
| DS-28 | done at R2 § 1.1 R2-F8, `05 § 3` |
| DS-29 | done at `05 § 5.2` "Cost of a change", `§ 6` row S2, `§ 8.3` closing line |

## 5. Links emitted that depend on other write sets

| Set | From | Targets | Checked against |
|---|---|---|---|
| W1 | — | none | — |
| W2 | R1, R2 | `00_owner_brief.md § 9`; `01_goals.md § 0, § 1.5, § 2.1, § 3, § 4, § 5, § 6`; `03_design_space.md § 4` | headings present in the working tree |
| W2 | 05 | `00_owner_brief.md § 2, § 7`; `01_goals.md § 2.1, § 3, § 5, § 6`; `02_planner_detail.md § 1, § 7, § 10, § 11, § 13`; `03_design_space.md § 2, § 3, § 8` | headings present in the working tree |
| W4 | R1, R2 | `06 § 1.1, § 1.3, § 2, § 2.0, § 3, § 4, § 6` | 06 at `6800482` |
| W4 | 05 | `06 § 1, § 1.1, § 1.3, § 2` (Вариант 1, 2, 3; «S9 по шагам»), `§ 2.0` («Три написания составного идентификатора», «S9 — общая процедура»), `§ 3, § 4` (steps 1, 4), `§ 5` (В1–В6), `§ 6` | 06 at `6800482` |
| history | 05 | `git show 6800482:"research_notes/Kadmos spec design/03_consolidated_candidates.md"`; `…/02_planner_B_prose_first.md"` lines 939–1142 | commit exists |

## 6. For W4

| Point | Detail |
|---|---|
| Renumbered sections | none in R1, R2, 05 |
| Headings removed | R2 § 6; 05 § 10; 05 "Method", "What changed since version 1" |
| Headings kept as link only | 05 § 1, § 7, § 9.1; R1 § 3.1, § 3.2, § 3.5, § 4, § 5; R2 § 2.1–2.5, § 3.1–3.4, § 4, § 5, § 7 |
| Ids `06` cites | Q-D, Q-E, Q-F, Q-I: full rows in `05 § 9.3`; Q-G: pointer row there (→ В3); Q-A: full row; Q-B, Q-C, Q-H, Q-J: pointer rows |
| Finding ids | every R1-… and R2-… id resolves in `05 § 11`; ids marked `*` there keep their text in R1 or R2 |
| `05 § 8.1`, `§ 8.3` | carry K0, IS′, DF′, CP′ only; the three accepted options are compared only in `06 § 3` (DS-15 is W4's) |
| Named sub-headings of 06 that 05 links by title | «Три написания составного идентификатора», «S9 — общая процедура», «S9 по шагам», Вариант 1, Вариант 2, Вариант 3 — must keep these titles |
| Not in `06 § 6` | "a root can be added later at a reserved stem" stays in `05 § 12` |
| Link check open | `05` → `01_goals.md § 2.1` (K), `§ 5` (T), `§ 6` (C) by letter only; R1 § 4 heading still names `01_goals.md` §7 (heading text unchanged so anchors hold) |

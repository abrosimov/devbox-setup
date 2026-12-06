# 05 — repairs to the design layer

Base of the "before" column: commit `6973aa0` (the state `04_review_result.md` reviewed). File keys as in
`02_goals_and_cut_plan.md § 3.1`. Research-layer findings (TR-1, 14, 15, 16, 17, 19) are outside this write set.

## 1. Findings

| TR | Result | Where |
|---|---|---|
| TR-2 | done | `06 § 8.1`, new last row (lines 57, 258, 567); lines 1–702 untouched |
| TR-3 | done | `00 § 7`, reading bullet 2: parenthesis appended; the owner quotation is unchanged |
| TR-4 | done | `05 § 8.1`, `§ 8.2`, `§ 8.3`: header row and separator adjacent, blank line moved above the header |
| TR-5 | done | `02d § 11` and `§ 13`: one line under each heading; the three targets written with the file name each, because `check_links.py` reads a bare `§ 2.7` as the own file |
| TR-6 | done | `05 § 8.3`, row "Where the reason is", IS′ cell |
| TR-7 | done | `03s § 2`, intro: six items with pointers to `05 § 5.3`, `§ 5.4` (three), `§ 3` (two) |
| TR-8 | done | `02d § 11`, D1 table: columns "Step" and "Files"; line "Steps as revised" under it. The file reference `[F AG/code_reviewer.md:252]` of the deleted "Change" column moved into the M3 "Files" cell; the paragraph "The steps can stop after any row…" gave way to the same link |
| TR-9 | done | `03s § 3`, cells Y5, Y7, Y9, Y12, Y13: title, planner tags, link; Y9 also links `02d § 7` for the size estimate |
| TR-10 | done | `03s § 5.3`: one line and links to `05 § 2.7`, `§ 2.10` M4 |
| TR-11 | done | `05 § 5.1` "Cost of a change" (R2-F13); `§ 5.3` "The root" (R1-IS-5), "S9 record" (R2-F19); `§ 5.4` "Overrides — and the two findings without repair" (R1-DF-1, R1-DF-4, R2-F25); `§ 5.5` "The blocking finding" (R2-F27). Every bold label kept |
| TR-12 | done | R2 § 1.4, R2-F18: id, title and severity kept; body is the pointer plus the one point R1-IS-2 does not make (empty stub, D-020 pointer) |
| TR-13 | done | R1 § 1, E18: bullets 2–7 are one bullet; the bullets on `consistency_checker` and `statement_checker` stay |
| TR-18 | done | `01 § 1.3`, row "Descendant vaults" |
| TR-20 | done | `00 § 9`: column of counts, recounted from the ids before deletion — all nine rows equal the review's figures; the sentence on unresolvable ids replaced by what the counts are of |
| TR-21 | done | `02d § 10`, first line |
| TR-22 | done, with a reading | `01` header. The plan's list (K7) has no kind for a goals file; written as "orchestrator's reading, written by the stage-1 goal-setting agent — the definitions the later files cite by number" (purpose from `§ 3.1`, row 01) |
| TR-23 | done | `05 § 2.1`, first line |
| TR-24 | done | `00 § 8`: second typo sentence deleted; pattern lists and algorithm replaced by `§ 5` |
| TR-25 | not done | owner's call by the finding itself; `03s § 9.6` is the home of UQ-36 |

## 2. Size repairs

| File | Cause in the review | Result |
|---|---|---|
| RM | U | left; the stale figure "около 105 000 слов" in § 5 replaced by a statement that does not depend on the other agent's cut |
| 00 | U, R | R done (TR-24); § 9 table left |
| 01 | U, N | not shortened: the section map gives `01 § 2.1` the verdict *keep* (`01_review_design_upstream.md` row 39; plan § 3.0 rule 2), so the review's N has no rule to apply; file grew by two repairs |
| 02d | R | done (TR-8) |
| 03s | R, N | R done (TR-7, 9, 10). `§ 5.1`: "Strongest advantages" removed (table 1b takes drawbacks only). `§ 1` and `§ 4` not shortened: verdict *keep* (upstream rows 198, 206). `§ 9.6`: TR-25 |
| R1 | U, R | R done (TR-13) |
| R2 | N, R | R done (TR-12). `§ 1.1`: the function list of R2-F2 and the repair text of R2-F3 gave way to `05 § 2.7` and `05 § 2.6`; evidence, STR.18 links and "What follows" of F2, F3, F8 stay — `06 § 1.2`, `§ 1.3`, `§ 4` rest on them (rule D1) |
| 05 | N, R, U | R done (TR-11, 23). `§ 5.3`: root note and concept notes as field lists, `## Need` as one clause, S9 walk tightened. `§ 5.5`: frontmatter as a field list, passage body kept (the only CP example, UQ-24). `§ 6`: fixture description → link; cells left — S3–S8 exist only there (DQ-21) and are already written as differences. `§ 11`: nine "Where" cells cut to locations; the rest is id, disposition, location, or the reason of a P or X row. Return for the cut detail added to the header (rule C2) |
| 06 | U | left; one row added (TR-2) |

## 3. Words (`LC_ALL=C.UTF-8 wc -w`)

| File | Before | After | Target |
|---|---|---|---|
| `README.md` | 807 | 807 | 600 |
| `00_owner_brief.md` | 2,471 | 2,430 | 2,300 |
| `01_goals.md` | 8,132 | 8,145 | 7,300 |
| `02_planner_detail.md` | 5,373 | 5,229 | 5,300 |
| `03_design_space.md` | 8,284 | 8,100 | 7,300 |
| `04_review_1_distinctions_and_facts.md` | 3,981 | 3,852 | 3,300 |
| `04_review_2_strategy_and_quality.md` | 3,280 | 3,073 | 2,900 |
| `05_revised_candidates.md` | 15,728 | 15,373 | 12,200 |
| `06_acceptance.md` | 7,962 | 8,017 | 7,900 |
| nine files | 56,018 | 55,026 | 49,100 |

## 4. Protected reading and links

| Check | Result |
|---|---|
| `git show 6800482:…/06_acceptance.md \| head -137 \| cmp - <(head -137 …)` | identical (exit 0) |
| `diff` of the first 702 lines against `6800482` | one hunk, `537c537` (`[Д]` appended) |
| `check_links.py --live` | 2,225 checked; 0 unresolved and 0 leaked in the nine files. One unresolved outside the write set: `kadmos_entity_model.md:46` (`AGENTS.md § Notes`) |
| Unique items of table 3.4 homed in the edited sections | present: UQ-14, 15, 29, 34, 43, 52, 53 (`02d`, `03s`); DQ-20, 21, 24, UQ-24 (`05`); DQ-26, 27 (R1, R2); DQ-31, UQ-2 (`00`); DQ-8 (`06 § 8.2`, untouched) |

## 5. Not done, and one observation

| Item | Why |
|---|---|
| Targets of `01`, `03s`, R1, R2, `05` | what remains above target is content table 3.4 homes in these files, or sections with the verdict *keep*; `05` is 3,173 words over |
| Row-level pointers (`rule n`, `F-n`, `Y-n`, bold labels) | not covered by `check_links.py`; labels cited by R1, R2 and `05 § 11` were kept by hand, not re-verified one by one |
| Commit `a7bf7b9` ("WIP: apply review repairs…") | made by another session while this work ran; it holds an intermediate state of `00`, `02d`, `03s`. Not made here; the working tree holds the final state |

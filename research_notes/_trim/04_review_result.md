# Review of the trim result

Reviewed state: `6973aa0`, working tree clean. Baseline: `6800482`. File keys as in `02_goals_and_cut_plan.md § 3.1`
(RM, 00, 01, 02d, 03s, R1, R2, 05, 06, K, I, A, R, Q, L, G, F, P). Words counted as `len(text.split())` under `C.UTF-8`.

## 1. Checks K1–K10

| Check | Verdict | Observation |
|---|---|---|
| K1 one home per cluster | partly | Verbatim duplication is gone (shared 8-word runs are source URLs, header lines and the allowed CP fixture in 05/06). Restatement remains in the pairs of TR-8 … TR-16 |
| K2 unique items at their home | pass on what was inspected | 44 of 124 table-3.4 items drawn at random (seed 20261206): every stated home exists and is non-empty; substance read for the homes in 00, 02d, 03s, 05, 06, P; heading-level only for K, I, A, Q, L, F, 01 (§ 5). One item lost a referent: TR-6 |
| K3 stale statements | partly | Run-discovered corrections applied in 05, 06, R1, K:143, K:285, I, P. Residual: TR-3, TR-7, TR-17, TR-18, TR-19 |
| K4 protected reading | pass | `06` lines 1–137 byte-identical (`cmp`); all 702 baseline lines keep their numbers; the only changed line is 537 (`[Д]` appended); one heading added at 706, after the closing paragraph; the four rows of `06 § 8.1` trace to the lines they name. `06 § 8` is ≈538 words against ≤450 planned |
| K5 README | pass with deviation | Reading position, next operation, status table, map of 17 files, В1–В6 and the three options one step away. Options and questions carry topic labels (plan: links only). 807 words against 600 |
| K6 references | pass for live links | `check_links.py --live`: 2,157 checked, 0 unresolved in live files; 18 `LEAK` rows, all `00_owner_brief.md:206–214` (TR-20). Row-level pointers (`rule n`, `F-n`, `Y-n`) not checked by the script |
| K7 statuses not merged | fail | P states three times that something is "chosen" in `06 § 2` (TR-1); 06 attributes a reviser's clause mapping to the owner (TR-2). Kind lines present in every file except 06 (protected; covered by lines 3–7). 01 uses a kind outside the plan's list ("goal-setter's definitions and readings") — minor, TR-22 |
| K8 look-ups | pass 11 of 12, 1 partly | Each answered in ≤1 step after README. Partly: prompt clauses → `00 § 9`, where causes 3, 4, 5, 7 say the clause is "not in the corpus". Caveat: "who writes which kind" → `02d § 10` gives the planner D arrangement; the default (A2) is in `05 § 3` (TR-21) |
| K9 size | fail | 104,929 words against ceiling 92,000 (plan total 88,350). Located in § 3 |
| K10 identifiers defined at first use | not fully checked | Only the DR-/DU-/DD- leak was established (TR-20) |

## 2. Findings

Severity: **B** blocking, **S** serious, **m** minor. "Yields" = the side that is cut to a pointer.

| Id | Sev | Location | What is wrong | Repair |
|---|---|---|---|---|
| TR-1 | B | P line 3; P:51; P:95 | False status: "решений здесь нет — они в `06 § 2`", "выбранный состав видов", "заменена выбранной схемой идентификаторов". Nothing is chosen; `06 § 2` holds recommended options awaiting the owner | In the three places replace the status words by «рекомендованные варианты (выбор не сделан) — `Kadmos spec design/06_acceptance.md § 2`»; line 3: «решений здесь нет; рекомендованные варианты — …» |
| TR-2 | S | 06:57, 06:258, 06:567 | "(вы это постановили)", "это ваше постановление", "(постановлено вами)" give the owner the clause-level override of D-062 point 3 and D-064 clause 3. The owner's words (`00 § 7`) say only that links may change; the clause mapping is the reviser's (`05 § 2.2`) | Lines 1–702 untouched. Append one row to the table of `06 § 8.1`: place «строки 57, 258, 567»; written «постановлено владельцем»; correct «владелец постановил, что ссылки в принятой заметке можно менять; приоритет над D-062 п. 3 и D-064 п. 3 — чтение ревизии»; source «`00_owner_brief.md § 7`, `05_revised_candidates.md § 2.2`» |
| TR-3 | S | `00 § 7`, reading bullet, lines 161–162 | "an extension of today's rule" — replaced by R1-F2: the repoint rule takes precedence over D-062 point 3 and D-064 clause 3 | Append to that bullet, after the sentence: "(corrected by review: it takes precedence over D-062 point 3 and D-064 clause 3 — `05_revised_candidates.md § 2.2`)". Owner quotation untouched |
| TR-4 | S | 05 lines 990, 1012, 1029 | A blank line between header row and separator breaks the tables of § 8.1, § 8.2, § 8.3 | Delete the three blank lines |
| TR-5 | S | 02d § 11 row M2; line 302; § 13 "Weakest point", line 391; `spec_auditor` with Bash; M5 | Stale in a U3 file: guard and gate moved to Git `pre-commit` / `pre-merge-commit` hooks (R2-F3); the auditor is `vault_auditor` without a shell and sits in M2 | Add one line under the § 11 heading and one under the § 13 heading: "Superseded for hooks, auditor name and its migration step by `05_revised_candidates.md § 2.6` 'Landing and the gate', `§ 2.7`, `§ 2.10`." |
| TR-6 | S | 05 § 8.3, row "Where the reason is" | Cell "up to 4" lost its referent when the NE-w column was removed (baseline: "up to 4 record notes") | IS′ cell → "up to 4 record notes" |
| TR-7 | S | 03s § 2, form descriptions and "Holds together because" | Version-1 features read as live and are not in the intro's dropped-list: IS "the root states the need" (R1-IS-2; `05 § 5.3`); DF "does this still hold? is an ordinary open question", "names must be current words", "one kind without breaking D-043" (R1-DF-1), "two agents" (R2-F26); NE "the main session can hold product judgement" (default is A2) | Extend the § 2 intro sentence that starts "Fields named below and dropped since" with these six items, each followed by its pointer: `05 § 5.3`; `05 § 5.4` (three items); `05 § 3` (two items) |
| TR-8 | S | 02d § 11, D1 table ↔ 05 § 2.10 (02d:289↔05:334, 292↔337, 293↔338) | Columns "Change" and "After the step every consumer still has" restate and partly contradict the revised migration | 02d yields: delete the two columns, keep "Step" and "Files"; add under the table "Steps as revised: `05_revised_candidates.md § 2.10`" |
| TR-9 | S | 03s § 3, "Combination" cells of Y5, Y7, Y9, Y12, Y13 ↔ 05 § 2.6/§ 5.2, § 3, § 2.7, § 2.7 "Mechanics", § 2.5 | Restatement | 03s yields: each cell → bold title + planner tags + link to the 05 section named; "Closes" and "Used in" stay |
| TR-10 | S | 03s § 5.3 ↔ 05 § 2.7, § 2.10 M4 (`vocab --legacy`) | Restatement | 03s yields: one line + link |
| TR-11 | S | 05 § 5.4 "Overrides — and the two findings without repair" (≈801–813); § 5.5 "The blocking finding" (≈867); § 5.3 hot-pointer analogy (≈664) and "The doubt is quiet"; § 5.1 "cannot be reviewed by eye" (478) ↔ R1 § 3.3, § 3.4; R2 § 1.2–1.6 | 05 restates findings whose text is kept in the reviews (R1-DF-1, R1-DF-4, R2-F25, R2-F27, R1-IS-5, R2-F19, R2-F13) | 05 yields: each passage → one line naming the finding id, its consequence for the form in ≤15 words, and the link |
| TR-12 | S | R2:182 (R2-F18) ↔ R1:317 (R1-IS-2) | Same finding stated twice | R2 yields: body of R2-F18 → "As R1-IS-2 (`04_review_1_distinctions_and_facts.md § 3.3`)"; id and severity stay |
| TR-13 | S | R1 § 1 E18 bullets 2–7 ↔ A:128, A:129, A:146, A § 2, A § 3; R:58 | Restatement of the consumer and skip-rule facts | R1 yields: bullets 2–7 → one bullet "Consumers, skip rule, lean exclusions: `current_agents_and_artifacts.md § 2, § 3`; `product_vs_spec_writer_roles.md § A3`". Bullets on `consistency_checker` and `statement_checker` stay |
| TR-14 | S | A:21, 25, 26 ↔ R:16, 22, 23; A:12 ↔ R:57; A:142 ↔ R:58 | Research-layer pairs outside table 3.3 | R yields on TPM formats and the skills list (pointer to `A § 1`); A:142 yields to `R § A3` |
| TR-15 | S | Q:110 ↔ L:119 (OpenSpec deltas); R:124 ↔ Q:119 (Kiro); I:113 ↔ G:129 (OBO id form); I:200 ↔ G:133 (SNOMED RF2) | Same source fact in two notes | L yields to `Q § 6`; R yields to `Q § 6`; G yields to `I § A1`/the I section at line 113; I yields to the G section at line 133 |
| TR-16 | S | P:71 and the first half of P § 5 ↔ I:198 (§ B5), L:117 | OFT revision quotation and the Mäder–Egyed sentence in three places | P yields: first half of § 5 → two sentences + links to `I § B5` and `L § 5`; L:117 → pointer to `I § B5`. P:73 onward (the three colliding proposals) stays |
| TR-17 | m | K:217 | "(Cyrillic ban on ids/aliases)" contradicts D-006 limiting only `aliases` (correct at K:285) | Replace by "(D-006 limits only `aliases`)" |
| TR-18 | m | 01:78 | "Descendant vaults …" still rests on the link vectors as evidence; corrected at K:143 | Append "(vectors are illustrations: `04_review_1_distinctions_and_facts.md § 1` E11)" |
| TR-19 | m | P § 8 heading «Что должен решить владелец» | Lists research-stage questions without saying where the current ones are | Add first line under the heading: «Вопросы стадии исследования; текущие вопросы владельцу — `Kadmos spec design/06_acceptance.md § 5`» |
| TR-20 | S | `00 § 9`, column "Clusters", lines 206–214 | 18 DR-/DU-/DD- ids defined only in `_trim/`; `_trim/` is not part of the corpus | Replace the column by "Duplicate clusters explained (research / upstream / downstream)" with counts, rows 1–9: 0/37/8; 0/2/1; 0/30/3; 0/25/11; 0/1/10; 0/12/25; 4/0/0; 23/1/0; 2/5/4. Delete the sentence saying the ids resolve nowhere. Recount from the ids before deleting them |
| TR-21 | m | 02d § 10, head | Gives the planner D arrangement without saying the default is A2 | Add first line: "Default arrangement after revision: `05_revised_candidates.md § 3`" |
| TR-22 | m | 01 kind line | Kind not in the plan's list | Replace by the plan's kind for 01 (`02_goals_and_cut_plan.md § 3.1`, row 01) |
| TR-23 | m | 05 § 2.1, lines 47–48 | Re-quotes the owner ruling (home `00 § 7`) | Replace the quotation by the link |
| TR-24 | m | 00 § 8, lines 182, 186 | The typo-reading sentence appears twice; the algorithm of § 5 and the pattern list are repeated | Delete the second occurrence; replace the repeated algorithm by "`§ 5`" |
| TR-25 | m | 03s § 9.6 | ≈170 words of pattern trail (PSDA.1, B.5.2, C.38/C.39, C.32) are process, not design; kept by the plan | Owner's call: leave, or cut to the pattern ids in one line |

## 3. Word excess (point 7a)

Cause: **U** unique content under-estimated by the plan (leave); **R** restatement survived (cut); **N** shortening rule
not applied (shorten).

| File | Now | Target | Excess | Cause | Where |
|---|---|---|---|---|---|
| RM | 807 | 600 | 207 | U | Map of 17 rows; option and question labels |
| 00 | 2,471 | 2,300 | 171 | U, R | § 9 table (U); § 8 repeats (TR-24) |
| 01 | 8,132 | 7,300 | 832 | U, N | § 8 grew 470 → 629 (outcome column, U); § 2.1 1,418 not shortened (N) |
| 02d | 5,373 | 5,300 | 73 | R | § 11 columns (TR-8) |
| 03s | 8,284 | 7,300 | 984 | R, N | § 2 form descriptions ≈225 and § 3 cells ≈250 (TR-7, TR-9); § 5.3 (TR-10); § 1, § 4, § 5.1 not shortened; § 9.6 (TR-25) |
| R1 | 3,981 | 3,300 | 681 | U, R | § 1 fact table 1,726 (U, cited everywhere); E18 ≈200 (TR-13) |
| R2 | 3,280 | 2,900 | 380 | N, R | § 1.1 900; R2-F18 (TR-12) |
| 05 | 15,728 | 12,200 | 3,528 | N, R, U | §§ 5.3–5.5 reduced forms still ≈2,400 (N: non-recommended forms; shorten to the difference from § 5.1/§ 5.2); § 11 "Where" prose 1,440 (N); § 6 1,047 (N); findings restated ≈350 (TR-11); §§ 2–3 "keep" rows ≈5,800 (U) |
| 06 | 7,962 | 7,900 | 62 | U | § 8 ≈538 against 450 |
| K | 7,710 | 6,100 | 1,610 | N | § 1 1,453 (was 1,577), § 6 1,016 (1,166), § 7 344 (475), § 8 730 (729, untouched) — all "keep shortened" |
| I | 7,247 | 5,750 | 1,497 | N, R | § B9 1,256 (was 1,392); § A1 1,632; § B1, § B3; I:200 (TR-15) |
| A | 6,158 | 5,500 | 658 | R, N | Pairs with R (TR-14); remaining sections lightly shortened |
| R | 6,128 | 4,600 | 1,528 | N, R | § A1 848, § B3 1,031, Options matrix 1,153, § B1 634 (N); TR-14, TR-15 |
| Q | 3,589 | 2,900 | 689 | N | § 1 969, § 6 919; 40 repeated URL citations ≈320 words |
| L | 4,269 | 3,700 | 569 | N, R | § 1 1,105; 27 repeated URL citations ≈220; L:117, L:119 (TR-15, TR-16) |
| G | 6,439 | 5,200 | 1,239 | N, R | § 6 1,181, § 7 1,038, § 1 927; 15 repeated citations ≈120; G:129 (TR-15) |
| F | 5,289 | 3,900 | 1,389 | U | Inferences ≈2,110 and Gaps ≈625 kept whole; the plan says keep inferences but budgeted as if cut |
| P | 2,082 | 1,600 | 482 | U, R | § 8 1,146 kept whole by the plan (U); § 5 first half (TR-16) |
| **Total** | **104,929** | **88,350** | **16,579** | | Ceiling 92,000: miss 12,929 |

Shortening rule for repeated citations (Q, L, G): cite a source's URL and title once per section; later mentions use
the short name. Estimated reach if every R and N row is applied: ≈8,000–9,000 words; the U rows (≈4,500–5,000) need
the ceiling raised to ≈96,000 or an owner decision on F Inferences and P § 8.

## 4. Other points established

| Point | Result |
|---|---|
| Superseded five files | Described the same way in RM, 02d header, 03s header: superseded, stay until the owner approves removal. Nowhere called removed. Nothing needed was found only there without a pointer |
| History-only items | `01` lines 397–447 (pointer at `00:202`); R § A2 six-writer table (pointer present). DR-11, DR-13, DR-26, S-2 and F Q8 Inferences are history-only and cited by no live file — recorded as deviations in `03_done_W*.md` |
| `SPEC-00003` under `oikos`; `TERM-00042` | Correct at I:39, 05:877, R1:121–122, 06:86; confirmed against `kadmos/standards/kadmos_links_vectors.txtpb` |
| D-006 limits only `aliases` | Correct in 01:327, R1 E7, 05 § 2.3, 06, K:285, P:119; residual K:217 (TR-17) |
| Editable in a landed note | R1 E1, K:176, 03s N2 consistent |
| Repoint precedence | 05 § 2.2, 06, 01:152, K:79/203/293, I:100, P § 5 consistent; residual `00 § 7` (TR-3) |
| Spot-check of resolved references | 20 checked by hand (06 § 8.1 line references ×6; R1 E11 vector lines ×3; 05 → 06 § 2.0, § 1.1, § 4; 03s → 05 § 2.4, § 2.5, § 2.7; 02d → R1-F14; RM → 00 § 7, § 9, 06 § 5, § 8): all land on the stated content |

## 5. Not checked

| What | Why |
|---|---|
| Substance of sampled table-3.4 items homed in K, I, A, Q, L, F and 01 | Bodies not read in full; home headings confirmed, sizes compared with baseline |
| K1 on a 30-row sample of table 3.3 | Replaced by script similarity plus full reading of 00, 02d, 03s, 05, P, R1 § 1, 06 § 3–8 |
| K3 against every row of table 3.5 | Only the run-discovered corrections and the residuals found by reading |
| K10 | No systematic first-use pass |
| Row-level pointers (`rule n`, `F-n`, `Y-n`) | Not covered by `check_links.py`; not sampled |
| 01 body, R2 body, 06 lines 138–557 | Read by section size, diff and similarity hits only |
| Line numbers in TR-11 marked ≈ | Locate by the quoted heading or phrase |

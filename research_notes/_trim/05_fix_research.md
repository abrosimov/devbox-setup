# 05 — repairs to the research layer

Keys as in `04_review_result.md`. Words: `LC_ALL=C.UTF-8 wc -w`. "Before" is the reviewed state `6973aa0`.

## 1. Findings

| TR | Status | Done at |
|---|---|---|
| TR-1 (B) | done | P header line 3; P § 4 «Требования и их соседи»; P § 6 «Рекомендация — только там, где её держат свидетельства» — each now reads «рекомендованные варианты … (выбор не сделан) — `D/06_acceptance.md § 2`» |
| TR-14 | done | R § A1: intro line points to A § 1 and the rows Discovery, Research of alternatives, Decision recording (and Requirement formulation, Acceptance criteria, Document authoring, Handoff) keep line ranges and the judgement/mechanics split only; R § A3: skills bullet → pointer to A § 1; A § 3 «Other»: lean bullet → pointer to R § A3; A § 7 «Lean profile asymmetry» → the same pointer |
| TR-15 | done | L § 5: OpenSpec deltas and heading identity → `Q § 6` (the two details L alone held — "(Previously: …)", reason in parentheses — moved into Q § 6); R § B3: Kiro, and the Spec Kit and OpenSpec formats → `Q § 6`, role facts kept; G § 6: OBO id form → `I § B1`; I § B5: SNOMED RF2 row model → `G § 6` |
| TR-16 | done | P § 5: the criterion paragraph is two sentences with links to `I § B5` and `L § 5` (the reconciliation of the two notes' inferences kept); the Mäder–Egyed sentence → `L § 5`; L § 5: OFT line → `I § B5` |
| TR-17 | done | K § 6, D-006 line |
| TR-19 | done | P § 8 «Решения до начала проектирования», first line |
| TR-2 … TR-13, TR-18, TR-20 … TR-25 | not mine | location is in the design layer |

## 2. Size

| File | Before → after | Target | Cause in the review | What was applied | What remains above target |
|---|---|---|---|---|---|
| P | 2,082 → 1,973 | 1,600 | U, R | TR-16 | § 8 (≈1,150), left for the owner |
| K | 7,710 → 7,327 | 6,100 | N | F.19, C.11.DUA on § 1 bullets and inferences, § 6 gists, § 7, § 8 (facts → pointers to § 2–§ 5) | kind table (§ 1), CAD-FR list (§ 3), § 2, § 4, § 5 — unique, marked "keep" |
| I | 7,247 → 6,503 | 5,750 | N, R | § A1, § A3, § B1–§ B4, § B6, § B9 bullets shortened; path patterns → K § 1; CAD-FR-19 → K § 3; TR-15 | § A1 census and "Parallel branches", § B3 arithmetic, § B7, the § B9 matrix — unique |
| A | 6,158 → 5,963 | 5,500 | R, N | TR-14; § 7 bullets that restated § 1–§ 3 → pointers; Gaps and Inferences shortened | § 1 formats and § 3 consumer inventory with `file:line` — unique |
| R | 6,128 → 5,546 | 4,600 | N, R | TR-14, TR-15; § A1 "What the file says" column cut to what the split needs; § B1 DDD row → history; § B2–§ B4 quotations and inferences shortened | options matrix (≈1,150), § B5 table, § A3 — unique |
| Q | 3,589 → 3,210 | 2,900 | N | § 1 section contents and § 6 shortened; one source line per tool group; 15 repeated citations reduced to the short name | § 1 (req42, asked for by the owner), § 6, § 7 table |
| L | 4,269 → 3,815 | 3,700 | N, R | § 1 source hoisted to the tool heading, bullets shortened; § 2–§ 5 shortened; TR-15, TR-16; 4 repeated citations | 115 words |
| G | 6,439 → 5,994 | 5,200 | N, R | § 1, § 6, § 7 findings shortened; ISO 704, SSSOM, qSKOS, ROBOT cited once and by short name after; TR-15 | minimal entry, mapping note, change-kind taxonomy, lint rule set — unique |
| F | 5,289 → 5,289 | 3,900 | U | nothing | Inferences and Gaps, left for the owner |
| **Total** | **48,911 → 45,620** | **39,250** | | | |

| Shortening rule (plan § 3.7) | Pattern | What it changed here |
|---|---|---|
| P1, P2, P3 | F.19 | bullets open with the fact; every number, threshold, exception and quoted rule kept; negatives kept where they are the claim |
| C1, C2, C3 | A.6.3.CSC | cut from the section's own text; detail dropped only where the header's return path (`git show 6800482:…`) recovers it; every evidence tag and status word carried |
| D1, D2, D3 | C.11.DUA | blocks kept when a verdict, rule or question cites them; second URLs of one fact and uncited examples dropped; Gaps keep only what limits a claim of the note |
| Q2 | C.39.QR | pointers to the decision a result bears on were kept at every shortened bullet |
| N1, N3, N4 | NSTD.1–3 | ids, tags, `file:line` kept; short source names defined at first use in the section; no bridging sentence written where a pointer replaced text |
| N5 | NSTD.6 | each file's rows of plan § 3.4 located after the edit (table 3) |

## 3. Unique items after the edit

| Items | File | Status |
|---|---|---|
| RU-1 … RU-4 | K | present: § 1 table and § 3, § 5 untouched; § 6 keeps every decision and open-question entry (one bullet removed: the approval rule, stated in § 1 "Who may write what") |
| RU-5 … RU-9 | I | present: "Parallel branches", census, § B3 arithmetic, § B7, § B9 matrix untouched |
| RU-10 … RU-13 | A | present: § 3 inventory, § 4, § 5, § 6, § 7 id-style bullet untouched |
| RU-14 … RU-17 | R | present: § A1 line ranges and Kind column whole; § A3 facts; § B5 table and matrix untouched |
| RU-18, RU-19 | Q | present: § 1 sections, version, licence; § 7 table |
| RU-20 … RU-22 | L | present: § 5 pitfalls, § 6 check set, § 7 untouched |
| RU-23 … RU-26 | G | present: § 1 minimal entry, § 5 mapping note, § 6 taxonomy, § 7 rule set and LLM failure modes |
| RU-27 … RU-29 | F | untouched |
| RU-30 … RU-34 | P | present: preamble, § 3 reconciliation, § 5 both reconciliations, § 8 both parts |

## 4. Left for the owner

| Item | Where | Size | Choice |
|---|---|---|---|
| Inferences and Gaps of the FPF note | F, every `### Inferences` and `### Gaps` | ≈2,110 + ≈625 words | keep whole, or cut to the inferences a design file cites |
| Owner questions and the unverified list of the report | P § 8, both parts | ≈1,150 words | keep whole, or keep only questions without an O-number and the re-tagging lines |

## 5. Link check and deviations

| Point | Result |
|---|---|
| `check_links.py --live` | 2,250 checked, 0 unresolved or leaked |
| Headings | none removed or renamed in the nine files |
| "§ 8 of the roles note" in the task | R has no § 8; read as P § 8, the case `04_review_result.md § 3` refers to the owner |
| Citation rule | applied to Q, L, G; words are not saved by dropping a URL glued to its title, so the saving came from hoisting one source line per group |
| Residual excess | 6,370 words over the plan targets across the nine files; 1,762 of them are in F and P (the two owner items), the rest is content the plan marks unique |
| Commits | none made by this agent; commits `a7bf7b9` and `c99a61c` appeared on the branch during the work and hold part of these edits |

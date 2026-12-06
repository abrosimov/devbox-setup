# 02 — goals of the cut and the cut plan

| Key | Meaning |
|---|---|
| Status of this file | decisions of the planning agent for the trim run, open to the review and acceptance steps; none is an owner decision |
| Baseline | commit `6800482`; every line range below and in the three maps is a range of that commit; 21 files, 220,567 words (`len(text.split())`) |
| RL / UP / DN | `01_review_research_layer.md` / `01_review_design_upstream.md` / `01_review_design_downstream.md` |
| File keys | P, K, I, A, R, Q, L, G, F as in RL § 0; `00`, `01`, PA–PD, `03`, R1, R2, `05`, `06`, RM as in UP and DN headers; new: `02d` = `02_planner_detail.md`, `03s` = `03_design_space.md` |
| RU-n | row n of RL table 3 (34 rows) |
| UQ-n, DU-n | as in UP |
| US-n | row n of UP table 4 (37 rows; the task text says 36) |
| DQ-n | row n of DN table 4 (34 rows; the task text says 33) |
| DS-n | row "#" n of DN table 5 |
| step | following one link from an open file to a heading of a file in the tree |
| history | `git show 6800482:"<path>"`, with a line range |

| Pattern | What it changed here |
|---|---|
| GOALS.7 | the goals are stated as what each use must find, and completion is judged by checks an agent other than the cutter can run |
| A.1.STM | the first unsupported dependency of U1 was located: `06` lines 54–70 cite Q-D…Q-I, which only `05 § 9.3` defines; § 8 of `06` is planned for it |
| C.28.CM | the six causes were tested against the clusters; three causes were added and one rival account kept for `06` only |
| PSDA.1 | four formulations of "too repetitive" were separated; each rival structure answers a different one |
| B.5.2 | the two rivals not selected are kept with what would reinstate each |
| C.38 | the three structures and "no cut" are compared on the same checks |
| C.32, C.32.PAD | each target file has one purpose and named links; the selection records accepted losses and reopen conditions |
| C.40 | existing sections are the homes (`05 § 2`, `05 § 11`, R1 § 1, `03 § 1`, P's headings); two files are new |
| C.39 | every retained block is tied to a use and reached by a route counted in steps |
| A.7 | the reviewers' verdicts are not decisions; § 3.0 turns them into operations and lists every departure |

## Step 1 — goals

**System being changed:** the corpus as the instrument between the owner's choice and the later change of kadmos and three agents. Not changed: the design, the open questions, any fact.

| Use | Must find | Steps from `README.md` |
|---|---|---|
| U1 | the three options; В1–В6; conditions on each verdict; what is unverified; what was corrected in the part already read | 1 each |
| U2 | reading position; next operation and its method; the owner's words; which statements are rulings, recommendations, unverified | 0–1 |
| U3 | base rules, forms, arrangements, migration, facts with repository paths, planner detail absent from the specification | 2 |
| U4 | verdict → finding that still binds → fact or evidence; axes, failed combinations, forms never consolidated | ≤ 3 |
| U5 | the causes of the repetition and the prompt clauses behind them | 1 |

**Causal account, challenged.** Causes 1–6 are in `00_trim_brief.md`. Clusters they do not explain:

| Added cause | Clusters |
|---|---|
| 7 the research stage required a report over the notes and a `### Takeaway` per section | DR-24, 25, 28, 29 |
| 8 parallel strands and planners each re-read the same repositories; no fact had an assigned home | DR-1…DR-23, DU-6 |
| 9 every agent had to carry its own legend, pattern trail, self-review and unverified list | DR-26, DR-27, DU-1, 5, 34, 35, 39, DD-20, 25, 26, 27 |

Rival account: restatement is useful redundancy for a reader of one file. It predicts copies that agree. Observed: 81 stale rows (13 RL, 37 UP, 31 DN), most of them copies left at an earlier state. The rival is kept for one file: `06` is a declared rendering for U1.

Four formulations of the complaint: (a) too many words; (b) a statement has several homes; (c) a use has no route; (d) copies have drifted. Goals answer (b)–(d); (a) follows.

| Goal | Causes |
|---|---|
| G-1 one home per statement | 1, 3, 7, 8 |
| G-2 what depends on an axis value is stated once per value, a scenario is walked once | 2 |
| G-3 a later stage edits the earlier home; a finding exists as a ledger row and, if it still binds, its text | 4, 5 |
| G-4 entry files route and do not digest | 6, 9 |
| G-5 no drifted copy survives | all |
| G-6 the owner's reading and the questions he will send keep resolving | constraint |
| G-7 the causes are recorded once for the next run | U5 |

**Checks (used unchanged by review and acceptance).**

| # | Check |
|---|---|
| K1 | Every row of table 3 names a home that exists. The reviewer samples 30 rows (10 per map): the statement is at the home and, outside `06`, nowhere else except as a link. `06` may carry it where table 3 says so. |
| K2 | Each of the 124 rows of table 4 resolves to a heading in the tree, or, for rows marked *history*, to a history reference present at the named place. |
| K3 | Each of the 81 rows of table 5 has its stated outcome. |
| K4 | `diff <(git show 6800482:"research_notes/Kadmos spec design/06_acceptance.md" \| head -137) <(head -137 "research_notes/Kadmos spec design/06_acceptance.md")` is empty; every heading of the baseline `06` is present, in order, with its number; the only added heading is § 8. |
| K5 | `README.md` holds the reading position (section, paragraph title, line) and links to `06 § 2`, `06 § 5`, `06 § 8`, `00 § 2`, `00 § 7`, `00 § 8`. It holds no option description, no question text and no sentence saying what the owner established. |
| K6 | Every `file § heading` reference resolves; every history reference names a path that exists at `6800482`. |
| K7 | Each file's header has one line naming its kind: owner statement, orchestrator's reading, research finding, planner proposal, reviser's candidate specification, reviewer's finding, acceptance recommendation. No sentence gives a reading as the owner's words or a recommendation as a decision. |
| K8 | Each question of table K8 (end of this file) is answered by the named file with at most one further step. |
| K9 | Total ≤ 92,000 words; each file within ±15 % of table 1, or the hand-back says why. |
| K10 | Files read in the order `00`…`06`; each id (S9, K-n, G-n, E-n, A1–A3, F-n) is defined or linked at its first use in each file. |

## Step 2 — rival structures

| | S0 no cut | S1 stage residue | S2 homes by subject where the stages ran in parallel | S3 minimal live set |
|---|---|---|---|---|
| Formulation answered | — | (b), (d) | (b), (c), (d) | (a) |
| What it is | 21 files | 21 files, each cut to its unique residue, links to the latest stage | research notes, `00`, `01`, R1, R2, `05`, `06` cut in place; PA–PD and `03` removed, their residue placed by subject in `02d` and `03s`; P reduced to index, reconciliations, limits; README a router | README, `00`, `01`, `05` (base, KN, NE, arrangements), `06`, facts (R1 § 1, K, I, A); the rest only in history |
| Files / words (estimate) | 21 / 220,567 | 21 / ≈ 97,000 | 18 / ≈ 88,000 | 10 / ≈ 48,000 |
| K1 | fails | passes; homes sit in files that are mostly pointer stubs (PA–PD and `03` are 21–34 % "keep" or "keep shortened") | passes | passes |
| K2 | passes | all 124 in the tree | 122 in the tree, 2 as history (UQ-11, UQ-24) | ≈ 60 only as history |
| K3 | fails | ≈ 30 UP rows must be corrected inside planner text | 22 UP rows leave with the removed files | as S2 |
| K4, K5 | K5 fails | pass | pass | pass; finding ids cited by `06` resolve only through a ledger |
| Routes | U1 only | U3, U4: 2–3 steps into files ordered by planner | U3, U4: 2 steps into files ordered by subject | U4: history, not searchable in the tree |
| Cost and risk of the rewrite | none | deletions only; lowest risk | deletions, plus ≈ 12,600 words moved as whole blocks into two files; risk: a block's status drifts in the move | deletions; U3 detail of the planners must be merged into `05`, which raises a planner's proposal to the reviser's specification |
| Owner's protected reading | untouched | untouched; every `[05 §…]` and finding id resolves | untouched; the same | untouched; `[Р1-…]`, `[Р2-…]` lose their text |

**Selected: S2.** Grounds: it is the only structure that passes K1–K8 with the planners' unique content in the tree and without stub files; the stages that ran in sequence (`00`, `01`, reviews, `05`, `06`) are cited by section number from lines of `06` that may not change, so they stay; the stages that ran in parallel (four planners, then their synthesis) are where causes 1–3 acted, so their files go and their residue is ordered by subject.

Accepted losses: the planners' per-candidate order; the twelve "three answers" sections and the planners' own problem formulations, reachable only as history (overrides OV-2, OV-3); ≈ 600 words of repetition inside `06` below line 137 stay (OV-8).

Reopen: S1 for the planner layer if moving a block needs more than deletions and header notes; S3 for the planner, `03` and external-evidence material if the owner says U4 may be served from history; S1 if the owner's questions cite a planner or `03` section number.

| Rival kept | Record |
|---|---|
| S1 | Every stage file survives as its residue. Buys the lowest rewrite risk and unchanged section numbers. Pays with five files that are mostly pointers and with stale planner text corrected in place. Reinstated by either S1 condition above. Its residue lists are tables 1a and 1b read by source file. |
| S3 | Only what a choice or an implementation reads stays in the tree. Buys the smallest corpus. Pays with U4 served from history and with planner detail merged into `05`. Reinstated by the owner's statement on U4. Its live set is rows `README`, `00`, `01`, R1, `05`, `06`, K, I, A of table 1. |

## Step 3 — the cut plan

### 3.0 How the tables bind an executing agent

1. The verdict column of the section maps (RL table 1, UP table 1, DN table 1) is the operation for each row; the row's "reason" says what a shortened section loses. Overrides are listed below and win.
2. *keep* — no edit except rows of table 5. *keep shortened* — rules of § 3.7. *replace by link* — in a file edited in place, the numbered heading stays with one line `→ <home>`; nothing else. *cut* — heading and text go. Unnumbered blocks (`### Takeaway`, "What changed…", "Method") go without a pointer. Sections are never renumbered.
3. Read any file outside your write set from history, never from the tree.
4. A link is written `` `<file>.md § <number or heading>` `` inside the folder and with a relative path across folders. A history reference is written `` `git show 6800482:"<path>"` lines a–b ``.
5. Nothing is created, renamed or removed beyond table 1 and table 2.

| Override | Decision | Ground |
|---|---|---|
| OV-1 | PA, PB, PC, PD, `03` are removed; their rows with "keep" or "keep shortened" move only where table 1a or 1b names the range | S2 |
| OV-2 | PA § 3.1, 4.1, 5.1; PB § 3.1, 4.1, 5.1; PC § 3.1, 5.1; PD § 4.1, 5.1, 6.1 are not moved; `03 § 1` places each candidate on each axis | C.11.DUA: no use acts on the longer statement |
| OV-3 | PA § 1 (26–66), PC § 1, `03` header trail, `03 § 5`, `03 § 9` and `01 § 7` go to history, apart from the ranges tables 1a and 1b name | no UQ row; `01 § 7` is referenced from `00 § 9` |
| OV-4 | `03` part (14) ×5 and the planners' drawback sections are not moved | homes exist: `05 § 5.x` "Drawbacks that remain", `05 § 3` "Named drawbacks", `06 § 3` |
| OV-5 | PB § 6 is not moved | `05 § 2.8` column "Until then" carries it (read) |
| OV-6 | PC § 4.4 (worked review note) and PB § 5.1–5.4 (passage form) are not moved | `06 § 2` Вариант 2 holds the record body; CP′ is rejected on the owner's "short notes", not on these mechanics |
| OV-7 | `05 § 1` table is replaced by a link; the home of the repository facts is R1 § 1 | DD-1 |
| OV-8 | `06` below line 137: every "keep shortened" becomes "keep"; edits are DS-30 and the new § 8 | the owner is mid-document; the file is the U1 rendering |
| OV-9 | spent findings in R1 and R2 are deleted without a pointer each; each file's header carries one line `spent findings: 05 § 11` | `05 § 11` resolves every id |
| OV-10 | P keeps every numbered heading; replaced sections become the index of the notes | rule 2 applied to P |
| OV-11 | RM sections "Что установил владелец", "Топ-3", "Вопросы владельцу", "Что не проверено" become links only | K5 |
| OV-12 | no file or folder is renamed | the owner has `Kadmos spec design/06_acceptance.md` open; a rename changes no check |

### 3.1 Target files

Folders: `D/` = `research_notes/Kadmos spec design/`, `N/` = `research_notes/Спецификация и онтология в Kadmos/`. Sizes are estimates.

| Path | Purpose | Uses | Source | Words |
|---|---|---|---|---|
| `research_notes/README.md` | resume note and router | U2; entry for all | RM 1–25, 92–123 rewritten per § 3.7 rule A1; DQ-32, 33 | 600 |
| `D/00_owner_brief.md` | the owner's words; the orchestrator's reading; the run's method; the run's defects | U1 U2 U4 U5 | itself; new § 8 from `_trim/00_trim_brief.md` § "Owner statements", verbatim; new § 9 from the same file § "Where the repetition came from", the three added causes of step 1, R1 § 5 last bullet, R2 § 7 last sentence | 2,300 |
| `D/01_goals.md` | definitions cited by number everywhere: systems, K1–K16, KP, S1–S8, G1–G10, T1–T13, C1–C13, O1–O12 | U2 U3 U4 | itself | 7,300 |
| `D/02_planner_detail.md` (new) | implementation detail proposed by the planners and absent from `05` | U3 | table 1a | 5,300 |
| `D/03_design_space.md` (new) | axes, lineage of the five forms, synergies, failed combinations, forms never consolidated, flips not carried | U4 U1 | table 1b | 7,300 |
| `D/04_review_1_distinctions_and_facts.md` | facts E1–E18 with repository paths; findings that still bind | U3 U4 | itself | 3,300 |
| `D/04_review_2_strategy_and_quality.md` | the rate assumption; findings that still bind | U4 | itself | 2,900 |
| `D/05_revised_candidates.md` | candidate specification: base, arrangements, K0, forms; flips; ledger of findings | U3 U4 | itself | 12,200 |
| `D/06_acceptance.md` | decision document for the owner | U1 U2 | itself; new § 8 | 7,900 |
| `N/kadmos_entity_model.md` | what kadmos holds and has decided | U3 U4 | itself | 6,100 |
| `N/identifier_schemes.md` | kadmos identifiers today; external identifier practice | U3 U4 | itself | 5,750 |
| `N/current_agents_and_artifacts.md` | the three agents, their artefacts and consumers in devbox-setup | U3 | itself | 5,500 |
| `N/product_vs_spec_writer_roles.md` | TPM split of judgement and mechanics; role evidence; rejected role options | U3 U4 | itself | 4,600 |
| `N/req42_and_requirements_templates.md` | requirement templates compared | U4 U1 | itself | 2,900 |
| `N/requirements_as_linked_notes.md` | plain-text requirement tools; change over time; checks; anchors | U3 U4 | itself | 3,700 |
| `N/glossary_ontology_evolution.md` | terminology entry, mappings, change kinds, lint rules | U3 U4 | itself | 5,200 |
| `N/fpf_patterns.md` | FPF pattern ids with vendored line numbers and what each implies | U3 U4 U5 | itself | 3,900 |
| `reports/Спецификация и онтология в Kadmos.md` | index of the notes; reconciliations between notes and kadmos decisions; research-stage question list; limits of the research | U4 U5 | itself | 1,600 |
| total | | | | 88,350 |

**Table 1a — `02_planner_detail.md`.** Header (one paragraph): kind "planner proposals, not re-reviewed after the revision"; `05_revised_candidates.md` wins on conflict; identifier spellings and candidate letters are the planners' (`05 § 2.3`, `06 § 2.0`; W, A, P of planner B = KN, NE, CP per `03_design_space.md § 2`); present tense means "proposed".

| § and heading | Source lines | Take | Leave out | Ids |
|---|---|---|---|---|
| 1 Writing rules beyond `05 § 2.4` | PB 146–216 | U, S, L2, L5–L8, F and the checkable-rule table | L1, L3, L4 → one line `= 05 § 2.4 rule 1`; add one line: S1, S2 differ from `05 § 2.4` rule 5 and from the notes in `06 § 2` | UQ-18 |
| 2 Entering a multi-domain specification | PB 310–326 | table columns W and A; the paragraph on what a session loads | column P | UQ-19 |
| 3 A woven and a trailing link, side by side | PB 374–509 | one trailing-style sentence and its woven twin | whole notes | UQ-20 |
| 4 Ontology budget per feature | PC 80–186, item (h) | whole item | — | UQ-26 |
| 5 A split, worked | PC 367–397 | the part "Split, worked" | the rest | UQ-31 |
| 6 Vocabulary checks | PC 471–493 | the five checks | any check equal to LN5 or LL of `05 § 2.8` → link | UQ-32 |
| 7 What a consumer loads | PD 86–121; PD 210–279 | brief line, vocabulary view and its size, `se_output` concept field; the `show` banner sentence | the rest of 210–279 → `05 § 2.6` | UQ-38, 41, 49 |
| 8 Kinds: what each replaces today | PD 122–153 | the columns "replaces today", D-007 cases, `category` values | kind list → `05 § 2.5`; US-26 | UQ-39 |
| 9 Run conventions | PD 180–198 | whole | — | UQ-40 |
| 10 Roles, authors per kind, hand-offs | PD 402–458 | the three tables; estimates | script subcommands → `05 § 2.7`; add US-27 | UQ-42, 49 |
| 11 Files changed, in order | PD 483–499; 869–882; 1206–1219 | whole | — | UQ-43 |
| 12 One run traced | PD 500–625 | the steps from the owner's sentence to the commits | note bodies | UQ-44 |
| 13 Lean-profile walks | PD 626–648; 1001–1012; 1327–1336 | whole | — | UQ-45 |
| 14 Fallback: one landing role | PD 784–814; 815–852 | draft block, `origin`, `author_role`; steward, main-thread mode, two-round rule | add US-20; first line links `05 § 9.2` F5 | UQ-46 |

**Table 1b — `03_design_space.md`.** Header: kind "synthesis and planner material that no later file carries"; tag legend from `03` 1–47 (tags only); the same spelling and tense notes as 1a.

| § and heading | Source lines | Take | Leave out | Ids |
|---|---|---|---|---|
| 1 Decision axes X1–X15 | `03` 48–72 | whole | add US-10 at X9 | UQ-50 |
| 1.1 Ontology formality | PC 1144–1159 | whole | — | UQ-35 |
| 2 The five forms: lineage from the twelve | `03` 247–261, 510–529, 826–844, 1109–1126, 1369–1382; `03` 1672–1697 | the five heads; the synthesiser's own composition choices | the rest of 1672–1697 → `06 § 6` | UQ-53, 55 |
| 3 Synergies | `03` 162–185; PA 1145–1174 item 6; PC 1104–1143 item 8 | rows with their "closes" column | Y3, Y4, Y8 → one line `withdrawn: 05 § 11`; add US-18 at Y2, US-21 at Y6 | UQ-52, 14, 34 |
| 4 Combinations that do not work N1–N12 | `03` 186–204 | whole | add at N2: basis changed, R1 § 1 E1 | UQ-51 |
| 5.1 Controlled-language form (planner C, candidate B) | PC 567–585; 586–625; 626–690; 809–844 | three answers; fact-type kind, rule sentence form, population check, "second use" threshold, `job` values; one fact-type note and one rule note; drawbacks | scenario and characteristic text | UQ-29 |
| 5.2 Provisional handle and two-phase mint | PA 551–577 | grammar of the provisional handle; `handle` field | — | UQ-13 |
| 5.3 Generated projection as the bridge | PA 147–164 | the projection-script bridge | the rest → `05 § 2.7`, `05 § 3` | UQ-15 |
| 5.4 Meaning in the body, words in frontmatter | PC 80–186, item (a) | whole item; first line: this is level (c) of Q-A, `05 § 2.1` | — | UQ-25; US-13 |
| 5.5 Statement checker, domain sweep, per-domain counters | PD 1156–1190 | those three | the rest → `05 § 3` | UQ-47 |
| 6 Ideas set aside before the candidates | PC 1160–1177 | whole | — | UQ-33 |
| 7 Problem formulations stated by one planner | PB 128–145; PD 42–85 | F3, F6; P4, P7, P8 and the incompatible pairs | the other formulations | UQ-22, 37 |
| 8 Flip conditions not carried into `05 § 9.2` | PB 1289–1301; PD 1414–1460; `03` 1615–1638 | PB rows 1, 2, 5, 6; PD item 7; `03` row F12 | everything § 3.8 below shows as carried | UQ-23, 48, 56 |
| 9.1 Link positions, measured | PB 70–91 | whole | — | UQ-17 |
| 9.2 What FPF's own identifiers show | PA 67–77 | whole | — | UQ-12 |
| 9.3 What C8 does not count | PA 1110–1144 | the remark on C8 | the table and flips | UQ-16 |
| 9.4 Terminology practice read | PC 43–79, item 7 | the item | — | UQ-27 |
| 9.5 Why `part_of` | PC 205–246 | the reasoning for `part_of` and the relation list | the list itself → `05 § 2.5` | UQ-28 |
| 9.6 Which FPF pattern produced which construct | PC 1178–1217 | the pattern-to-construct lines | flips | UQ-36 |

### 3.2 Existing files

"Map rows" = the file's rows in the named map's table 1, applied by § 3.0.

| Path | Operation | Kept | Removed, and home | Stale rows | Must still carry |
|---|---|---|---|---|---|
| RM | rewrite to table 1 | 1–25 (edited), 92–123 (edited) | 26–44 → `00 § 2, § 7, § 8`; 45–59 → `06 § 2`; 60–80 → `06 § 5`; 81–91 → `06 § 6`, P § 8 | DS-18…DS-23 | DQ-32, 33 |
| `00` | edit in place; add § 8, § 9 | all | § 3 point 3 shortened to one line | US-1 | UQ-1, 2, 3; DQ-31 |
| `01` | edit in place | UP map rows | § 7 → history (OV-3); § 9 keeps the not-done list; § 8 column "Default until he answers" gains the outcome column of § 3.8 | US-2…US-7 | UQ-4…UQ-10; UQ-11 as history |
| PA, PB, PC, PD | remove to history after `02d` and `03s` exist | — | tables 1a, 1b; everything else by UP map homes and OV-2…OV-6 | US-8…US-37 where table 5 says "leaves with the file" | — |
| `03` | remove to history after `03s` exists | — | table 1b; the rest by UP map homes | the same | — |
| R1 | edit in place | preamble (legend, severity); § 1; R1-F1, F10, F12, F14, F16, F18, F20; § 3.3 (IS-2, IS-5); § 3.4 (DF-1, DF-4, DF-5) | every other finding, § 4 → `05 § 11`; § 5 → `06 § 6`, last bullet → `00 § 9`; quotes of `03` (DD-24) | DS-1, DS-6 | DQ-26, 27, 28 |
| R2 | edit in place | preamble (legend); § 0.1 (three facts); § 0.2; R2-F2, F3, F8, F11, F13, F14, F17, F18, F19, F25, F26 (lean-setting point), F27, F28, F29 | every other finding, § 2, § 3, § 4, § 5 → `05 § 11`, `06 § 4`; § 6 cut; § 7 → `06 § 6`, last sentence → `00 § 9`; `[C L…]` quotes | DS-24…DS-28 | DQ-27, 29, 30 |
| `05` | edit in place | DN map rows | "What changed…", "Method", § 5 intro, § 10 cut; § 1 → R1 § 1; § 7 → `06 § 1.1`; § 9.1 → `06 § 4`; § 8.3 first paragraph → R2 § 0.2; in § 5.1, § 5.2 the requirement and term notes → `06 § 2` Вариант 1, 2 (record frontmatter stays in § 5.2); in § 5.3–5.5 notes that repeat the fixture; in § 6 the S9 row → § 2.6 and cells "as NE"; in § 8.1, § 8.3 the KN, NE-w, NE-n columns → `06 § 3`; in § 9.3 rows Q-B, Q-C, Q-G, Q-H, Q-J → `06 § 5` (rows Q-A, Q-D, Q-E, Q-F, Q-I stay); § 11 to id, disposition, location, plus the reason of X and P rows; § 12 "Unverified" → `06 § 6` | DS-2…DS-8, 10, 12…14, 16, 28, 29, 31 | DQ-9…DQ-25 |
| `06` | lines 1–137 untouched; one edit below; add § 8 | everything | nothing | DS-30 in place; DS-9, 11, 15, 16, 17 in § 8 | DQ-1…DQ-8 |
| K, I, A, R, Q, L, G, F | edit in place | RL map rows | RL map rows "cut" and "replace by link"; all `### Takeaway`; in every `### Gaps` the blocked-host, allowlist and tag-inventory lines → P § 8 | S-1…S-7, S-9…S-13 | RU-1…RU-29 |
| P | edit in place (OV-10) | preamble (legend, branch, commit); the reconciliation paragraphs of § 3 "Что даёт FPF…" and § 5; § 8 both parts | every other section → heading + link to the note section RL names; "Заключение" cut | S-4, S-5, S-6, S-8 | RU-30…RU-34; DQ-34 |

`06 § 8` (Russian, ≤ 450 words): 8.1 corrections to lines 1–137 — DS-9, DS-11 (the three wordings and their lines, marked unresolved, tied to В4), DS-16, DS-17; 8.2 the question table of § 3.8; 8.3 DS-15; one line: finding ids resolve in `05 § 11`.

`00 § 9` (≤ 350 words): one row per cause 1–9 — the prompt clause (`00 § 6` rule, or history reference to `01` lines 397–447), the clusters, the rule for the next run; the two reviewer observations.

`P § 8` "Решения до начала проектирования": no question is deleted; each that an O-row of `01 § 8` took up gets that O-number; the rest stay unmarked.

### 3.3 One home per duplicate cluster

`06` in a cell means the owner's rendering stays beside the home (K1).

| Cluster | Home after the cut |
|---|---|
| DR-1 | I § A1 (identifiers, minting); K § 2 (links, resolution) |
| DR-2 | K § 5 |
| DR-3 | K § 3 |
| DR-4 | A § 2 |
| DR-5 | A § 1 (formats); A § 7 (id-style table) |
| DR-6 | R § A3 |
| DR-7 | I § A1 "Parallel branches" |
| DR-8 | Q § 6; L § 5 for the change mechanism only |
| DR-9 | Q § 6 (formats); R § B3 (role structure) |
| DR-10 | L § 3; I § B2 for numbering collisions |
| DR-11 | L § 5 (mechanism); I § B5 (new id against revision) |
| DR-12 | L § 1 |
| DR-13 | G § 6 (lifecycle); I § B1 (id structure) |
| DR-14 | G § 2 |
| DR-15 | G § 1 |
| DR-16 | K § 4 (kadmos rule); G § 5 (external practice) |
| DR-17 | G § 8 |
| DR-18 | Q § 2 |
| DR-19 | Q § 4 |
| DR-20 | F Q2 (F.13); F Q1 (F.9); F preamble (edition) |
| DR-21 | I § B3 |
| DR-22 | I § B7 |
| DR-23 | R § B4 |
| DR-24 | I § B9; R § Options matrix |
| DR-25 | Q § 7 |
| DR-26 | P § 8 "Что не удалось проверить" |
| DR-27 | K § 8 |
| DR-28 | the `### Cited Findings` of each section |
| DR-29 | the notes; P is their index |
| DU-1 | `01` header and § 0; each later file keeps only its own tags |
| DU-2 | `00 § 7` (words); `05 § 2.1` (reading); `06 § 2.0` |
| DU-3 | `03s § 6` |
| DU-4 | `01 § 2.1`; `03s § 7` for the formulations of one planner |
| DU-5 | `03s § 9.6`; nowhere else |
| DU-6 | R1 § 1 |
| DU-7 | `01`, by number |
| DU-8 | `05 § 2.5` |
| DU-9 | `06 § 6`; narrowed by `05 § 2.3`, `06 § 2.0` |
| DU-10 | `05 § 2.5` |
| DU-11 | `05 § 2.4`; `02d § 1` for the rules `05` does not carry; `06 § 2.0` |
| DU-12 | `05 § 2.4` rule 5 |
| DU-13 | `05 § 2.2` |
| DU-14 | `05 § 2.5`; `06 § 2.0` |
| DU-15 | `05 § 2.6`; `06 § 2.0` |
| DU-16 | `05 § 2.2` |
| DU-17 | `06 § 5` В5 (question); `05 § 2.6` (mechanism) |
| DU-18 | `05 § 2.1` |
| DU-19 | `05 § 2.5`; R1 § 1 E5 |
| DU-20 | `05 § 2.8` |
| DU-21 | `05 § 3`; `02d § 10` for the tables; `06 § 1.2`, `06 § 2.0` |
| DU-22 | `05 § 2.7` |
| DU-23 | `05 § 2.10` (steps); `02d § 11` (files) |
| DU-24 | `05 § 2.10` M0; `06 § 4` step 0 |
| DU-25 | `05 § 2.10` M2 |
| DU-26 | `05 § 2.5` |
| DU-27 | `06 § 2` Вариант 1 (requirement), Вариант 2 (term, record body); `05 § 5.2` (record frontmatter) |
| DU-28 | `05 § 8.3` |
| DU-29 | `06 § 3` (three options); `05 § 8.1`, `§ 8.2` (K0, IS′, DF′, CP′; goals) |
| DU-30 | `05 § 5.x` "Drawbacks that remain"; `05 § 3` "Named drawbacks"; `03s § 5.1` for the controlled-language form; `06 § 3` |
| DU-31 | `05 § 8` |
| DU-32 | `03s § 3` |
| DU-33 | `05 § 8.3` |
| DU-34 | `06 § 6` |
| DU-35 | the kind line of each file header (K7); no section |
| DU-36 | `05 § 9.2`; `03s § 8` |
| DU-37 | `05 § 6` |
| DU-38 | `03s § 4` (N10) |
| DU-39 | the kind line of each file header |
| DD-1 | R1 § 1 |
| DD-2 | `06 § 2.0` "Три написания…"; `05 § 2.3` keeps carrier field, key rule, `bounded_context` |
| DD-3 | `05 § 2.2`; `06` |
| DD-4 | `05 § 2.1` (rule); `06 § 5` В4 (question) |
| DD-5 | `05 § 2.4`, with the scope of rule 3 from `06 § 1.3`; `06` |
| DD-6 | `05 § 2.6`; `06 § 2.0` S9 table |
| DD-7 | as DU-27 |
| DD-8 | `05 § 2.5`; `06` |
| DD-9 | `05 § 3` (specification); `06 § 1.2` (verdicts) |
| DD-10 | `05 § 2.7`; `06` |
| DD-11 | `05 § 2.9`; `06` |
| DD-12 | `06 § 1.1` |
| DD-13 | `06 § 0` item 1 |
| DD-14 | `06 § 3`; `05 § 8.1` for K0, IS′, DF′, CP′ |
| DD-15 | R2 § 0.2 (assumption); `06 § 3` (three options); `05 § 8.3` (other forms) |
| DD-16 | `06 § 3` note |
| DD-17 | `06 § 4` |
| DD-18 | `05 § 9.2`; `06 § 4` step 1 |
| DD-19 | `06 § 5`; `05 § 9.3` for Q-A, Q-D, Q-E, Q-F, Q-I |
| DD-20 | `06 § 6` |
| DD-21 | `05 § 2.6` "Landing and the gate"; `06 § 5` В6 |
| DD-22 | `06 § 1.1`; the kept findings of R1 § 3.3, § 3.4 and R2 § 1.4–1.6 |
| DD-23 | the text of `05 § 2–5`; `05 § 11` as ledger |
| DD-24 | none; history |
| DD-25 | `README.md` map, one word per file |
| DD-26 | each file's own marks; `05` "Words"; `06` "Слова" |
| DD-27 | `README.md` first section; `06` header |
| DD-28 | `06 § 2` |

### 3.4 Where each unique item lives

| Item | Location after the cut |
|---|---|
| RU-1 | K § 1 |
| RU-2 | K § 3 |
| RU-3 | K § 5 "Documents that contradict current rules" |
| RU-4 | K § 6 |
| RU-5 | I § A1 "Parallel branches" |
| RU-6 | I § A1 |
| RU-7 | I § B3 |
| RU-8 | I § B7 |
| RU-9 | I § B9 |
| RU-10 | A § 3 |
| RU-11 | A § 5 |
| RU-12 | A § 7 |
| RU-13 | A § 4, § 6 |
| RU-14 | R § A1 |
| RU-15 | R § A3 |
| RU-16 | R § B5 |
| RU-17 | R § Options matrix |
| RU-18 | Q § 1 |
| RU-19 | Q § 7 |
| RU-20 | L § 5 |
| RU-21 | L § 6 |
| RU-22 | L § 7 |
| RU-23 | G § 1 |
| RU-24 | G § 5 |
| RU-25 | G § 6 |
| RU-26 | G § 7 |
| RU-27 | F preamble |
| RU-28 | F Q1, Q2 |
| RU-29 | F Q9 Inferences |
| RU-30 | P preamble |
| RU-31 | P § 3 "Что даёт FPF…" |
| RU-32 | P § 5 |
| RU-33 | P § 8 "Решения до начала проектирования" |
| RU-34 | P § 8 "Что не удалось проверить" |
| UQ-1 | `00 § 2` |
| UQ-2 | `00 § 7` |
| UQ-3 | `00 § 4, § 5, § 6` |
| UQ-4 | `01 § 1.1–1.4` |
| UQ-5 | `01 § 2.1, § 2.2` |
| UQ-6 | `01 § 1.5` |
| UQ-7 | `01 § 3` |
| UQ-8 | `01 § 4` |
| UQ-9 | `01 § 5, § 6` |
| UQ-10 | `01 § 8`; the correspondence in `06 § 8.2` |
| UQ-11 | *history*: `01` lines 397–447, referenced from `00 § 9` |
| UQ-12 | `03s § 9.2` |
| UQ-13 | `03s § 5.2` |
| UQ-14 | `03s § 3` |
| UQ-15 | `03s § 5.3` |
| UQ-16 | `03s § 9.3` |
| UQ-17 | `03s § 9.1` |
| UQ-18 | `02d § 1` |
| UQ-19 | `02d § 2` |
| UQ-20 | `02d § 3` |
| UQ-21 | `05 § 2.8` column "Until then" |
| UQ-22 | `03s § 7` |
| UQ-23 | `05 § 9.2`; `03s § 8` |
| UQ-24 | `05 § 5.5` (reduced form); *history*: PB lines 939–1142, referenced from `05 § 5.5` |
| UQ-25 | `03s § 5.4` |
| UQ-26 | `02d § 4` |
| UQ-27 | `03s § 9.4` |
| UQ-28 | `03s § 9.5` |
| UQ-29 | `03s § 5.1` |
| UQ-30 | `06 § 2` Вариант 2, record body |
| UQ-31 | `02d § 5` |
| UQ-32 | `02d § 6` |
| UQ-33 | `03s § 6` |
| UQ-34 | `03s § 3` |
| UQ-35 | `03s § 1.1` |
| UQ-36 | `03s § 9.6` |
| UQ-37 | `03s § 7` |
| UQ-38 | `02d § 7` |
| UQ-39 | `02d § 8` |
| UQ-40 | `02d § 9` |
| UQ-41 | `05 § 2.6`; the `show` banner in `02d § 7` |
| UQ-42 | `02d § 10` |
| UQ-43 | `02d § 11` |
| UQ-44 | `02d § 12` |
| UQ-45 | `02d § 13` |
| UQ-46 | `02d § 14` |
| UQ-47 | `03s § 5.5` |
| UQ-48 | `05 § 9.2`; `03s § 8` |
| UQ-49 | `02d § 7, § 10` |
| UQ-50 | `03s § 1` |
| UQ-51 | `03s § 4` |
| UQ-52 | `03s § 3` |
| UQ-53 | `03s § 2` |
| UQ-54 | fixture: `06 § 2` notes; the independence claim: `05 § 3` |
| UQ-55 | `03s § 2` |
| UQ-56 | `05 § 9.2`; `03s § 8` |
| DQ-1 | `06 § 2.0`, lines 137–153 |
| DQ-2 | `06 § 1.3` |
| DQ-3 | `06 § 1.1, § 1.2` |
| DQ-4 | `06 § 2.0` S9 table |
| DQ-5 | `06 § 2` Вариант 2, Вариант 3 |
| DQ-6 | `06 § 2` Вариант 3; `06 § 6` |
| DQ-7 | `06`, closing paragraph |
| DQ-8 | `06 § 8.2` |
| DQ-9 | `05 § 2.1`; `05 § 9.3` |
| DQ-10 | `05 § 2.1` |
| DQ-11 | `05 § 2.4` |
| DQ-12 | `05 § 2.6` |
| DQ-13 | `05 § 2.7` |
| DQ-14 | `05 § 2.8` |
| DQ-15 | `05 § 2.10` |
| DQ-16 | `05 § 2.11` |
| DQ-17 | `05 § 3` |
| DQ-18 | `05 § 4` |
| DQ-19 | `05 § 5.1, § 5.2` |
| DQ-20 | `05 § 5.3–5.5` |
| DQ-21 | `05 § 6` |
| DQ-22 | `05 § 8.2` |
| DQ-23 | `05 § 9.2` |
| DQ-24 | `05 § 11` |
| DQ-25 | `05 § 12` "Tentative" |
| DQ-26 | R1 § 1 |
| DQ-27 | binding: R1 § 2–3, R2 § 1 (table 3.2); spent: `05 § 11` |
| DQ-28 | R1-F18 |
| DQ-29 | R2 § 0.2 |
| DQ-30 | R2 § 0.1 |
| DQ-31 | `00 § 9` |
| DQ-32 | `README.md` |
| DQ-33 | `README.md` map |
| DQ-34 | P § 8 "Что не удалось проверить" |

### 3.5 Stale and contradictory statements

"Leaves" = the location is removed by table 3.2 and no moved block carries the statement.

| Row | Correction | Applied at |
|---|---|---|
| S-1 | legend says the tag covers "read" and "returned by search"; each item P § 8 names is retagged as search | I:7 and the named items |
| S-2 | the same for `[V]`; G:47 retagged as search | G:3, G:47, the named items |
| S-3 | "empty" → holds `.vault-spec.txtpb`, link K § 4 | A:92 |
| S-4 | marked as inference from illustrative vectors and one request, link `06 § 1.3` | K:151; P:13 leaves |
| S-5 | three statements kept apart: kadmos does not repoint today (fact); the owner ruled that link targets may change (`00 § 7`); the candidate decision is `05 § 2.2` | K:218, K:327, K § 2, I § A3; P:21 leaves; P § 5 edited |
| S-6 | D-006 constrains `aliases` only, link K:172 and R1 § 1 E7 | K:319, K § 8(b), P:256; P:108 leaves |
| S-7 | one line at each inference: collides with D-054, D-064 or D-065, link P § 5; D-015 reopened, link `00 § 2` | G:62, G:199, G:263, L § 5 Inferences, L:57, F Q5 Inferences, I:387; I:350 leaves |
| S-8 | section replaced by link to `06 § 2` | P:191–193 |
| S-9 | retagged `[search]` | Q:180 |
| S-10 | R § A2 leaves; one legend line over the R § B1 table: cells join a search quote with recalled detail | R § B1 |
| S-11 | the SKOS rows become a link to G § 2; no tag stays in I | I § B1 |
| S-12 | none: F preamble and F:480 state the limit | — |
| S-13 | none: stated in place | — |
| US-1 | point 3 cut to one line: closed by § 7 | `00 § 3` |
| US-2 | at each place: closed by `00 § 7` | `01 § 1.5` (U5), `§ 8` (O1), `§ 4`, `§ 3` (G6), `§ 5` (T4), `§ 9`; `§ 7` leaves |
| US-3 | authority line limited to D-015; link `00 § 7`, `05 § 2.2` | `01` header |
| US-4 | D-006 row scoped to `aliases`; link R1 § 1 E7 | `01 § 4` |
| US-5 | K6 marked as today's rule; link `00 § 7`, `05 § 2.2` | `01 § 2.1` |
| US-6 | U3: partly known; link R1 § 1 E11, `05 § 2.9` | `01 § 1.5` |
| US-7 | one line after S8: S9 is defined in `00 § 7` | `01 § 3` |
| US-8 | leaves | — |
| US-9 | leaves | — |
| US-10 | at X9: the "pin" outcome was withdrawn, link R1 § 1 E15 | `03s § 1`; other places leave |
| US-11 | leaves | — |
| US-12 | leaves | — |
| US-13 | first line of the block: an alternative not taken, level (c) of Q-A | `03s § 5.4`; other places leave |
| US-14 | leaves | — |
| US-15 | Y3 not moved | — |
| US-16 | leaves | — |
| US-17 | Y4 not moved | — |
| US-18 | header note of `02d` and `03s`; one mark at Y2 | `02d`, `03s` headers; `03s § 3` |
| US-19 | leaves | — |
| US-20 | one line: no reader of `origin` is named, link `05 § 2.4` | `02d § 14` |
| US-21 | at Y6: the answer-note kind was withdrawn, link R1 § 1 E10 | `03s § 3`; other places leave |
| US-22 | leaves (no worked body is moved; `02d § 3` holds two sentences) | — |
| US-23 | Y8 not moved; other places leave | — |
| US-24 | leaves | — |
| US-25 | leaves | — |
| US-26 | the working record has a temporary home, link `06 § 1.3` | `02d § 8` |
| US-27 | one line: omissions listed in R1-F14 | `02d § 10` |
| US-28 | leaves | — |
| US-29 | leaves | — |
| US-30 | leaves | — |
| US-31 | leaves | — |
| US-32 | leaves | — |
| US-33 | leaves | — |
| US-34 | leaves | — |
| US-35 | leaves; the correspondence is `06 § 8.2` | — |
| US-36 | leaves | — |
| US-37 | header note of `02d` and `03s`: present tense means "proposed" | `02d`, `03s` headers |
| DS-1 | only `INV-00007` is under `nomos`; `SPEC-00003` under `oikos`; `TERM-00042` under `fpf`; the vectors are illustrations (checked again here: vectors file lines 14, 21, 203) | R1 § 1 E11 |
| DS-2 | sentences using `TERM-00042` as an observation about nomos are removed; link `06 § 1.3` | `05 § 2.9`, `§ 4`, `§ 5.2`, `§ 9.2` F7; the other places leave |
| DS-3 | "nomos's" → the illustrative vault `oikos` | `05 § 5.5`, if the line survives shortening |
| DS-4 | the reason for `_` and `-` is the reviser's choice, not D-006; link `06 § 2.0` | `05 § 2.3`, `§ 11.1` row R1-F1, `§ 12` |
| DS-5 | row R1-F18: re-opened for `.`; row R2-F17: a condition of NE-w; links `06 § 2.0`, `06 § 1.1` | `05 § 11`; `§ 9.1` leaves; F3 of `05 § 9.2` gains the dot test |
| DS-6 | the working record has a temporary home; link `06 § 1.3` | R1 § 1 E13, R1-F14, `05 § 2.7`, `05 § 11.1` row R1-F14 |
| DS-7 | "landed" presupposes a Git repository; link `06 § 1.3`, `06 § 5` В6 | `05` "Words" |
| DS-8 | rule 3 holds for kept-current kinds; link `06 § 1.3` | `05 § 2.4` |
| DS-9 | the scope of the status rule | `06 § 8.1` |
| DS-10 | KN's verdict reason: a record note is the acceptance condition; link `06 § 1.1` | `05 § 5.1`, `§ 6` column KN, `§ 8.3`; `§ 8.1` KN column leaves |
| DS-11 | the three wordings are listed with their lines, marked unresolved and tied to В4; no wording is chosen | `06 § 8.1` |
| DS-12 | section replaced by link to `06 § 1.1` | `05 § 7` |
| DS-13 | default arrangement per `06 § 2.0` | `05 § 5.2`, `§ 5.4`, `§ 6` |
| DS-14 | NE-w also mints for requirements and invariants | `05 § 5.2` |
| DS-15 | one line: the count of kinds in row C6 differs from the removed `05 § 8.1`; not re-derived | `06 § 8.3` |
| DS-16 | `05` header: what it specifies and what it depends on; `06:3` | `05` header; `06 § 8.1` |
| DS-17 | the verdicts are recommendations to the owner; A2 is a default while В3 is open | `06 § 8.1` |
| DS-18 | sentence removed | RM |
| DS-19 | sentence removed | RM |
| DS-20 | sentence removed | RM |
| DS-21 | sentence removed | RM |
| DS-22 | sentence removed | RM |
| DS-23 | position given by section, paragraph title and line only | RM |
| DS-24 | R2-F4 and R2 § 2 leave | — |
| DS-25 | leaves | — |
| DS-26 | leaves | — |
| DS-27 | R2 § 4 and `05 § 9.1` leave; `06 § 4` is the one statement | — |
| DS-28 | the value R2 § 0.2 gives for the term class named, tagged `[A]` | R2-F8, `05 § 3` |
| DS-29 | tagged `[A]` | `05 § 5.2`, `§ 6` row S2; `§ 8.3` where the row survives |
| DS-30 | `[Д]` appended | `06:537` |
| DS-31 | header line: § 8.2 is the reviser's judgement | `05` header, `§ 12` |

### 3.6 Write sets

| Set | Files (no other set touches them) | Runs | Links it must emit |
|---|---|---|---|
| W1 research | K, I, A, R, Q, L, G, F, P | in parallel | between notes per DR homes of § 3.3; to P § 5, P § 8; to `../Kadmos spec design/00_owner_brief.md § 2, § 7`, `…/06_acceptance.md § 1.3, § 2`, `…/04_review_1_distinctions_and_facts.md § 1`, `…/05_revised_candidates.md § 2.2`, `…/01_goals.md § 8` |
| W2 upstream | `00`, `01`; creates `02d`, `03s`; then removes PA, PB, PC, PD, `03` | in parallel | `01` → `00 § 7`, `06 § 8`; `02d`, `03s` → `05 § 2.1, § 2.3, § 2.4, § 2.5, § 2.6, § 2.7, § 2.8, § 2.10, § 3, § 9.2, § 11`, R1 § 1, `06 § 1.3, § 2.0, § 6`; `00 § 9` → history references |
| W3 downstream | R1, R2, `05` | in parallel | `05` → R1 § 1, R2 § 0.2, `06 § 1.1, § 1.3, § 2, § 2.0, § 3, § 4, § 5, § 6`, `02_planner_detail.md § 1, § 7, § 10, § 11, § 13`, `03_design_space.md § 2, § 8`, history for UQ-24; R1, R2 headers → `05 § 11`, `06 § 1.1` |
| W4 entry | `06`, `README.md` | after W1–W3 | `06 § 8` → `05 § 9.3`, `05 § 11`, `01 § 8`; `README.md` → every file of table 1 and the six links of K5; the six removed paths as history |

W1–W3 do not wait for one another: every heading another set links to is fixed in tables 1, 1a, 1b and § 3.2. W4 ends with K4 and K6 over the whole tree and reports failures without editing files of another set.

### 3.7 Shortening rules

| Rule | Pattern | Do | Do not | Corpus example |
|---|---|---|---|---|
| P1 | F.19 | open a section with the claim, rule or instruction its reader acts on | open with how the text came to be | `05` lines 28–43 "What changed since version 1" goes; `05 § 2.2` starts at the decision |
| P2 | F.19 | keep every quantity, threshold, order, exception and condition that changes an action | trade one for a general word | `05 § 2.7` keeps "the stand-in never refuses what Lynkeus admits"; it drops "were in no cost row of version 1" |
| P3 | F.19 | remove a negative only when no reader held the denied view | remove a negative that is the claim | `05 § 2.7` "It is not `consistency_checker`" stays: the planners proposed exactly that (US-23) |
| P4 | F.19 | reread each edited sentence with the sentences its meaning depends on | leave "as above", "version 1", "see 3.2" pointing at removed text | `05 § 5.x` "Lineage: planner A2" becomes a link to `03_design_space.md § 2` |
| C1 | A.6.3.CSC | shorten from the baseline text of the section | shorten from a map's label or from another file's summary of it | F Q1: cut from F 8–96, not from P § 3 |
| C2 | A.6.3.CSC | drop detail only when the use named for the section in the map does not act on it; the file header gives the return: commit and path | add a note per dropped detail | G § 4 (use U4, not cited after the planners): methods reduced to name, source, one line each |
| C3 | A.6.3.CSC | carry the evidence tag and the status word with every surviving claim | let a claim grow stronger in the cut | I § B1 SKOS `[prior]` does not become `[fetched]`; R2 § 0.2 numbers keep `[A]`; "accepted" in `06` stays a recommendation |
| D1 | C.11.DUA | keep an evidence block if a surviving verdict, rule or open question cites it, or a named use would act differently without it | keep it because it is true | R § B1 (1,268 words, mostly recall, no citation in `01`–`06`) is cut to the rows R § Options matrix cites; R1-IS-2 and R2-F19 stay whole: `06 § 1.1` rests on them |
| D2 | C.11.DUA | replace a quotation of a source held in this repository by its id and line | re-quote it | F Q1–Q7: vendored FPF passages become pattern id, line, inference |
| D3 | C.11.DUA | keep in a note's `### Gaps` only what limits a claim of that note | repeat the network limits | blocked hosts and the allowlist live in P § 8 only |
| Q1 | C.39.QR | under each file title, one line: the question the file answers and for which use | let a file answer a question nobody asks | Q § 5 goes: no use is named for it |
| Q2 | C.39.QR | where a kept result bears on a decision, name the decision by link | leave the result unattached | L § 6 check set → "input to `vault_auditor`: `05 § 2.7`"; I § B5 → `06 § 2`, `05 § 2.3` |
| A1 | A.15.10 | `README.md` gives, in this order: the result sought and the question open now; the method for the next operation; which statements are rulings, recommendations, unverified, each as a link; where the material is; the next operation and what triggers it | keep a second copy of options, questions or owner statements | RM 26–91 become links (OV-11); the method line is RM 20–22 |
| A2 | A.15.10 | state the reading position by section, paragraph title and line | estimate a share read | RM 13–14 |
| N1 | NSTD.1 | preserve through every cut: ids (D-0nn, CAD-FR-n, K-n, G-n, S-n, C-n, E-n, F-n, R1-…, R2-…, Q-…, В-n), evidence tags, `file:line` references, and the relation claim → evidence | drop the tag or the reference with the quotation | K § 3 keeps each CAD-FR number and status when its gist is shortened |
| N2 | NSTD.2 | keep run order across files and say in `README.md` that it is the order of the run, not of authority | let a later file read as the stronger one | `05 § 8.2` against `06 § 1` (DS-31) |
| N3 | NSTD.2 | define or link an id at its first use in each file | rely on a definition in a file the reader has not opened | "S9" → `00 § 7`; "A2" → `05 § 3`; "K7" → `01 § 2.1` |
| N4 | NSTD.3 | when a removed file was the link between two kept statements, write the link explicitly; if the source does not establish it, write "not established" | bridge with a plausible sentence | Q-D…Q-I in `06 § 1.1` → `06 § 8.2`; DS-11 stays unresolved |
| N5 | NSTD.6 | after editing a file, answer its K8 questions and locate its rows of § 3.4 from the edited file alone | judge the result by its length | — |

### 3.8 Gaps of the reviews closed here

**Flip tables.** Read in full: `03 § 9`, PA § 6, PB § 8, PC § 9 (flip paragraph), PD § 7, `05 § 9.2`, `05 § 9.3`.

| Source row | Carried by |
|---|---|
| `03` F1–F11 | `05 § 9.2` F1–F11, same numbers; F3 lost the dot test, which `06 § 4` step 1 restores; F7 carries DS-2 |
| `03` F12 | not carried → `03s § 8` |
| `03` F13 | `05 § 9.3` Q-I |
| `03` F14 | `05 § 9.2` F13 |
| PA § 6 (a)–(d) | F3, F1, F6, F13 |
| PB § 8 rows 3, 4, 7, 8 | F3; F7; Q-H; the "unknown" line under the table |
| PB § 8 rows 1, 2, 5, 6 | not carried → `03s § 8` |
| PC § 9 flips | F7, Q-H; the two Lynkeus conditions equal PB rows 1, 2 |
| PD § 7 items 1–6 | F8; F5; F3; F2 and F1; F6 with `06 § 4` step 3; F10 |
| PD § 7 item 7 | not carried → `03s § 8` |
| `05 § 9.2` F14 | new in `05` |

**Questions.** Read in full: `01 § 8`, `03 § 10`, `05 § 9.3`, `06 § 5`. Cells marked (map) rest on the review maps, not on a reading of the target.

| `01 § 8` | `03 § 10` | `05 § 9.3` | `06` | Outcome |
|---|---|---|---|---|
| O1 | Q3 | Q-A | В4 asks level (b); level (c) is asked only in `05` | the reading is closed by `00 § 7` |
| O2 | Q1, Q8 | Q-D, Q-I | § 5 "возвращают" (IS′); Q-I cited in § 1.1 only | anchors settled by `05 § 2.5` (map) |
| O3 | Q6 | — | — | not asked after `03`; fixed per form, `05 § 2.3` (map) |
| O4 | — | Q-B in part | В2; § 6 | default stood |
| O5 | — | — | — | default stood |
| O6 | — | — | — | default stood; a `goal` kind exists in options 2, 3 |
| O7 | Q5 | Q-G | В3 | open |
| O8 | — | F1, F2 of § 9.2 | § 6 | not an owner question |
| O9 | — | — | — | settled, `05 § 2.5` (map) |
| O10 | — | — | — | default stood, `05 § 2.3` (map) |
| O11 | — | — | В6 for the work profile | default stood |
| O12 | — | — | § 4 step 6 | followers |
| — | Q2 | Q-C, Q-B | В1, В2 | open |
| — | Q4 | Q-H | В5 | open |
| — | Q7 | Q-E | § 5 "возвращают" (CP′) | asked only on request |
| — | Q9 | Q-J | В4, second consequence; § 1.1 KN condition 1 | DS-11 |
| — | — | Q-F | § 5 "возвращают" (DF′) | asked only on request |
| — | — | — | В6 | new in `06`, from F5, F14 |
| — | — | — | § 5 formal confirmations | from R1-F20 |

**Vectors.** `SPEC-00003` is under `oikos` (`/home/user/kadmos/standards/kadmos_links_vectors.txtpb` lines 21, 24, 95, 97); DS-1, DS-3 use it.

**Other "(h)" rows of UP decided by reading `05 § 2.4, § 2.7, § 2.8, § 3`:** UQ-18, 42 are absent from `05` (moved); UQ-21 is present (`05 § 2.8`); UQ-41 present except the banner.

### Table K8 — questions for check K8

| Use | Question | File that answers |
|---|---|---|
| U1 | What are the three options? | `06 § 2` |
| U1 | What must I answer, and what does each answer decide? | `06 § 5` |
| U1 | What in the part I have read was corrected? | `06 § 8` |
| U2 | Where did the owner stop, and what is the next operation? | `README.md` |
| U2 | What did the owner say about immutability, in his words? | `00 § 7` |
| U3 | Which clauses of which kadmos decisions does the repoint rule override? | `05 § 2.2` |
| U3 | Who writes which kind and hands it to whom? | `02_planner_detail.md § 10` |
| U3 | Which devbox-setup files consume today's artefacts? | A § 3 |
| U4 | Why is IS′ outside the three, and on which findings? | `06 § 1.1`, then R1 § 3.3 or R2 § 1.4 |
| U4 | Which combinations of parts were found not to work? | `03_design_space.md § 4` |
| U4 | What supports the claim that agents misreproduce identifiers? | I § B7 |
| U5 | Which prompt clauses produced the repetition? | `00 § 9` |

### Limits

| Limit | Effect |
|---|---|
| word counts in table 1 are estimates from the maps' section totals and a guessed share for "keep shortened" | K9 allows ±15 % per file |
| the repository facts of R1 § 1 were not compared with K, I, A fact by fact | a residual overlap between R1 § 1 and K § 5–6 may remain; it is not a row of any map |
| `C.40` was read for § 4.1, § 4.2 and its checklist only; `C.32` § 4 and its checklist; `A.1.STM` § 4.4 and its checklist | no other section of those patterns shaped the plan |
| DS-11 and DS-15 are recorded, not resolved | they need the acceptance author's or the owner's word |
| `_trim/` is scaffolding: `00 § 8`, `00 § 9` and `06 § 8.2` take from it and from this file what must outlive it | remove `_trim/` only after W2 and W4 |

# Review of the upstream design files (trim run, step 1)

| Item | Value |
|---|---|
| Scope | `Kadmos spec design/` files `00`, `01`, `02_planner_A`…`D`, `03` |
| Status of this file | review findings and candidate verdicts; nothing here is a decision or authorises a cut |
| Short names | `00` = `00_owner_brief.md` · `01` = `01_goals.md` · `A`, `B`, `C`, `D` = `02_planner_A_identity_first.md`, `…_B_prose_first.md`, `…_C_meaning_first.md`, `…_D_agents_first.md` · `03` = `03_consolidated_candidates.md` · `04-1` = `04_review_1_distinctions_and_facts.md` · `05` = `05_revised_candidates.md` · `06` = `06_acceptance.md` |
| Candidate tags | planner tags as in `03` header; consolidated tags KN, NE, IS, DF, CP |
| Words | counted per line range as whitespace-separated tokens, fenced blocks included |
| Uses, causes | U1–U5 and causes 1–6 as in `_trim/00_trim_brief.md` |
| "carried forward to" | where the content of the section now lives; "nowhere" = only in this section |
| Not verified | see the last table |

| FPF pattern | What it changed in this review |
|---|---|
| E.23 | each repetition is one cluster row tied to one cause, so a cut can be re-checked against that cause |
| STR.18 | a verdict follows from a named use; a section with no use and a downstream home is cut, a section with a use and no home is kept |
| A.7 | superseded, wrong and unverified statements are listed apart (table 4) and are not counted as content to carry; candidate, decision and owner statement are separate kinds in table 1 |

## 1. Section map

| file | section (lines) | words | kind | uses | carried forward to | verdict | reason |
|---|---|---|---|---|---|---|---|
| 00 | title and purpose (1–7) | 71 | metatext | U2 | README | keep | entry to the brief |
| 00 | § 1 The question (8–22) | 134 | owner statement | U1 U2 | 01 § 1 | keep | sole statement of the question |
| 00 | § 2 Owner statements (23–54) | 316 | owner statement | U1 U2 U4 | 05 § 2.1 (ruling words only) | keep | sole verbatim home |
| 00 | § 3 Orchestrator's reading (55–81) | 350 | owner statement (a reading, not the owner's words) | U4 | 01 § 1.5, § 8 | keep shortened | point 3 superseded by § 7; only the § 7 heading says so |
| 00 | § 4 Established material (82–115) | 296 | method-trail | U2 U5 | nowhere | keep | sole source list with FPF line numbers |
| 00 | § 5 Governing method (116–131) | 145 | method-trail | U5 | nowhere | keep | owner-set method |
| 00 | § 6 Rules for every agent (132–148) | 171 | method-trail | U5 | nowhere | keep | input to the cause analysis |
| 00 | § 7 Owner ruling after stage 1 (149–173) | 322 | owner statement | U1 U2 U3 U4 | 05 § 2.1; 06 § 2.0 | keep | binding; sole verbatim home; defines S9 |
| 01 | header, marks, FPF (1–22) | 239 | metatext | U2 | 05 header (marks) | keep shortened | marks legend is used by every later file; pattern list is trail |
| 01 | § 0 Words (23–41) | 334 | shared base | U2 U3 | 05 header (Words, extends) | keep | sole glossary of the run |
| 01 | § 1, 1.1, 1.2 (42–71) | 397 | goal | U2 U4 | nowhere | keep | P/A/B split cited by number downstream |
| 01 | § 1.3 Participants (72–83) | 330 | goal | U3 U4 | nowhere | keep | sole home |
| 01 | § 1.4 Chain from use (84–107) | 312 | goal | U4 | nowhere | keep | sole home |
| 01 | § 1.5 Unsupported dependencies U2–U8 (108–131) | 479 | goal | U1 U4 | 05 § 2.9 (U3); 05 § 2.5 (U8) | keep shortened | U5 closed by 00 § 7; U3 partly settled |
| 01 | § 2 intro (132–145) | 149 | method-trail | U4 | nowhere | keep shortened | frames § 2.1 |
| 01 | § 2.1 Mechanisms K1–K16, KP (146–167) | 1396 | goal | U3 U4 U5 | 05 § 2.11 (cites by number) | keep | sole home of the causes and their evidence |
| 01 | § 2.2 What the challenge changes (168–187) | 261 | goal | U4 | nowhere | keep | sole home |
| 01 | § 3 Goals: S1–S8, G table (188–217) | 677 | goal | U2 U3 U4 | 05 § 6; 05 § 8.2 | keep | sole definitions; S9 is absent (00 § 7) |
| 01 | § 3 G1–G10 (218–313) | 1174 | goal | U3 U4 | 05 § 8.2 (by number) | keep shortened | sole 'recognised when' checks; G6 clause stale |
| 01 | § 4 Non-goals, protected conditions (314–355) | 530 | goal | U3 U4 | 05 § 2.2, § 2.3 | keep shortened | rows conditional on the D-033 reading closed; D-006 row mis-scoped |
| 01 | § 5 Tensions T1–T13 (356–373) | 493 | goal | U4 | nowhere | keep | sole home; T4 stale |
| 01 | § 6 Characteristics C1–C13 (374–396) | 572 | goal | U4 | 05 § 8.1; 06 § 3 | keep | sole definitions |
| 01 | § 7 Assignment to planners (397–447) | 593 | method-trail | U5 | nowhere | keep shortened | the prompt behind causes 1 and 2; item 8 stale |
| 01 | § 8 Open points O1–O12 (448–464) | 470 | goal | U1 U4 | 03 § 10; 05 § 9.3; 06 § 5 | keep shortened | O1 closed; mapping O→В not stated anywhere |
| 01 | § 9 A.7 review, tentative (465–495) | 383 | metatext | U5 | 06 § 6 (open items) | keep shortened | keep the not-done list only |
| A | header (1–15) | 131 | metatext | none | 01 header | cut | marks repeated |
| A | § 0 What changed (16–25) | 109 | method-trail | U4 | C § 8 | replace by link | withdrawn in-place candidate; DU-3 |
| A | § 1 P1–P7, FPF applied (26–66) | 708 | method-trail | U4 U5 | nowhere | keep shortened | formulations overlap B, C, D § 1; DU-4 |
| A | § 1 What FPF's own identifiers show (67–77) | 146 | measurement | U1 U4 | 03 § 3 (Y2, a remark only) | keep | owner invited FPF-like ids; only here |
| A | § 2, 2.1 Kinds, U8 (78–100) | 249 | shared base | U3 | 05 § 2.5 | replace by link | DU-8, DU-10 |
| A | § 2.2 Prose-link rule (101–117) | 185 | shared base | U3 | 05 § 2.4 | replace by link | DU-11 |
| A | § 2.3 Change classes, relations (118–132) | 139 | shared base | U3 | 05 § 2.5 | replace by link | change list superseded |
| A | § 2.4 Repoint rule (133–146) | 172 | shared base | U3 | 05 § 2.2 | replace by link | 'extends D-062' wrong |
| A | § 2.5 Agent-side base (147–164) | 185 | shared base | U3 U4 | 05 § 2.7; 05 § 3 | keep shortened | projection-script bridge only here |
| A | § 2.6 kadmos files (165–176) | 105 | shared base | U3 | 05 § 2.2; 05 § 2.10 | replace by link | DU-23 |
| A | § 2.7 Migration M0–M7 (177–197) | 297 | shared base | U3 | 05 § 2.10 | replace by link | DU-23 |
| A | § 3, 3.1 Candidate 1, three answers (198–214) | 162 | candidate description | U4 | 03 § 1; 03 § 6.2 | keep shortened | axis value: edition is the referent |
| A | § 3.2–3.6 (215–327) | 1298 | candidate description | U4 | 03 § 6.2 (2)–(10); 05 § 5.2 | replace by link | `~`, id in `aliases`, `in-question` superseded |
| A | § 3.7 Scenarios (328–383) | 572 | scenario walk | none | 05 § 6 | cut | cause 2 |
| A | § 3.8 Example notes (384–487) | 382 | worked example | none | 05 § 5.2 | cut | superseded spelling; R1-F7 |
| A | § 3.9 Advantages, drawbacks (488–507) | 216 | drawback | U4 | 03 § 6.2 (14) | replace by link | DU-30 |
| A | § 3.10 Characteristics, goals (508–531) | 311 | measurement | none | 05 § 8 | cut | superseded twice |
| A | § 4, 4.1 Candidate 2, three answers (532–550) | 206 | candidate description | U4 | 03 § 1; 03 § 6.3 | keep shortened | axis value: item root is the referent |
| A | § 4.2 Identifier grammar (551–577) | 308 | candidate description | U4 | 03 § 6.3 (2) | keep shortened | provisional handle, `handle` field only here |
| A | § 4.3–4.6 (578–655) | 850 | candidate description | U4 | 03 § 6.3 (3)–(10); 05 § 5.3 | replace by link | frontmatter rename and answer note contradicted |
| A | § 4.7 Scenarios (656–705) | 465 | scenario walk | none | 05 § 6 | cut | cause 2 |
| A | § 4.8 Example notes (706–816) | 448 | worked example | none | 05 § 5.3 | cut | superseded; R1-F7 |
| A | § 4.9 Advantages, drawbacks (817–837) | 226 | drawback | U4 | 03 § 6.3 (14); 06 § 1.1 | replace by link | DU-30 |
| A | § 4.10 Characteristics, goals (838–861) | 326 | measurement | none | 05 § 8 | cut | superseded twice |
| A | § 5, 5.1 Candidate 3, three answers (862–878) | 142 | candidate description | U4 | 03 § 1; 03 § 6.1 | keep shortened | axis value: numbered note is the referent |
| A | § 5.2–5.6 (879–960) | 786 | candidate description | U4 | 03 § 6.1 (2)–(10); 05 § 5.1 | replace by link | DU-14, DU-21 |
| A | § 5.7 Scenarios (961–1001) | 329 | scenario walk | none | 05 § 6 | cut | cause 2 |
| A | § 5.8 Example notes (1002–1064) | 238 | worked example | none | 05 § 5.1 | cut | superseded; R1-F7 |
| A | § 5.9 Advantages, drawbacks (1065–1085) | 210 | drawback | U4 | 03 § 6.1 (14) | replace by link | DU-30 |
| A | § 5.10 Characteristics, goals (1086–1109) | 280 | measurement | none | 05 § 8 | cut | superseded twice |
| A | § 6 Trade-off, flip (1110–1144) | 486 | decision axis | U1 U4 | 03 § 8; 03 § 9; 05 § 9.2 | keep shortened | remark on C8 only here |
| A | § 7 Synergies (1145–1174) | 313 | decision axis | U4 | 03 § 3 | keep shortened | item 6 (mixed form) worked nowhere; rest DU-32 |
| A | § 8 A.7 review (1175–1197) | 262 | metatext | none | nowhere | cut | self-report |
| A | § 9 Tentative (1198–1212) | 181 | metatext | U4 | 06 § 6 | replace by link | DU-34 |
| B | header, three-candidate table (1–23) | 389 | metatext | none | 03 § 1 | cut | marks repeated; table absorbed |
| B | § 0, 0.1 Facts (24–69) | 481 | measurement | U4 | 05 § 1 | replace by link | DU-6; corrected by E-facts |
| B | § 0.2 Measurement (70–91) | 255 | measurement | U4 | 03 § 2.1 (two percentages only) | keep | sole table and method |
| B | § 0.3 FPF applied (92–118) | 330 | metatext | none | nowhere | cut | DU-5 |
| B | § 0.4 Withdrawn candidate (119–127) | 96 | method-trail | U4 | C § 8 | replace by link | DU-3 |
| B | § 1 F1–F6 (128–145) | 424 | method-trail | U4 U5 | nowhere | keep shortened | F3, F6 only here; rest DU-4 |
| B | § 2, 2.1 Writing rules (146–216) | 917 | shared base | U3 | 05 § 2.4 (five rules) | keep | fullest rule set; unit bounds, sentence forms, checkable table not in 05 |
| B | § 2.2 Statement and record kinds (217–236) | 216 | shared base | U3 | 05 § 2.2 | replace by link | per-kind permission contradicted (R1-F5) |
| B | § 2.3 Repointing (237–275) | 520 | shared base | U3 | 05 § 2.2; 05 § 2.5; 05 § 2.6 | replace by link | `pinned_to`, `code_follows`, display clause removed |
| B | § 2.4–2.7 (276–309) | 326 | shared base | U3 | 05 § 2.5; 05 § 2.7; 05 § 2.10 | replace by link | DU-22, DU-24 |
| B | § 2.8 Entering a multi-domain spec (310–326) | 311 | shared base | U3 | nowhere | keep | only navigation table of the run |
| B | § 3, 3.1 Candidate W (327–345) | 242 | candidate description | U4 | 03 § 6.1 | keep shortened | axis value: relation carried by prose only |
| B | § 3.2 Vault form (346–373) | 310 | candidate description | U4 | 03 § 6.1 (2)–(5) | replace by link | `lineage` dropped |
| B | § 3.3 Example notes (374–509) | 523 | worked example | U3 U5 | nowhere (contrast case) | keep shortened | keep the trailing-style contrast only |
| B | § 3.4–3.8 (510–576) | 762 | candidate description | U4 | 03 § 6.1 (6)–(11); 05 § 2.10 | replace by link | DU-23, DU-28 |
| B | § 3.9 Scenarios (577–621) | 580 | scenario walk | none | 05 § 6 | cut | cause 2 |
| B | § 3.10 Advantages, drawbacks (622–642) | 210 | drawback | U4 | 03 § 6.1 (14) | replace by link | DU-30 |
| B | § 4, 4.1 Candidate A (643–663) | 345 | candidate description | U4 | 03 § 6.2 | keep shortened | axis value: id equals basename, no counter |
| B | § 4.2 Vault form (664–705) | 479 | candidate description | U4 | 03 § 6.2 (2)–(5) | replace by link | label aliases removed |
| B | § 4.3 Example notes (706–811) | 405 | worked example | none | 05 § 5.2 | cut | § 3.3 fixture with another id; DU-27 |
| B | § 4.4–4.8 (812–874) | 723 | candidate description | U4 | 03 § 6.2 (6)–(11) | replace by link | `confirmed_under` removed |
| B | § 4.9 Scenarios (875–913) | 431 | scenario walk | none | 05 § 6 | cut | cause 2 |
| B | § 4.10 Advantages, drawbacks (914–938) | 294 | drawback | U4 | 03 § 6.2 (14) | replace by link | DU-30 |
| B | § 5, 5.1 Candidate P (939–962) | 324 | candidate description | U4 | 03 § 6.5 | keep shortened | axis value: unit is an anchored paragraph |
| B | § 5.2 Vault form (963–988) | 264 | candidate description | U4 | 03 § 6.5 (2)–(6) | replace by link | carried |
| B | § 5.3 Example notes (989–1088) | 521 | worked example | U4 | 03 § 6.5 (12) (not re-read) | replace by link | only passage-form example family |
| B | § 5.4–5.8 (1089–1142) | 650 | candidate description | U4 | 03 § 6.5 (6)–(11) | replace by link | carried |
| B | § 5.9 Scenarios (1143–1178) | 438 | scenario walk | none | 05 § 6 | cut | cause 2 |
| B | § 5.10 Advantages, drawbacks (1179–1204) | 292 | drawback | U4 | 03 § 6.5 (14); 06 § 1.1 | replace by link | DU-30 |
| B | § 6 Lynkeus, joint table (1205–1235) | 648 | candidate description | U3 | 03 § 2.5; 05 § 2.8 | keep shortened | interim column only here; rows for removed fields stale |
| B | § 7, 7.1, 7.2 (1236–1270) | 1127 | measurement | none | 05 § 8 | cut | superseded twice |
| B | § 7.3 Tensions (1271–1288) | 390 | decision axis | U4 | 03 § 8 | replace by link | DU-31 |
| B | § 8 What would reverse (1289–1301) | 209 | decision axis | U1 U4 | 03 § 9; 05 § 9.2 | keep shortened | rows not confirmed in 03 § 9 |
| B | § 9 Synergies (1302–1333) | 427 | decision axis | U4 | 03 § 3 | replace by link | DU-32 |
| B | § 10 A.7 review, point on C4 (1334–1363) | 367 | metatext | none | 05 § 8.3 (C4 point) | cut | self-report; DU-33 |
| B | § 11 Tentative (1364–1388) | 277 | metatext | U4 | 06 § 6 | replace by link | DU-34 |
| C | header (1–22) | 246 | metatext | none | 01 header | cut | marks repeated |
| C | § 1 P1–P8 (23–42) | 623 | method-trail | U4 U5 | nowhere | keep shortened | DU-4 |
| C | § 2, 2.1 Facts (43–79) | 400 | measurement | U4 | 05 § 1 | keep shortened | item 7 (terminology practice) only here; rest DU-6 |
| C | § 2.2 Choices (a)–(j) (80–186) | 1324 | shared base | U3 U4 | 05 § 2.2–2.5; 05 § 2.10; 03 § 4 (N2) | keep shortened | (a) and (h) only here; (b)–(g), (j) are DU-8…DU-23 |
| C | § 3, 3.1 Candidate A (187–204) | 156 | candidate description | U4 | 03 § 6.2 | keep shortened | axis value: domain inside the id |
| C | § 3.2 Vault form (205–246) | 618 | candidate description | U3 U4 | 03 § 6.2 (3)–(5) | keep shortened | `part_of` reasoning only here |
| C | § 3.3 Concrete notes (247–366) | 545 | worked example | none | 05 § 5.2 | cut | superseded; R1-F7 |
| C | § 3.4 Evolution (367–397) | 530 | measurement | U3 | 03 § 6.2 (6) | keep shortened | 'Split, worked' only here |
| C | § 3.5 S9 (398–441) | 547 | scenario walk | U4 | 05 § 2.6 | replace by link | `keeps`, `revalidated` removed |
| C | § 3.6 Agents (442–470) | 336 | candidate description | U4 | 05 § 3 | replace by link | DU-21 |
| C | § 3.7 Lynkeus (471–493) | 286 | candidate description | U3 | 05 § 2.8 | keep shortened | vocabulary checks only here |
| C | § 3.8 Migration (494–506) | 82 | candidate description | U3 | 05 § 2.10 | replace by link | DU-23 |
| C | § 3.9 Scenarios (507–530) | 269 | scenario walk | none | 05 § 6 | cut | cause 2 |
| C | § 3.10 Characteristics, goals, drawbacks (531–566) | 585 | drawback | U4 | 03 § 6.2 (14); 05 § 8 | replace by link | DU-29, DU-30 |
| C | § 4, 4.1 Candidate B (567–585) | 193 | candidate description | U4 | 03 § 3 (Y16, offered only) | keep shortened | no descendant candidate |
| C | § 4.2 Vault form (586–625) | 668 | candidate description | U3 U4 | nowhere | keep shortened | fact types, rule form, population check only here |
| C | § 4.3 Concrete notes (626–690) | 282 | worked example | U4 | nowhere | keep shortened | only worked fact-type and rule notes |
| C | § 4.4 Evolution, review note (691–724) | 248 | worked example | U3 U4 | 05 § 5.2 (Verdicts, by heading) | keep shortened | earliest worked review note |
| C | § 4.5 S9 (725–749) | 312 | scenario walk | U4 | 05 § 2.6 | replace by link | DU-15 |
| C | § 4.6–4.8 (750–789) | 414 | candidate description | U4 | 05 § 2.8; 05 § 2.10; 05 § 3 | replace by link | DU-20, DU-21, DU-23 |
| C | § 4.9 Scenarios (790–808) | 196 | scenario walk | none | 05 § 6 | cut | cause 2 |
| C | § 4.10 Characteristics, goals, drawbacks (809–844) | 519 | drawback | U4 | nowhere | keep shortened | drawbacks of a form with no descendant |
| C | § 5, 5.1 Candidate C (845–859) | 155 | candidate description | U4 | 03 § 6.4 | keep shortened | axis value: one kind, one home |
| C | § 5.2 Vault form (860–895) | 371 | candidate description | U4 | 03 § 6.4 (2)–(5) | replace by link | carried |
| C | § 5.3 Concrete notes (896–961) | 266 | worked example | none | 03 § 6.4 (12) (not re-read) | cut | DU-27 |
| C | § 5.4–5.8 (962–1051) | 904 | candidate description | U4 | 03 § 6.4 (6)–(11); 05 § 2.6 | replace by link | `in_question`, answer note removed |
| C | § 5.9 Scenarios (1052–1068) | 156 | scenario walk | none | 05 § 6 | cut | cause 2 |
| C | § 5.10 Characteristics, goals, drawbacks (1069–1103) | 513 | drawback | U4 | 03 § 6.4 (14); 06 § 1.1 | replace by link | DU-30 |
| C | § 6 Synergies (1104–1143) | 467 | decision axis | U4 | 03 § 3 | keep shortened | item 8 (domain to own vault) only here; rest DU-32 |
| C | § 7 Difference table (1144–1159) | 230 | decision axis | U4 | 03 § 1 (partly) | keep | ontology-formality axis is not in 03 § 1 |
| C | § 8 Stepping stones (1160–1177) | 229 | method-trail | U4 U5 | nowhere | keep | only record of five rejected ideas |
| C | § 9 FPF applied, flip conditions (1178–1217) | 481 | method-trail | U4 | 03 § 9 (flips) | keep shortened | pattern-to-construct mappings only here |
| C | § 10 A.7 review (1218–1237) | 239 | metatext | none | nowhere | cut | self-report |
| C | § 11 Tentative, remark on G6 (1238–1258) | 263 | metatext | U4 | 06 § 6; 05 § 8.3 | replace by link | DU-33, DU-34 |
| D | header (1–41) | 461 | metatext | none | 01 header | cut | marks repeated |
| D | § 1 P1–P8, incompatible pairs (42–85) | 758 | method-trail | U4 U5 | nowhere | keep shortened | P4, P7, P8 and the pairs only here |
| D | § 2, 2.1 What a consumer loads (86–121) | 381 | shared base | U3 | 05 § 2.7; 05 § 2.10 (M4) | keep shortened | brief line, view sizes, `se_output` field not found in 05 |
| D | § 2.2 Kinds (122–153) | 604 | shared base | U3 U4 | 05 § 2.5 | keep shortened | 'replaces today' and D-007 columns only here |
| D | § 2.3, 2.4 (154–179) | 308 | shared base | U3 | 05 § 2.4 | replace by link | DU-11, DU-12 |
| D | § 2.5 Run conventions (180–198) | 195 | shared base | U1 U3 | nowhere (06 § 5 В6 asks its vault question) | keep | only run protocol of the run |
| D | § 2.6 Form lives in the vault (199–209) | 110 | shared base | U3 | 05 § 2.7 | replace by link | DU-22 |
| D | § 2.7 Revalidation mechanism (210–279) | 924 | shared base | U3 U4 | 05 § 2.6 | keep shortened | change-set rule and `show` banner unconfirmed in 05; record home stale |
| D | § 2.8, § 3, 3.0 (280–301) | 181 | shared base | U4 | 05 § 2.10 (M0); 03 § 1 | replace by link | DU-24; parity questions absorbed |
| D | § 4, 4.1 Candidate D1 (302–332) | 352 | candidate description | U4 | 03 § 5; 05 § 3 | keep shortened | axis value: main session holds the judgement |
| D | § 4.2 Vault-form side (333–401) | 917 | candidate description | U4 | 03 § 6.1 (2)–(5) | replace by link | id in `aliases`, mirror fields removed |
| D | § 4.3 Agent side (402–458) | 984 | candidate description | U3 | 05 § 3 (role tables not confirmed) | keep | fullest role, kind-by-author and hand-off tables |
| D | § 4.4 Lynkeus (459–482) | 334 | candidate description | U3 | 05 § 2.8 | replace by link | DU-20 |
| D | § 4.5 Files and order (483–499) | 392 | candidate description | U3 | 05 § 2.10 (steps, not files) | keep | only file-by-file list |
| D | § 4.6 Worked example (500–625) | 760 | worked example | U3 U5 | nowhere | keep shortened | only run-level trace; note bodies are DU-27 |
| D | § 4.7 Lean trace (626–648) | 240 | scenario walk | U3 | nowhere | keep shortened | only lean walk |
| D | § 4.8 Scenarios (649–714) | 835 | scenario walk | none | 05 § 6 | cut | cause 2 |
| D | § 4.9 Strengths, costs (715–734) | 260 | drawback | U4 | 06 § 1.2 | replace by link | DU-30 |
| D | § 4.10 Characteristics, goals (735–758) | 344 | measurement | none | 05 § 8 | cut | superseded twice |
| D | § 5, 5.1 Candidate D2 (759–783) | 254 | candidate description | U4 | 03 § 5; 05 § 3 | keep shortened | axis value: a product agent holds the judgement |
| D | § 5.2 Vault-form side (784–814) | 398 | candidate description | U4 | 03 § 4 (N5, fallback only) | keep shortened | draft block, `origin`, `author_role` only here |
| D | § 5.3 Agent side (815–852) | 619 | candidate description | U3 U4 | 05 § 3 | keep shortened | steward, main-thread mode, two-round rule only here |
| D | § 5.4 Lynkeus (853–868) | 175 | candidate description | U3 | 05 § 2.8 | replace by link | DU-20 |
| D | § 5.5 Files and order (869–882) | 94 | candidate description | U3 | nowhere | keep | difference list against § 4.5 |
| D | § 5.6 Worked example (883–1000) | 628 | worked example | none | D § 4.6 | cut | prose declared the same (D:998) |
| D | § 5.7 Lean trace (1001–1012) | 145 | scenario walk | U3 | nowhere | keep shortened | only lean walk of this arrangement |
| D | § 5.8 Scenarios (1013–1049) | 390 | scenario walk | none | 05 § 6 | cut | cause 2 |
| D | § 5.9 Strengths, costs (1050–1069) | 231 | drawback | U3 U4 | 06 § 1.2 | keep shortened | arrangement taken as default downstream |
| D | § 5.10 Characteristics, goals (1070–1093) | 315 | measurement | none | 05 § 8 | cut | superseded twice |
| D | § 6, 6.1 Candidate D3 (1094–1120) | 293 | candidate description | U4 | 03 § 5; 05 § 3 | keep shortened | axis value: one analyst, domain first |
| D | § 6.2 Vault-form side (1121–1155) | 433 | candidate description | U4 | 03 § 6.4 (2)–(5) | replace by link | D-005 doubt closed in 03 § 1 |
| D | § 6.3 Agent side (1156–1190) | 498 | candidate description | U3 U4 | 05 § 3 | keep shortened | `statement_checker`, domain sweep only here |
| D | § 6.4 Lynkeus (1191–1205) | 157 | candidate description | U3 | 05 § 2.8 | replace by link | DU-20 |
| D | § 6.5 Files and order (1206–1219) | 94 | candidate description | U3 | nowhere | keep | difference list against § 4.5 |
| D | § 6.6 Worked example (1220–1326) | 581 | worked example | none | D § 4.6 | cut | DU-27 |
| D | § 6.7 Lean trace (1327–1336) | 100 | scenario walk | U3 | nowhere | keep shortened | only lean walk of this arrangement |
| D | § 6.8 Scenarios (1337–1371) | 364 | scenario walk | none | 05 § 6 | cut | cause 2 |
| D | § 6.9 Strengths, costs (1372–1389) | 197 | drawback | U4 | 06 § 1.2 | keep shortened | rejection grounds for the arrangement |
| D | § 6.10 Characteristics, goals (1390–1413) | 326 | measurement | none | 05 § 8 | cut | superseded twice |
| D | § 7 Side by side, flip observations (1414–1460) | 682 | decision axis | U1 U4 | 05 § 3; 05 § 9.2 | keep shortened | seven tests not confirmed in 05 |
| D | § 8 Synergies (1461–1516) | 654 | decision axis | U4 | 03 § 3; 03 § 5 | replace by link | DU-32 |
| D | § 9 Remark on the goals (1517–1524) | 86 | measurement | U4 | 05 § 8.3 | replace by link | DU-33 |
| D | § 10 A.7 review (1525–1552) | 339 | metatext | none | nowhere | cut | self-report |
| D | § 11 Tentative (1553–1574) | 242 | metatext | U4 | 06 § 6 | replace by link | DU-34 |
| 03 | header, tags, FPF (1–47) | 543 | metatext | U2 U4 | 05 header | keep shortened | tag legend needed; rest is trail |
| 03 | § 1 Decision points X1–X15 (48–72) | 1011 | decision axis | U1 U4 | nowhere | keep | only axis map over all twelve candidates |
| 03 | § 1 Facts settled where planners disagreed (73–87) | 136 | measurement | U4 | 05 § 1 | replace by link | D-006 fact corrected by E7 |
| 03 | § 2, 2.1 B1–B6 (88–103) | 569 | shared base | U3 | 05 § 2.4; 05 § 2.5 | replace by link | cause 3, 4 |
| 03 | § 2.2 B7–B11 (104–113) | 544 | shared base | U3 | 05 § 2.2; 05 § 2.5; 05 § 2.6 | replace by link | B8 clause, pin outcome, 'extends' wrong |
| 03 | § 2.3 B12–B18 (114–125) | 445 | shared base | U3 | 05 § 2.7; 05 § 3 | replace by link | curator role superseded |
| 03 | § 2.4 Migration skeleton (126–141) | 260 | shared base | U3 | 05 § 2.10 | replace by link | cause 4 |
| 03 | § 2.5 Lynkeus (142–161) | 310 | shared base | U3 | 05 § 2.8 | replace by link | cause 4 |
| 03 | § 3 Synergies Y1–Y16 (162–185) | 1320 | decision axis | U4 | 05 § 11.1 (Y3, Y4 disposed) | keep shortened | 'closes' column only here; Y3, Y4, Y8 withdrawn |
| 03 | § 4 Combinations that do not work N1–N12 (186–204) | 679 | decision axis | U4 | nowhere | keep | only record of failed combinations; N2 basis changed by E1 |
| 03 | § 5 Frame; § 6 heading (205–246) | 634 | method-trail | U4 U5 | 05 § 3 (arrangement split) | keep shortened | 14-part order is the cause-3 template; fixture defined here |
| 03 | § 6.1 KN: head, lineage, 'holds together' (247–261) | 162 | candidate description | U4 | nowhere | keep | only map from the twelve planner tags to this form |
| 03 | § 6.1 KN (1)–(11) (262–364) | 1422 | candidate description | U4 | 05 § 5.1 | replace by link | reduced form supersedes; DU-13…DU-23 |
| 03 | § 6.1 KN (12) Worked notes (365–473) | 513 | worked example | none | 05 § 5.1 (rewritten notes) | cut | code blocks not re-read |
| 03 | § 6.1 KN (13) Scenarios (474–493) | 240 | scenario walk | none | 05 § 6 | cut | causes 2, 3 |
| 03 | § 6.1 KN (14) Assessment (494–509) | 192 | drawback | U4 | 05 § 7; 06 § 1.1 | keep shortened | source for A3, BW, D1 drawbacks |
| 03 | § 6.2 NE: head, lineage, 'holds together' (510–529) | 243 | candidate description | U4 | nowhere | keep | only map from the twelve planner tags to this form |
| 03 | § 6.2 NE (1)–(11) (530–656) | 1817 | candidate description | U4 | 05 § 5.2 | replace by link | reduced form supersedes; DU-13…DU-23 |
| 03 | § 6.2 NE (12) Worked notes (657–779) | 526 | worked example | none | 05 § 5.2 (rewritten notes) | cut | code blocks not re-read |
| 03 | § 6.2 NE (13) Scenarios (780–807) | 301 | scenario walk | none | 05 § 6 | cut | causes 2, 3 |
| 03 | § 6.2 NE (14) Assessment (808–825) | 236 | drawback | U4 | 05 § 7; 06 § 1.1 | keep shortened | source for A1, BA, CA drawbacks |
| 03 | § 6.3 IS: head, lineage, 'holds together' (826–844) | 215 | candidate description | U4 | nowhere | keep | only map from the twelve planner tags to this form |
| 03 | § 6.3 IS (1)–(11) (845–952) | 1601 | candidate description | U4 | 05 § 5.3 | replace by link | reduced form supersedes; DU-13…DU-23 |
| 03 | § 6.3 IS (12) Worked notes (953–1067) | 515 | worked example | none | 05 § 5.3 (rewritten notes) | cut | code blocks not re-read |
| 03 | § 6.3 IS (13) Scenarios (1068–1090) | 247 | scenario walk | none | 05 § 6 | cut | causes 2, 3 |
| 03 | § 6.3 IS (14) Assessment (1091–1108) | 225 | drawback | U4 | 05 § 7; 06 § 1.1 | keep shortened | source for A2 drawbacks; rejection grounds |
| 03 | § 6.4 DF: head, lineage, 'holds together' (1109–1126) | 195 | candidate description | U4 | nowhere | keep | only map from the twelve planner tags to this form |
| 03 | § 6.4 DF (1)–(11) (1127–1221) | 1236 | candidate description | U4 | 05 § 5.4 | replace by link | reduced form supersedes; DU-13…DU-23 |
| 03 | § 6.4 DF (12) Worked notes (1222–1328) | 433 | worked example | none | 05 § 5.4 (rewritten notes) | cut | code blocks not re-read |
| 03 | § 6.4 DF (13) Scenarios (1329–1350) | 245 | scenario walk | none | 05 § 6 | cut | causes 2, 3 |
| 03 | § 6.4 DF (14) Assessment (1351–1368) | 219 | drawback | U4 | 05 § 7; 06 § 1.1 | keep shortened | source for CC, D3 drawbacks; 'kept D-043' wrong |
| 03 | § 6.5 CP: head, lineage, 'holds together' (1369–1382) | 154 | candidate description | U4 | nowhere | keep | only map from the twelve planner tags to this form |
| 03 | § 6.5 CP (1)–(11) (1383–1457) | 868 | candidate description | U4 | 05 § 5.5 | replace by link | reduced form supersedes; DU-13…DU-23 |
| 03 | § 6.5 CP (12) Worked notes (1458–1534) | 388 | worked example | none | 05 § 5.5 (rewritten notes) | cut | code blocks not re-read |
| 03 | § 6.5 CP (13) Scenarios (1535–1554) | 216 | scenario walk | none | 05 § 6 | cut | causes 2, 3 |
| 03 | § 6.5 CP (14) Assessment (1555–1570) | 181 | drawback | U4 | 05 § 7; 06 § 1.1 | keep shortened | source for BP drawbacks; rejection grounds |
| 03 | § 7 Comparison C1–C13 (1571–1597) | 1309 | measurement | none | 05 § 8.1; 05 § 8.2; 06 § 3 | cut | superseded; one closing claim contradicted |
| 03 | § 8 Buys and pays against KN (1598–1614) | 338 | decision axis | U4 | 05 § 7; 05 § 8 | replace by link | superseded by K0 as reference row |
| 03 | § 9 Flips F1–F14 (1615–1638) | 699 | decision axis | U1 U4 | 05 § 9.2 | keep shortened | one-for-one carry not confirmed |
| 03 | § 10 Questions Q1–Q9 (1639–1656) | 426 | decision axis | U1 | 05 § 9.3; 06 § 5 | replace by link | superseded by В1–В6 |
| 03 | § 11 A.7 review (1657–1671) | 345 | metatext | none | nowhere | cut | self-report |
| 03 | § 12 Tentative (1672–1697) | 240 | metatext | U4 | 05 § 12; 06 § 6 | replace by link | composition choices listed in table 3 |

## 2. Duplicate clusters

| id | Stated in | Cause | Single home, and why |
|---|---|---|---|
| DU-1 | marks, words, path shorthand: 01 header, § 0; A header; B header; C header; D header; 03 header; 05 header | 1, 4 | 01 header and § 0: first and most complete; later files add only their own tags |
| DU-2 | owner ruling retold: 00 § 7; A § 0; B § 0.1, § 0.4; C header; D § 2.7; 03 header; 05 § 2.1; 06 § 2.0 | 1, 6 | 00 § 7 for the words; 05 § 2.1 for the one reading |
| DU-3 | withdrawn in-place (mutable) candidate: A § 0, § 1; B § 0.4; C header, § 8; D § 6.2 | 1 | C § 8: the only place that says what it would buy and cost |
| DU-4 | problem formulations: A § 1; B § 1; C § 1; D § 1 | 1 | none complete; overlap is five formulations (kinds, item identity, resolver, unit, where mutation sits); the non-overlapping ones are in table 3 |
| DU-5 | "FPF patterns applied": 01 header; A § 1; B § 0.3; C § 9; D header; 03 header; 05 header | 1 | none needed per file; C § 9 holds the only pattern-to-construct mappings |
| DU-6 | facts about kadmos and devbox-setup, re-read by each planner: 01 § 2.1; A § 2–§ 3; B § 0.1; C § 2.1; D § 2, § 4; 03 § 1 (facts settled) | 1, 5 | 05 § 1 (E1–E18): checked by the review, corrects the earlier statements |
| DU-7 | goals, causes and unknowns retold: 01 § 1.5 in A § 1, C § 1, 03 § 5; 00 § 3 in README | 1, 6 | 01, by number |
| DU-8 | requirement, decision, standard boundary; `external-feature-requirement` untouched: A § 2.1; B § 2.2, § 2.6; C § 2.2 (g); D § 2.2; 03 § 2.1 (B4); 05 § 2.5 | 1, 3, 4 | 05 § 2.5 |
| DU-9 | Obsidian handling of `.` and `~` in a basename unverified, one test proposed: A § 3.9, § 9; B § 4.10, § 11; C § 2.2 (b), § 11; D § 4.9, § 11; 03 § 9, each § 6.x; 06 § 6 | 1, 3 | 06 § 6; the question is narrowed by 05 § 2.3 |
| DU-10 | smallest set of kinds, list of kinds not added: A § 2.1; B § 2.5; D § 2.2; 03 § 2.1 (B5); 05 § 2.5 | 1, 3, 4 | 05 § 2.5 |
| DU-11 | prose-link rule: A § 2.2; B § 2.1; C § 2.2 (c); D § 2.4; 03 § 2.1 (B1); 05 § 2.4; 06 § 2.0 | 1, 3, 4, 6 | 05 § 2.4 for the rule; B § 2.1 for the parts 05 does not carry |
| DU-12 | requirement note shape, acceptance written once, block ids: A § 3.3; B § 2.1; C § 3.2; D § 2.3; 03 § 2.1 (B2); 05 § 2.4 | 1, 3, 4 | 05 § 2.4 item 5 |
| DU-13 | statement kinds and record kinds: B § 2.2; C § 2.2 (e); D § 2.7; 03 § 2.1 (B3); 05 § 2.2 | 1, 3, 4 | 05 § 2.2 (permission and obligation separated) |
| DU-14 | `change` classes: A § 2.3; B § 3.2; C § 2.2 (d); D § 2.7; 03 § 2.2 (B7); 05 § 2.5; 06 § 2.0 | 1, 3, 4, 6 | 05 § 2.5; 06 § 2.0 repeats the list |
| DU-15 | S9 procedure: A § 3.7, § 4.7, § 5.7; B § 2.3, § 3.9, § 4.9, § 5.9; C § 3.5, § 4.5, § 5.5; D § 2.7, § 4.8, § 5.8, § 6.8; 03 § 2.2 (B9), part (7) and part (6) of each § 6.x; 05 § 2.6; 06 § 2.0 | 1, 2, 3, 4, 6 | 05 § 2.6; the walks differ only on the axis "S9 record and undecided state" (table 5) |
| DU-16 | repoint rule: A § 2.4; B § 2.3; C § 2.2 (f); D § 2.7; 03 § 2.2 (B8); 05 § 2.2 | 1, 3, 4 | 05 § 2.2: the only statement in kadmos's own idiom |
| DU-17 | reword shortcut: A § 3.7; B § 2.3; C § 2.2 (f); D § 2.7; 03 § 2.2 (B10), § 10; 05 § 2.6; 06 § 5 (В5) | 1, 3, 4, 6 | 06 § 5 as the open question; 05 § 2.6 as the mechanism |
| DU-18 | display text kept on repoint, rename lag as a signal: A § 3.7; B § 2.3; C § 2.2 (f); D § 2.7; 03 § 2.2 (B11) | 1, 3 | 05 § 2.1 (strict reading) |
| DU-19 | code anchors are not notes, CAD-FR-32: A § 2.4; B § 2.3; C § 3.5; D § 2.7; 03 § 2.2 (B9), § 3 (Y10), § 1 (X14); 05 § 2.5 | 1, 3, 4 | 05 § 2.5 (`anchors`) with 05 § 1 (E5) |
| DU-20 | demands on Lynkeus per candidate: A § 3.6, § 4.6, § 5.6; B § 6; C § 3.7, § 4.7, § 5.7; D § 4.4, § 5.4, § 6.4; 03 § 2.5, part (9) of each § 6.x; 05 § 2.8 | 1, 3, 4 | 05 § 2.8; B § 6 is the only upstream form that states them once |
| DU-21 | agent arrangements, expert as challenger, modeller owns vocabulary, checker in vault mode: A § 2.5, § 3.5, § 4.5, § 5.5; B § 3.6, § 4.6, § 5.6; C § 3.6, § 4.6, § 5.6; D § 4.3, § 5.3, § 6.3; 03 § 2.3, § 5, part (10) of each § 6.x; 05 § 3; 06 § 1.2, § 2.0 | 1, 3, 4, 6 | 05 § 3 for the arrangements; D § 4.3 for the tables |
| DU-22 | one mechanics skill, deploy-test tie, write-time hook: A § 2.5; B § 2.4; C § 2.2 (j); D § 2.6; 03 § 2.3 (B13), § 3 (Y12); 05 § 2.7 | 1, 3, 4 | 05 § 2.7 |
| DU-23 | migration skeleton and bridge: A § 2.6, § 2.7; B § 3.8, § 4.7, § 5.7; C § 2.2 (j), § 3.8, § 4.8, § 5.8; D § 4.5, § 5.5, § 6.5; 03 § 2.4, § 2.3 (B18), part (11) of each § 6.x; 05 § 2.10 | 1, 3, 4 | 05 § 2.10 for steps; D § 4.5 for files |
| DU-24 | corrections that are not choices: 01 § 2.1, § 3 (G9); A § 2.5, § 2.7; B § 2.7; C § 2.2 (j); D § 2.8; 03 § 2.3 (B17); 05 § 2.10 (M0); 06 § 4 | 1, 3, 4, 6 | 05 § 2.10 (M0) |
| DU-25 | commands pass the vault: A § 2.5; C § 2.2 (j); D § 2.1; 03 § 2.3 (B15); 05 § 2.10 (M2) | 1, 3, 4 | 05 § 2.10 (M2) |
| DU-26 | closed list of concept relations, designation fields: A § 2.3; B § 3.2; C § 3.2; D § 4.2; 03 § 2.1 (B6); 05 § 2.5 | 1, 3, 4 | 05 § 2.5 |
| DU-27 | worked notes on one fixture per planner, differing only in identifier, and the baseline frontmatter block in each: A § 3.8, § 4.8, § 5.8; B § 3.3, § 4.3, § 5.3; C § 3.3, § 4.3, § 5.3; D § 4.6, § 5.6, § 6.6; 03 part (12) of each § 6.x; 05 § 5.1–5.5 | 1, 3, 4 | 05 § 5.x (rewritten against the repaired rules); upstream notes fail R1-F7 |
| DU-28 | evolution cost per change: A § 3.4, § 4.4, § 5.4; B § 3.4, § 4.4, § 5.4; C § 3.4; 03 part (6) of each § 6.x, § 7 | 1, 3 | 05 § 8.3 |
| DU-29 | rows against C1–C13 and G1–G10: A § 3.10, § 4.10, § 5.10; B § 7.1, § 7.2; C § 3.10, § 4.10, § 5.10; D § 4.10, § 5.10, § 6.10; 03 § 7; 05 § 8.1, § 8.2; 06 § 3 | 1, 3, 4, 6 | 06 § 3 for the three that stand; 05 § 8 for the rest |
| DU-30 | advantages, drawbacks, "fails if", tentative per candidate: A § 3.9, § 4.9, § 5.9; B § 3.10, § 4.10, § 5.10; C § 3.10, § 4.10, § 5.10; D § 4.9, § 5.9, § 6.9; 03 part (14) of each § 6.x | 1, 3 | 03 part (14) for forms with a descendant; the planner section for CB and for the three arrangements |
| DU-31 | direction taken on each tension: A § 6; B § 7.3; C § 3.10, § 4.10, § 5.10; 03 § 8 | 1, 3 | 03 § 8 |
| DU-32 | synergies: A § 7; B § 9; C § 6; D § 8; 03 § 3 | 3 | 03 § 3 |
| DU-33 | remark that C4 and G6 do not count repoints and judgements: A § 6; B § 10; C § 11; D § 9; 05 § 8.3 | 1 | 05 § 8.3 |
| DU-34 | not read, not tested, not done (Lynkeus source, descendants, Obsidian, a real `spec.md`): 01 § 9; A § 9; B § 11; C § 11; D § 11; 03 § 12; 05 § 12; 06 § 6; README | 1, 3, 4, 6 | 06 § 6 |
| DU-35 | A.7 self-reviews ("kadmos declares, does not check"; candidate described, not decided): 01 § 9; A § 8; B § 10; C § 10; D § 10; 03 § 11; 05 § 10; 06 § 7 | 1, 3, 4, 6 | none needed per file; the status line belongs to each file header once |
| DU-36 | what would flip a comparison: A § 6; B § 8; C § 9; D § 7; 03 § 9; 05 § 9.2; 06 § 4, § 6 | 1, 3, 4, 6 | 05 § 9.2; D § 7 keeps tests not confirmed there |
| DU-37 | S1–S8 walked per candidate: A § 3.7, § 4.7, § 5.7; B § 3.9, § 4.9, § 5.9; C § 3.9, § 4.9, § 5.9; D § 4.6–4.8, § 5.6–5.8, § 6.6–6.8; 03 part (13) of each § 6.x; 05 § 6 | 2, 3, 4 | 05 § 6: walked once; outcome depends on one axis per scenario (table 5, last column) |
| DU-38 | Git add/add conflict replaces a silent double mint: A § 3.2; B § 4.4; C § 2.2 (b); D § 4.4, § 4.8; 03 § 6.2 (9), § 4 (N10) | 1, 3 | 03 § 4 (N10) |
| DU-39 | "nothing is ranked, nothing is implemented": header of A, B, C, D, 03, 05 | 1, 4 | none; the file kind says it |

## 3. Unique content at risk

"Closest downstream" names where a reader would look and what is missing there. Rows marked (h) rest on a heading or a word search in `05`, not on a full read.

| id | Location | What (pointer, not content) | Use | Closest downstream, and the gap |
|---|---|---|---|---|
| UQ-1 | 00 § 2 | owner's statements in the owner's words | U1 U2 U4 | README and 05 § 2.1 hold readings and the ruling sentence only |
| UQ-2 | 00 § 7 | the ruling and the S9 case as given | U1 U2 U3 U4 | 05 § 2.1 quotes one sentence |
| UQ-3 | 00 § 4, § 5, § 6 | source list with line numbers; method set by the owner; rules given to agents | U2 U5 | nowhere |
| UQ-4 | 01 § 1.1–1.4 | the three systems, participants, chain from use | U2 U3 U4 | nowhere; cited by letter downstream |
| UQ-5 | 01 § 2.1, § 2.2 | causes K1–K16, KP with evidence, rival account and refuter; the counts behind K (wikilinks in parentheses, piped links, `PLANS_DIR` files) | U3 U4 U5 | 05 § 2.11 cites numbers only |
| UQ-6 | 01 § 1.5 | unknowns U2–U8 with what each blocks | U1 U4 | 05 § 2.9 settles part of U3 only |
| UQ-7 | 01 § 3 | S1–S8 definitions; "recognised when" check of each goal | U3 U4 | 05 § 6, § 8.2 use them by number |
| UQ-8 | 01 § 4 | non-goals; protected decisions with the condition under which each may be touched | U3 U4 | nowhere as a table |
| UQ-9 | 01 § 5, § 6 | T1–T13; C1–C13 definitions | U4 | used by number in 03 § 7–8, 05 § 8, 06 § 3 |
| UQ-10 | 01 § 8 | O1–O12 with defaults | U1 U4 | 06 § 5 has В1–В6; no table says which O became which В or was closed |
| UQ-11 | 01 § 7 | the assignment text given to planners | U5 | nowhere; it is the evidence for causes 1 and 2 |
| UQ-12 | A § 1 (lines 67–77) | what FPF's own identifiers show | U1 U4 | 03 § 3 (Y2) keeps a remark |
| UQ-13 | A § 4.2 | provisional handle and two-phase mint; `handle` field | U4 | 03 § 6.3 (2) partly; 05 § 5.3 (h) |
| UQ-14 | A § 7 item 6 | mixed form: item roots only for long-lived kinds | U1 U4 | nowhere; never worked |
| UQ-15 | A § 2.5 | compatibility projection (generated `domain_model.md`) as the bridge | U4 | 03 § 2.3 and 05 § 2.10 took `vocab --legacy` without recording the alternative |
| UQ-16 | A § 6 | remark that C8 does not count notes per item | U4 U5 | nowhere |
| UQ-17 | B § 0.2 | measurement table of link positions and its method | U4 | 03 § 2.1 (B1) keeps two percentages; 05 none (h) |
| UQ-18 | B § 2.1 | unit and split test, length bounds, sentence forms, marked terms, L5–L8, F, table of checkable against judged rules | U3 | 05 § 2.4 has five rules; 03 § 2.1 leaves sentence form "to the standard" |
| UQ-19 | B § 2.8 | entering a multi-domain specification without an index; what a session loads | U3 | nowhere (h) |
| UQ-20 | B § 3.3, § 4.3, § 5.3 | trailing-style counter-example beside the woven one | U3 U5 | nowhere (h) |
| UQ-21 | B § 6 | interim column: what a script does until Lynkeus can | U3 | 05 § 2.7, § 2.8 (h) |
| UQ-22 | B § 1 | F3 (two readers) and F6 | U4 U5 | nowhere |
| UQ-23 | B § 8 | reversal rows not present in 03 § 9 | U1 U4 | 03 § 9, 05 § 9.2: carry not confirmed row by row |
| UQ-24 | B § 5.1–5.4; 03 § 6.5 | passage form: anchor rules, `replaced` list, computed class, size bound | U4 | 05 § 5.5 is a reduced form; 06 § 1.1 rejects it |
| UQ-25 | C § 2.2 (a) | meaning in the body, words in frontmatter, with its terminology argument | U4 | 03 § 4 (N2) records the refusal; 05 § 2.1 changes its basis |
| UQ-26 | C § 2.2 (h) | ontology budget per feature: `meta_kind`, competency questions, what is not affordable | U3 U4 | nowhere; `meta_kind` absent from 05 |
| UQ-27 | C § 2.1 item 7 | terminology practice read for the design | U4 | nowhere |
| UQ-28 | C § 3.2 | reasoning for `part_of` and the relation list | U4 | 05 § 2.5 states the list only |
| UQ-29 | C § 4.1–4.4, § 4.10 | controlled-language form: fact-type kind, rule sentence form, population check, "second use" threshold, `job` values, its drawbacks | U1 U4 | 03 § 3 (Y16) "offered, not counted"; absent from 05 and 06 |
| UQ-30 | C § 4.4 | worked review note | U3 U4 | 05 § 5.2 "Verdicts" (h) |
| UQ-31 | C § 3.4 | "Split, worked" | U3 | nowhere (h) |
| UQ-32 | C § 3.7 | vocabulary checks (five) | U3 | not in 03 § 2.5; not found in 05 |
| UQ-33 | C § 8 | five stepping stones with what each buys and costs | U4 U5 | nowhere |
| UQ-34 | C § 6 item 8 | a domain graduating to its own vault | U4 | nowhere |
| UQ-35 | C § 7 | ontology-formality axis across the three | U4 | not in 03 § 1 |
| UQ-36 | C § 9 | which FPF pattern produced which construct | U4 U5 | nowhere |
| UQ-37 | D § 1 | P4, P7, P8; the incompatible pairs | U4 U5 | nowhere |
| UQ-38 | D § 2.1 | brief line, vocabulary view and its size, `se_output` concept field | U3 | 05 § 2.7, § 2.10 name `--legacy` only (h) |
| UQ-39 | D § 2.2 | per kind: what it replaces today, D-007 cases, `category` list | U3 U4 | 05 § 2.5 has the kinds without these columns |
| UQ-40 | D § 2.5 | run conventions: `step` values, `run` field, work-machine vault | U1 U3 | nowhere; 06 § 5 (В6) asks the vault question without it |
| UQ-41 | D § 2.7 | one judgement per dependent; one change-set rule; `show` banner | U3 | 05 § 2.6 (h) |
| UQ-42 | D § 4.3 | role table, kind-by-author table, hand-off table; script subcommands and hooks | U3 | 05 § 3, § 2.7: tables not confirmed; 04-1 F14 lists omissions in the kind-by-author table |
| UQ-43 | D § 4.5, § 5.5, § 6.5 | file-by-file migration list and the two difference lists | U3 | 05 § 2.10 has steps, not files |
| UQ-44 | D § 4.6 | run-level trace from the owner's sentence to commits | U3 U5 | nowhere |
| UQ-45 | D § 4.7, § 5.7, § 6.7 | lean-profile traces | U3 | 05 § 3 (h) |
| UQ-46 | D § 5.2, § 5.3 | steward landing, draft block, main-thread mode, two-round rule | U3 U4 | 03 § 4 (N5) as a fallback; 06 § 2.0 keeps the placeholder only |
| UQ-47 | D § 6.3 | `statement_checker`, domain sweep, per-domain counters | U4 | 05 mentions the checker once |
| UQ-48 | D § 7 | seven flip observations with tests | U1 U4 | 05 § 9.2: carry not confirmed |
| UQ-49 | D § 2.1, § 4.3 | token and size estimates | U3 U4 | absent from 05 and 06 (word search) |
| UQ-50 | 03 § 1 (X1–X15) | each of the twelve candidates placed on each axis | U1 U4 | nowhere |
| UQ-51 | 03 § 4 | N1–N12 | U4 | nowhere; 05 § 11 disposes review findings, not these |
| UQ-52 | 03 § 3 | Y1–Y16 with what each closes | U4 | 05 drops the numbering |
| UQ-53 | 03 § 6.x heads | lineage of KN, NE, IS, DF, CP from the twelve; "holds together because" | U4 | nowhere |
| UQ-54 | 03 § 5 | the common fixture; the claim that the arrangement is independent of the form | U4 U5 | 05 § 3 for the claim |
| UQ-55 | 03 § 12 | composition choices that are the synthesiser's own | U4 | 05 § 12 (h) |
| UQ-56 | 03 § 9 | F1–F14 with cheapest tests | U1 U4 | 05 § 9.2: carry not confirmed |

## 4. Stale or superseded statements

| Location | What is wrong | Corrected by |
|---|---|---|
| 00 § 3 point 3 | reads the mutation question as open and allows a bounded extension | 00 § 7 |
| 01 § 1.5 (U5); § 8 (O1); § 4 (rows conditional on the D-033 reading); § 3 (G6 clause); § 5 (T4); § 7 item 8; § 9 | treat the reading of the owner's mutation statement as undecided | 00 § 7 |
| 01 header (authority line) | allows proposing revisions of D-064 or D-003 | 00 § 7; 05 § 2.2 |
| 01 § 4 (D-006 row) | scopes D-006 to identifiers in general | 05 § 1 (E7); 05 § 2.3 |
| 01 § 2.1 (K6) | landed bodies are never retargeted | 00 § 7; 05 § 2.2 |
| 01 § 1.5 (U3) | descendants' use is wholly unknown | 05 § 1 (E11); 05 § 2.9 |
| 01 § 3 | scenario list ends at S8 | 00 § 7 (S9) |
| A § 2.4, § 2.6; B § 2.3, § 3.5; C § 2.1, § 2.2 (f); D § 2.7, § 4.2; 03 § 2.2 (B8), part (8) of each § 6.x | the repoint "extends" or "supersedes" D-062 | 04-1 R1-F2; 05 § 2.2 |
| B § 2.3; 03 § 2.2 (B8) | a bare link gains display text on repoint | 04-1 R1-F9; 05 § 2.1 |
| B § 2.3; C § 3.5; 03 § 2.2 (B9), § 1 (X9), part (7) of each § 6.x | "pin" outcome: a live note left resting on a buried one | 04-1 R1-F4; 05 § 1 (E15); 05 header item 4 |
| B § 2.2; C § 2.2 (e); D § 2.7; 03 § 2.1 (B3) | statement and record kinds as a per-kind permission | 04-1 R1-F5; 05 § 2.2 |
| A § 3.7, § 5.7 (`status: in-question`, `revalidated`); B § 2.3, § 4.2 (`confirmed_under`, `pinned_to`, `code_follows`); C § 3.5 (`revalidated`, `keeps`, `anchors_kept`), § 5.5 (`in_question`); 03 § 6.1, § 6.2, § 6.5 | fields written into landed frontmatter after landing | 05 § 2.1 (classes A, T empty); 06 § 2.0 |
| A § 4.4; C § 2.2 (a), § 3.4, § 4.4, § 5.4; 03 § 10 (Q3) | a rename as an edit of designation fields in a landed note | 05 § 2.1; question kept as 05 § 9.3 (Q-A) |
| A § 4.1 (`stated_by`, `as_of`); 03 § 6.3 | item root points at the current statement | 05 § 1 (E16); 06 § 1.1 |
| D § 4.2, § 6.2; 03 § 3 (Y3), part (4) of § 6.4, § 6.5 | derived mirror relation fields | 04-1 R1-F11; 05 § 2.4 (dependency positions) |
| A § 3.2; C § 2.2 (b); D § 4.2; 03 § 1 (facts settled), § 6.2 (8) | a composite identifier in `aliases` is inside D-006 | 04-1 R1-F1; 05 § 2.3 |
| B § 4.2; 03 § 3 (Y4) | labels after the identifier in `aliases` | 04-1 R1-F10; 05 § 2.3 |
| A § 3.2, § 4.2; B § 4.2, § 5.2; C § 2.2 (b); 03 § 3 (Y2), § 6.2–6.5 (2) | `~n`, `.rN`, `.n` spellings | 05 § 2.3; 06 § 2.0 "Три написания составного идентификатора" |
| B § 3.2; 03 § 6.1 | `lineage` field | 05 header item 5; 05 § 11.1 (R1-KN-2) |
| D § 5.2 | `origin` field as carrier of the item | no reader named: 05 § 2.4; fate in 05 not confirmed |
| A § 4.5; C § 5.4; 03 § 3 (Y6), § 6.4 (7) | an "answer note" as a kind | 04-1 R1-F8; 05 § 1 (E10) |
| A § 3.8, § 4.8, § 5.8; B § 3.3, § 4.3, § 5.3; C § 3.3, § 4.3, § 5.3; D § 4.6, § 5.6, § 6.6; 03 part (12) of each § 6.x | worked bodies state another note's status | 04-1 R1-F7; 05 § 2.4 item 3 |
| A § 2.5; B § 3.6; C § 3.6; 03 § 2.3, § 3 (Y8) | `consistency_checker` in a vault mode as curator | 05 § 1 (E18); 06 § 2.0 |
| A § 2.3; B § 3.2; C § 2.2 (d); D § 2.7; 03 § 2.2 (B7) | `change` list without `correction`; `formal: checked` | 04-1 R1-F13; 05 § 2.5 |
| B § 2.3; D § 2.7; 03 § 2.2 (B9) | "found" covers superseded targets only | 04-1 R1-F6; 05 § 1 (E10) |
| D § 2.2, § 2.7 | the revalidation record is a working record outside the vault with no home | 05 § 1 (E13); 06 § 1.3 |
| D § 4.3 | kind-by-author table complete | 04-1 R1-F14 |
| A § 2.1; C § 2.2 (g) | the declared `term` kind is retired or its descriptor dropped | 05 § 2.5; 06 § 5 (name still open) |
| C § 2.2 (b); B § 0.1 | D-006 not read, or inferred | 05 § 1 (E7) |
| D § 6.2 | D-005's status in doubt | 03 § 1 (facts settled) |
| C § 5.2; 03 § 6.4 | roadmap items "not read" | 05 § 1 (E12) |
| 03 § 6.4 (8) | DF keeps D-043 and D-056 | 05 § 1 (E14); 06 § 1.1 |
| 03 § 7 (closing claim) | no candidate breaks a decision silently | 04-1 R1-F1, R1-F2; 06 § 1.1 |
| 03 § 5 | the three first answers cannot be merged | 06 § 0 |
| 03 § 10 | Q1–Q9 as the questions for the owner | 05 § 9.3; 06 § 5 |
| 03 § 2.5; B § 6; part (9) of each 03 § 6.x | Lynkeus demands for fields since removed | 05 § 2.8 |
| every candidate section in A, B, C, D, 03 | present tense for what a script, Lynkeus or an agent "does" | status is candidate: 03 § 11 says it once; 06 § 1 gives the verdicts |

## 5. Decision axes actually present

"Outcome of" names the scenario whose walk depends on the axis.

| Axis | Values | Best statement of each value | Axis stated at | Outcome of |
|---|---|---|---|---|
| referent of a reference | edition · item root · numbered note · anchored paragraph | A § 3.1 · A § 4.1 · A § 5.1 · B § 5.1 | 03 § 1 | S2, S7 |
| identifier and file name | counter handle with slug · composite id equal to basename · id resolved by rule to a path | B § 3.2 · B § 4.1 · 03 § 6.4 (2) | 03 § 1 | S5 |
| which kinds keep a counter | all · records only · none | 03 § 6.1 (2) · 03 § 6.2 (2) · 03 § 6.4 (2) | 03 § 1 | S5 |
| carrier of the identifier | first alias · `handle` field · basename only · `spec_id` field | D § 4.2 · A § 4.2 · B § 4.2 · 05 § 2.3 | 05 § 2.3 | — |
| edition spelling | `~n` · `.rN` · `.n` · `_n` | A § 3.2 · B § 5.2 · 03 § 6.4 (2) · 05 § 2.3 | 06 § 2.0 | — |
| carrier of the domain | `bounded_context` field · stem of the id · folder | 03 § 6.1 (1) · C § 3.1 · 03 § 6.4 (1) | 03 § 1 | S3 |
| unit per note | one demand · one statement of any kind · passage of several | B § 2.1 · C § 5.1 · B § 5.1 | 03 § 1 | S1 |
| where a typed relation lives | prose link only · declared field · derived mirror | B § 3.1 · C § 4.2 · D § 4.2 | 03 § 1 | S2 |
| number of kinds; goal and mapping as kinds | few · per job · one | 03 § 6.1 (3) · 03 § 6.3 (3) · C § 5.2 | 03 § 1 | S1 |
| ontology formality | entry cards · fact types and rules · none beyond terms | C § 3.2 · C § 4.2 · C § 5.2 | C § 7 | S3 |
| rename of a designation | successor note · edit of fields | 05 § 2.1 · C § 2.2 (a) | 03 § 1; 05 § 9.3 | S3 |
| S9 record and undecided state | verdict in successor's text · review note · open question with `blocks` · status on the dependent | A § 4.7 · C § 4.4 · 05 § 2.6 · A § 3.7 | 03 § 1 | S9 |
| reword shortcut | allowed · every dependent judged | B § 2.3 · D § 2.7 | 06 § 5 (В5) | S9 |
| code anchor on a buried note | stays valid · declared on the successor · follows the item | 05 § 1 (E5) · 05 § 2.5 · A § 4.1 | 03 § 1 | S4 |
| holder of the product judgement | main session with a skill · product agent · merged analyst | D § 4.1 · D § 5.1 · D § 6.1 | 03 § 5; 05 § 3 | S6 |
| who lands a note | its author · a steward | D § 4.3 · D § 5.3 | D § 7 | S5 |
| split of expert and modeller | both kept · merged | D § 4.3 · D § 6.3 | 03 § 1 | S6 |
| where mechanics live, write-time guard | one skill with script and hook · per-agent text | D § 2.6 · 01 § 2.1 (today's state) | 03 § 1 | S5 |
| curator of the vault | `consistency_checker` mode · new auditor role | 03 § 3 (Y8) · 06 § 2.0 | 03 § 1 | S7 |
| bridge for `domain_model.md` | generated projection · `vocab --legacy` · dual write | A § 2.5 · D § 2.1 · C § 2.2 (j) | 03 § 1 | S8 |
| sentence form of a demand | free prose with "met when" · marked modality · fixed rule sentence | B § 2.1 · B § 2.1 · C § 4.2 | 03 § 2.1 (B2) | S1 |
| run protocol | `step` values and change set per run · none | D § 2.5 · — | D § 1 (P8) | S6 |
| lean deployment set | per arrangement | D § 4.7 · D § 5.7 · D § 6.7 | D § 7 | S6 |

## 6. Totals

| file | keep | keep shortened | replace by link | cut | total |
|---|---|---|---|---|---|
| 00 | 1455 | 350 | 0 | 0 | 1805 |
| 01 | 4772 | 4017 | 0 | 0 | 8789 |
| A | 146 | 2510 | 5023 | 3744 | 11423 |
| B | 1483 | 2715 | 7238 | 4067 | 15503 |
| C | 459 | 6950 | 4327 | 1917 | 13653 |
| D | 1759 | 7436 | 3857 | 4583 | 17635 |
| 03 | 2659 | 4249 | 10212 | 5278 | 22398 |
| all | 12733 | 28227 | 30657 | 19589 | 91206 |
| share | 14 % | 31 % | 34 % | 21 % | 100 % |

| Not verified in this review | Effect on the tables |
|---|---|
| `05` read in full only for its header, § 1, § 2.1–2.5, § 2.10; the rest by headings and word search | pointers into 05 § 2.6–2.9, § 3, § 5–§ 12 name the section that should hold the content; rows marked (h) and "not confirmed" say where this matters |
| `04-1`, `04_review_2…` read by headings; finding numbers taken from 05 § 11 and 06 | table 4 cites the finding, not its text |
| fenced worked notes in 03 § 6.x part (12) not re-read | their verdict "cut" rests on 05 header item 10, not on a comparison |
| verdicts "keep shortened" do not say how much stays | totals for that class are words of the whole section, an upper bound |
| whether 05 § 9.2 carries every row of 03 § 9, B § 8, D § 7 | UQ-23, UQ-48, UQ-56 stay at risk until compared |

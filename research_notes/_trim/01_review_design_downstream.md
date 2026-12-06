# Review of the downstream design layer (trim run, step 1)

| Key | Meaning |
|---|---|
| R1 / R2 / 05 / 06 / RM | `Kadmos spec design/04_review_1_distinctions_and_facts.md` / `04_review_2_strategy_and_quality.md` / `05_revised_candidates.md` / `06_acceptance.md` / `research_notes/README.md` |
| words | whitespace-separated tokens; a bare `##` heading is counted with its first subsection; in 06 headings and rules between the listed paragraphs are not counted (62 words) |
| uses | U1–U5 of `00_trim_brief.md`; "none" = the content has a home elsewhere or no receiving use |
| verdict | keep = stays whole here · keep shortened = stays here without the parts named in "reason" · replace by link = the place keeps a pointer to the home · cut = nothing stays (Git commit `6800482` keeps the text) |
| 06, protected | rows 06:1–137 are already read by the owner; any edit above line 137 moves the line number recorded in RM:13 and in the trim brief (the paragraph title «Три написания составного идентификатора» survives edits). Every 06 verdict other than "keep" concerns text below line 137 |
| E.23 | made every repeated statement a located defect: table 2 ties each cluster to the prompt cause that produced it |
| STR.18 | made the unit of judgement the receiving use, and separated spent findings from those that still bind a choice (table 3) |
| A.7 | separated verdict / reviser's finding / preference / owner statement / orchestrator's reading / unverified, which produced table 5 |
| Status of this file | a reviewer's map and proposals; no verdict here is a decision, and no target structure is proposed |

## 1. Section map

| file | section (lines) | words | kind | uses | also stated in | verdict | reason |
|---|---|---|---|---|---|---|---|
| R1 | preamble: object, marks, severity, "FPF A.7 as applied" (1–26) | 240 | metatext + method-trail | U4 (legend), U5 | R2 preamble; 05 Marks; 06 Пометки | keep shortened | legend and severity scale needed to read § 1; A.7 trail serves U5 only |
| R1 | § 1 Facts E1–E18 (27–187) | 1632 | established fact | U3, U4 | 05 § 1; R2 § 0.1; 06 `[П]` marks | keep | single home (carries repository paths); E11 and E13 need the corrections in table 5 |
| R1 | § 2 heading + R1-F1 (188–212) | 307 | finding | U4 | 05 § 2.3, § 11.1; 06 § 2.0 «Три написания» | keep shortened | cited by 06; repair options (a)–(c) are the origin of spellings А/Б/В; drop 03 quotes |
| R1 | R1-F2 (213–232) | 262 | finding | U4 | 05 § 2.2, § 11.1; 06 § 1.3 | replace by link | spent; home 05 § 2.2 |
| R1 | R1-F3 (233–253) | 257 | finding | U4 | R2-F5; 05 § 2.1, § 11.1; 06 § 1.3 | replace by link | spent; residue is В4 |
| R1 | R1-F4 (254–270) | 237 | finding | U4 | 05 § 2.6, § 11.1 | replace by link | spent |
| R1 | R1-F5 (271–285) | 189 | finding | U4 | 05 § 2.2, § 11.1 | replace by link | spent |
| R1 | R1-F6 (286–303) | 209 | finding | U4 | 05 § 2.4, § 2.6, § 11.1 | replace by link | spent |
| R1 | R1-F7 (304–320) | 228 | finding | U4 | 05 § 2.4 rule 3, § 11.1; 06 § 1.3 (amends) | replace by link | spent; repair amended by 06 |
| R1 | R1-F8 (321–338) | 239 | finding | U4 | 05 § 1 E10, § 8.3, § 11.1 | replace by link | spent |
| R1 | R1-F9 (339–350) | 149 | finding | none | 05 § 2.1, § 11.1 | replace by link | spent; clause it attacks no longer exists |
| R1 | R1-F10 (351–364) | 176 | finding | U1, U4 | R2-F11; 05 § 5.1; 06 § 1.1 KN, Вариант 1 «Минусы» | keep shortened | still binds (KN drawback, В1); cited by 06 |
| R1 | R1-F11 (365–380) | 215 | finding | U4 | R2-F9; 05 § 2.4, § 11.1 | replace by link | spent; residue Q-I |
| R1 | R1-F12 (381–391) | 112 | finding | U3 | 05 § 2.4 rule 4, § 11.1 | keep shortened | partly open: the sentence is kadmos's to decide |
| R1 | R1-F13 (392–403) | 143 | finding | none | 05 § 2.5, § 11.1 | replace by link | spent |
| R1 | R1-F14 (404–415) | 154 | finding | U3 | 05 § 2.7, § 9.2 F14; 06 § 1.3, В6 | keep shortened | dependency on CAD-FR-34/-20 still open; one half corrected by 06 |
| R1 | R1-F15 (416–433) | 265 | finding | U4 | 05 § 2.6, § 2.7, § 3, § 11.1 | replace by link | spent |
| R1 | R1-F16 (434–449) | 210 | finding | U1, U4 | 05 § 2.9; 06 § 1.1 NE-n, В2 | keep shortened | still binds (В2) |
| R1 | R1-F17 (450–469) | 262 | finding | none | 05 § 8.1, § 11.1 | replace by link | spent; all about 03's comparison text |
| R1 | R1-F18 (470–482) | 172 | finding + unverified item | U4 | 05 § 2.3, § 9.2 F3; 06 § 2.0 «Три написания» | keep shortened | closed as moot by 05, re-opened for `.` by 06 spelling Б; evidence only here |
| R1 | R1-F19 (483–494) | 152 | finding | U4 | 05 § 2.3; 06 Вариант 2 «На практике» | replace by link | spent; drawback has a home |
| R1 | R1-F20 (495–506) | 99 | finding | U1 | 05 § 2.5; 06 § 1.1 NE-w, § 5 formal confirmations | keep shortened | still binds; cited by 06 |
| R1 | § 3 heading + 3.1 KN (507–550) | 526 | finding (KN-1..3) + per-candidate gate/assumptions/examples/S9 walk | U4 | 05 § 5.1, § 11.1 | replace by link | KN-1, KN-2 spent; KN-3 drawback lives in 05 § 4 / 06 Вариант 1; the rest audits 03 text |
| R1 | 3.2 NE (551–602) | 645 | finding (NE-1..4) + same | U4 | 05 § 2.3, § 5.2, § 11.1 | replace by link | spent; NE-3 cost lives in 06 Вариант 2 «Минусы» |
| R1 | 3.3 IS (603–672) | 924 | finding (IS-1..6) + same | U4 | R2-F18, F19; 05 § 5.3, § 7; 06 § 1.1 IS′ | keep shortened | IS-2, IS-5 are the stated basis of the IS′ verdict; IS-1, -3, -4, -6 spent |
| R1 | 3.4 DF (673–726) | 667 | finding (DF-1..5) + same | U4 | R2-F25; 05 § 5.4; 06 § 1.1 DF′ | keep shortened | DF-1, DF-4 are the basis of the DF′ verdict; DF-2, -3 spent |
| R1 | 3.5 CP (727–773) | 531 | finding (CP-1..4) + same | U4 | 05 § 5.5, § 11.1 | replace by link | all four repaired; CP′ verdict rests on R2-F27 |
| R1 | § 4 Wholeness (774–787) | 174 | finding | none | 05 § 11.1 last rows, § 8.2 | replace by link | spent |
| R1 | § 5 What I could not check (788–804) | 203 | unverified item + method-trail | U1, U5 | R2 § 7; 05 § 12; 06 § 6; README «Что не проверено» | replace by link | home is 06 § 6; last bullet (drawbacks lost in synthesis) is U5 evidence |
| R2 | preamble: object, lens, marks, "what each pattern changed" (1–31) | 347 | metatext + method-trail | U4 (legend), U5 | R1 preamble; 05 Method; 06 § 7 | keep shortened | keep marks legend; pattern trail U5 only |
| R2 | § 0 heading + 0.1 What I read and checked (32–57) | 190 | established fact + method-trail | U3, U4 | R1 § 1 E1, E18; 05 § 1 tail | keep shortened | three facts not in R1 § 1 (tooling boundary, hooks directory, OQ/graveyard counts) |
| R2 | 0.2 Rate assumption (58–75) | 186 | cost (assumption) | U4 | 05 § 8.3 first paragraph; 06 § 3 note; 06 § 6; README | keep | single home of every `[A]`/`[Д]` number |
| R2 | § 1 heading + 1.1 Shared base, R2-F1..F10 (76–304) | 3162 | finding | U4; U3 (F2, F3) | 05 § 2.1, 2.6, 2.7, 3, 4, 11.2; 06 § 2.0, § 4 | keep shortened | F2, F3, F8 still bind; F1, F4–F7, F9, F10 spent; drop `[C L…]` quotes |
| R2 | 1.2 KN, R2-F11..F13 (305–339) | 403 | finding | U1, U4 | 05 § 5.1; 06 Вариант 1 | keep shortened | F11, F13 bind and are cited by 06; F12 spent |
| R2 | 1.3 NE, R2-F14..F17 (340–380) | 496 | finding | U4 | 05 § 3, § 5.2; 06 § 1.1 NE-w | keep shortened | F14 binds under A1; F17 binds as a condition; F15, F16 spent |
| R2 | 1.4 IS, R2-F18..F22 (381–451) | 906 | finding | U4 | R1 3.3; 05 § 5.3; 06 § 1.1 IS′ | keep shortened | F18, F19 are the basis of the IS′ verdict; F20–F22 spent |
| R2 | 1.5 DF, R2-F23..F26 (452–506) | 661 | finding | U4 | 05 § 5.4, § 3; 06 § 1.1 DF′, § 1.2 A3 | keep shortened | F25 basis of the DF′ verdict; F26's lean-setting point binds A3; F23, F24 spent |
| R2 | 1.6 CP, R2-F27..F30 (507–553) | 568 | finding | U4 | 05 § 5.5; 06 § 1.1 CP′ | keep shortened | F27 basis of the CP′ verdict; F28, F29 residual drawbacks; F30 spent |
| R2 | § 2 heading + 2.1 KN (554–584) | 291 | finding (STR.18 chain) + cost | none | 05 § 3, § 5.1, § 8.3; 06 Вариант 1 «Двери» | replace by link | describes 03's KN (mirrors, `confirmed_under`); numbers obsolete |
| R2 | 2.2 NE (585–614) | 317 | same | none | 05 § 5.2, § 8.3; 06 Вариант 2 «Двери» | replace by link | same |
| R2 | 2.3 IS (615–645) | 322 | same | U4 | 05 § 5.3, § 8.3 | replace by link | same |
| R2 | 2.4 DF (646–671) | 248 | same | U4 | 05 § 5.4 | replace by link | same |
| R2 | 2.5 CP (672–699) | 248 | same | U4 | 05 § 5.5 | replace by link | same |
| R2 | § 3 heading + 3.1 Three things the planners flagged (700–735) | 450 | finding | none | 05 § 3 «Fit», § 8.3 tail; 06 § 2.0, § 3 note | replace by link | (a) and (b) adopted in 05; (c) audits 03's worked notes |
| R2 | 3.2 Jointly defensible and dominated (736–757) | 282 | finding (reads as verdict) | U4 | 05 § 7; 06 § 1.1 | replace by link | superseded twice; one claim rejected (table 5) |
| R2 | 3.3 What falls and what stands (758–770) | 274 | order of commitment (selective return) | none | 05 § 9.2; 06 § 7 STR.18 | replace by link | rows written against 03's fields; successor is 05 § 9.2 |
| R2 | 3.4 Preparations and one-way doors (771–789) | 166 | order of commitment | U3 | 05 § 9.1; 06 § 4, «Двери в одну сторону» ×3 | replace by link | embodied in 06 § 4 |
| R2 | § 4 Proposed order of commitment (790–827) | 393 | order of commitment | none | 05 § 9.1; 06 § 4 | replace by link | superseded twice |
| R2 | § 5 Cheapest observations (828–844) | 188 | unverified item + order | none | 05 § 9.1 step 1, § 9.2; 06 § 4 step 1 | replace by link | item 1 stale (`~`) |
| R2 | § 6 A.7 on this review (845–861) | 221 | method-trail | none | — | cut | self-check; no receiving use |
| R2 | § 7 What I could not assess (862–876) | 154 | unverified item + method-trail | U1, U5 | R1 § 5; 05 § 12; 06 § 6 | replace by link | home is 06 § 6; last sentence (reviews blind to each other) is U5 evidence |
| 05 | header (1–9) | 88 | metatext | U2 | README «Карта артефактов» | keep shortened | "Self-contained" is cause 4; keep what it revises and stands on |
| 05 | Marks (11–15) | 79 | metatext (legend) | U4 | R1, R2, 06 legends | keep | needed to read the tags |
| 05 | Words (17–21) | 80 | option description (definitions) | U3 | 01_goals § 0; 06 «Слова» | keep | home of item/edition/stem/holder/landed/dependent; "landed" needs table 5 row |
| 05 | Method (23–26) | 60 | method-trail | U5 | README map column «Метод» | cut | — |
| 05 | "What changed since version 1, in ten lines" (28–43) | 215 | metatext (summary of §§ 1–7, 11) | none | 05 §§ 1–7, § 11 | cut | restates the file itself; items 3 and 8 stale |
| 05 | § 1 Facts table E1–E18 (47–68) | 891 | established fact (restated) | none | R1 § 1 | replace by link | cause 4/5; third column is repeated as `[E n]` tags in § 2 |
| 05 | § 1 tail "Also adopted from review 2" (70–74) | 58 | established fact (restated) | none | R2 § 0.1 | replace by link | — |
| 05 | § 2 heading + 2.1 The owner ruling, read once (78–109) | 398 | option description (base) | U3, U1 | R1-F3, R2-F5; 06 § 2.0 «Общая база», В4 | keep | home of classes L/R/A/T and of Q-A levels |
| 05 | 2.2 The repoint decision (110–130) | 249 | option description (base) | U3 | R1-F2, F5; 06 § 2.0, § 4 step 2, Вариант 1 «Что меняется в kadmos» | keep | home |
| 05 | 2.3 Identifiers and D-006 (131–161) | 416 | option description (base) | U3 | R1-F1, NE-1, F19; 06 § 2.0 «Три написания» | keep shortened | bullet 3's reason corrected by 06; rest is home (carrier field, key rule, `bounded_context`, T13) |
| 05 | 2.4 Writing rules (162–188) | 347 | option description (base) | U3 | 06 § 2.0 «Общая база», § 1.3 | keep | home; rule 3 needs 06's qualification |
| 05 | 2.5 Kinds, change, what a decision is (189–217) | 358 | option description (base) | U3 | 06 § 2.0 «Общая база» | keep | home |
| 05 | 2.6 S9: the owner's case (218–289) | 1122 | S9 procedure | U3, U1 | 06 § 2.0 «S9 — общая процедура»; 05 § 5.1–5.5 walks | keep | fullest statement (7 verdict rows, anchor states, reword certification, work-profile walk) |
| 05 | 2.7 Tooling (290–325) | 497 | option description (base) + cost | U3 | R2-F2, F6; 06 § 2.0 A2 paragraph, § 4 closing paragraph | keep | home; last sentence stale (table 5) |
| 05 | 2.8 What is asked of Lynkeus (326–341) | 264 | unverified item + option description | U3 | 06 Вариант 1–3 «От чего зависит» | keep | only list of LT–LN6 with seen/new and stand-in |
| 05 | 2.9 The descendants' landed identifiers (342–355) | 163 | established fact + option description | U1, U3 | R1 E11, F16; 06 § 1.1 NE-n, В2, § 6 | keep shortened | three-way "same shape / two shapes / different kind" is needed; nomos sentences wrong |
| 05 | 2.10 Migration skeleton (356–374) | 336 | order of commitment (migration) | U3 | 06 § 4 step 0 (M0 only) | keep | only place for M0–M8 |
| 05 | 2.11 Which cause each base element removes (375–401) | 314 | finding (rationale) | U4 | — | keep | only place; recorded vs structural |
| 05 | § 3 Agent arrangements (402–437) | 808 | option description | U1, U3 | R2-F8, § 3.1b; 06 § 1.2, § 2.0 A2/A1/A3, В3 | keep | home of the full specification of A1–A3 |
| 05 | § 4 K0 (438–476) | 410 | option description (reference row) | U1, U4 | R2-F1; 06 § 1.1 K0 | keep shortened | home; "Descendants" sentence carries the nomos error |
| 05 | § 5 intro (477–484) | 81 | metatext | none | — | cut | — |
| 05 | 5.1 KN (485–653) | 1155 | option description + worked example + S9 walk | U3, U1 | 06 Вариант 1 (note copied; S9 retold); R1 3.1; R2 1.2 | keep shortened | keep `resolve`, mint, hook, thresholds; requirement note → 06 Вариант 1; S9 record superseded by 06 condition |
| 05 | 5.2 NE (654–869) | 1476 | option description + worked example + S9 walk | U3, U1 | 06 Вариант 2, 3 (both notes copied); R1 3.2; R2 1.3 | keep shortened | keep grammar table, scopes, Lynkeus list, record frontmatter, thresholds; notes → 06; default A1 superseded |
| 05 | 5.3 IS′ (870–1047) | 1232 | option description + worked example | U4; U1 if Q-D returns it | 06 § 1.1 IS′; R1 3.3; R2 1.4 | keep shortened | only full statement of IS′; worked notes are the fixture a fourth time |
| 05 | 5.4 DF′ (1048–1167) | 802 | option description + worked example | U4 | 06 § 1.1 DF′; R1 3.4; R2 1.5 | keep shortened | keep form and the two findings without repair; note body is the KN note again |
| 05 | 5.5 CP′ (1168–1288) | 890 | option description + worked example | U4 | 06 § 1.1 CP′; R1 3.5; R2 1.6 | keep shortened | keep form and blocking finding; passage is the only CP example |
| 05 | § 6 The scenarios, walked (1289–1309) | 1062 | worked example (S1–S9 × 6 forms) | U3, U4 | 05 § 5.x walks (S9); 06 Вариант 1–3 (S9, parts of S5, S7) | keep shortened | cause 2; S3–S8 exist only here; IS′/DF′/CP′ cells mostly "as NE" |
| 05 | § 7 What stands after repair (1310–1357) | 568 | verdict (reviser's finding) | none | R2 § 3.2; 06 § 1.1 | replace by link | superseded and corrected by 06 § 1.1 |
| 05 | § 8 heading + 8.1 Against the characteristics (1358–1383) | 1045 | cost / comparison | U4; U1 for K0 | 06 § 3 (KN, NE-w, NE-n columns, updated) | keep shortened | 06 § 3 is home for the top-3 columns; K0, IS′, DF′, CP′ columns only here |
| 05 | 8.2 Against the goals (1384–1398) | 400 | comparison | U4, U1 | — | keep | only goal-by-form table |
| 05 | 8.3 assumption paragraph (1399–1405) | 97 | cost (assumption, restated) | none | R2 § 0.2; 06 § 3 note | replace by link | — |
| 05 | 8.3 table and closing paragraph (1407–1422) | 386 | cost | U4; U1 for K0 | 06 § 3 last six rows (top-3) | keep shortened | same split as 8.1; closing paragraph also in 06 § 3 note |
| 05 | § 9 heading + 9.1 Order of commitment (1426–1449) | 458 | order of commitment | none | R2 § 4; 06 § 4 | replace by link | superseded and corrected by 06 § 4 |
| 05 | 9.2 What could flip a comparison (1450–1471) | 516 | unverified item + flip condition with test | U1, U3, U4 | 06 «От чего зависит и чем проверить» ×3, § 7 STR.18 | keep | only numbered F1–F14 table; F3, F7 need table 5 corrections |
| 05 | 9.3 Questions for the owner (1472–1488) | 494 | owner question | U1, U2 | 06 § 5 (В1–В6 and "returning" answers); README | keep shortened | 06 § 1 cites Q-D/E/F/G/I; Q-A level (c) and Q-I only here; rest → 06 § 5 |
| 05 | § 10 A.7 review of this file (1489–1504) | 406 | method-trail | none | — | cut | self-check |
| 05 | § 11 heading + 11.1 Review 1 (1505–1561) | 1221 | disposition row | U4 | R1 findings; 05 §§ 2–5 `[R1-…]` tags | keep shortened | cause 5; keep id / disposition / location; "how" prose repeats §§ 2–5 |
| 05 | 11.2 Review 2 (1562–1602) | 849 | disposition row | U4 | R2 findings; 05 §§ 2–5 `[R2-…]` tags | keep shortened | same; X and P rows carry reasons found nowhere else |
| 05 | § 12 Unverified, tentative, not done (1603–1626) | 293 | unverified item + method-trail | U4 | R1 § 5; R2 § 7; 06 § 6 | keep shortened | "Unverified" → 06 § 6; "Tentative" (reviser's own choices) only here |
| 06 | header: addressee, object, "nothing chosen" (1–7) | 68 | metatext | U1, U2 | README intro | keep | above reading position; "читается без остальных файлов" false (table 5) |
| 06 | Пометки (9–11) | 47 | metatext (legend) | U1, U4 | 05 Marks | keep | — |
| 06 | Слова (13–16) | 44 | option description (definitions) | U1 | 05 Words | keep | owner's vocabulary |
| 06 | § 0 item 1: one axis; three others return by one answer (22–27) | 79 | verdict (summary) | U1 | 06 § 1.1, § 3; README «Топ-3» | keep | owner's entry page; read |
| 06 | § 0 item 2: arrangement independent, A2 default (28–31) | 56 | verdict (summary) | U1 | 06 § 1.2, § 2.0; 05 § 3 | keep | read |
| 06 | § 0 item 3: spelling is a separate choice; D-006 (32–38) | 86 | finding (correction) | U1 | 06 § 1.3, § 2.0, § 7 A.7 | keep | read; stated four times inside 06 |
| 06 | § 0 item 4: S9 one procedure; work-profile gap (39–43) | 71 | verdict (summary) | U1 | 06 § 2.0 S9, § 6 | keep | read |
| 06 | § 0 item 5: what can be accepted first (44–46) | 37 | order of commitment (summary) | U1 | 06 § 4 | keep | read |
| 06 | § 1.1 row K0 (54–56) | 75 | verdict | U1, U4 | 05 § 4, § 7 | keep | home |
| 06 | § 1.1 row KN (57) | 75 | verdict with conditions | U1 | 05 § 7; Вариант 1 | keep | home; condition (1) see table 5 |
| 06 | § 1.1 row NE-w (58) | 56 | verdict with conditions | U1 | 05 § 7; Вариант 2 | keep | home |
| 06 | § 1.1 row NE-n (59) | 54 | verdict with conditions | U1 | 05 § 7, § 2.9; Вариант 3 | keep | home |
| 06 | § 1.1 row IS′ (60) | 84 | verdict | U1, U4 | 05 § 7, § 5.3; § 5 "returning" paragraph | keep | home |
| 06 | § 1.1 row DF′ (61) | 60 | verdict | U1, U4 | 05 § 7, § 5.4; § 5 "returning" paragraph | keep | home |
| 06 | § 1.1 row CP′ (62) | 50 | verdict | U1, U4 | 05 § 7, § 5.5; § 5 "returning" paragraph | keep | home |
| 06 | § 1.2 rows A1, A2, A3 (66–70) | 184 | verdict with conditions | U1 | 05 § 3; § 2.0; В3 | keep | home of arrangement verdicts |
| 06 | § 1.3 first paragraph: repairs accepted, three partial rejections held (74–81) | 99 | finding (acceptance check) | U4 | 05 § 11 rows | keep | read; sample-based by its own statement |
| 06 | § 1.3 bullet: D-006 argument (83–85) | 19 | finding (correction) | U4 | § 0 item 3; § 2.0; § 7 | keep | pointer |
| 06 | § 1.3 bullet: `TERM-00042` (86–89) | 46 | finding (correction) | U3, U4 | § 6 bullet 4 | keep | only correction of R1 E11 / 05 § 2.9 |
| 06 | § 1.3 bullet: working record has a home (90–93) | 39 | finding (correction) | U3 | — | keep | only here |
| 06 | § 1.3 bullet: "landed" undefined outside Git (94–96) | 29 | finding (condition) | U1, U3 | В6 | keep | only here |
| 06 | § 1.3 bullet: status rule scope (97–99) | 39 | finding (correction) | U3 | — | keep | only here |
| 06 | § 2.0 «Общая база» (107–115) | 123 | option description (base, restated) | U1 | 05 § 2.1–2.5 | keep | read; owner's digest of 05 § 2; last clause lacks the § 1.3 qualification |
| 06 | § 2.0 «Расстановка по умолчанию — A2» (117–128) | 139 | option description (restated) | U1 | 05 § 3 column A2, § 2.7, § 2.10 M2 | keep | read |
| 06 | § 2.0 «Что меняет A1 / A3» (130–135) | 84 | option description (restated) | U1 | 05 § 3 | keep | read |
| 06 | § 2.0 «Три написания составного идентификатора» (137–148) | 340 | option description | U1, U3 | — | keep | READING POSITION; exists only here |
| 06 | § 2.0 cheapest check; two carriers (150–153) | 56 | unverified item | U1, U3 | § 4 step 1 | keep | — |
| 06 | § 2.0 «S9 — общая процедура» table (155–167) | 327 | S9 procedure | U1, U3 | 05 § 2.6 | keep | owner's form; performer-per-profile columns only here |
| 06 | § 2.0 what no variant has; hook caveats (169–173) | 60 | owner question + unverified item | U1 | В4; § 6 hooks bullet | keep | — |
| 06 | Вариант 1 «Суть» (177–183) | 64 | option description | U1 | 05 § 4, § 5.1; § 0 item 1 | keep | — |
| 06 | Вариант 1 «На практике» + requirement note (185–243) | 265 | worked example | U1, U3 | 05 § 5.1 (note identical) | keep | make this the one full copy of the requirement note |
| 06 | Вариант 1 «S9 по шагам» (245–254) | 121 | S9 procedure (difference) + condition | U1 | 05 § 5.1 supersession paragraph | keep | carries the acceptance condition |
| 06 | Вариант 1 «Что меняется в kadmos / в агентах» (256–264) | 97 | option description | U1, U3 | 05 § 4 «Overrides», § 5.1 | keep | D-005 "ask formally" stated here |
| 06 | Вариант 1 «Плюсы» (266–272) | 70 | comparison | U1 | § 3 column 1 | keep shortened | same observations as § 3 rows C3, C6, C10, C11 |
| 06 | Вариант 1 «Минусы и нерешённое» (274–284) | 109 | comparison + unverified item | U1 | § 3 column 1; 05 § 5.1 «Drawbacks» | keep shortened | same |
| 06 | Вариант 1 «Двери» + «От чего зависит» (286–294) | 87 | order of commitment + unverified item | U1, U3 | § 4; § 6; 05 § 9.2 F1, F3, F5 | keep | per-variant doors only here |
| 06 | Вариант 2 «Суть» (298–304) | 88 | option description | U1 | 05 § 5.2 NE-w | keep | — |
| 06 | Вариант 2 «На практике» + term note (306–362) | 289 | worked example | U1, U3 | 05 § 5.2 (term note identical; grammar table) | keep | make this the one full copy of the term note |
| 06 | Вариант 2 «S9 по шагам» + record body (364–384) | 166 | S9 procedure (difference) + worked example | U1, U3 | 05 § 5.2 supersession (NE-n form) | keep | NE-w form of the record only here |
| 06 | Вариант 2 «Что меняется в kadmos / в агентах» (386–397) | 119 | option description | U1, U3 | 05 § 5.2 «Overrides», «Kinds» | keep | — |
| 06 | Вариант 2 «Плюсы» (399–408) | 115 | comparison | U1 | § 3 column 2 | keep shortened | restates § 3 rows |
| 06 | Вариант 2 «Минусы и нерешённое» (410–420) | 115 | comparison | U1 | § 3 column 2; 05 § 5.2 «Drawbacks» | keep shortened | restates § 3 rows |
| 06 | Вариант 2 «Двери» + «От чего зависит» (422–434) | 135 | order of commitment + unverified item | U1, U3 | § 4; § 6; 05 § 5.2 «Lynkeus beyond 2.8» | keep | — |
| 06 | Вариант 3 «Суть» (438–443) | 59 | option description | U1 | 05 § 5.2 NE-n | keep | — |
| 06 | Вариант 3 «На практике» + requirement note in spelling Б (445–502) | 270 | worked example | U1 | Вариант 1 note; 05 § 5.2 `REQ-12_1` note | keep shortened | body identical to Вариант 1's; only `spec_id`, title and three link targets differ |
| 06 | Вариант 3 «S9 по шагам» + «Что меняется» (504–519) | 163 | S9 procedure (difference) + option description | U1, U3 | Вариант 2; 05 § 5.2 | keep | "two forms" at descendants → В2 |
| 06 | Вариант 3 «Плюсы» (521–529) | 84 | comparison | U1 | § 3 column 3 | keep shortened | restates § 3 rows |
| 06 | Вариант 3 «Минусы и нерешённое» (531–540) | 101 | comparison | U1 | § 3 column 3 | keep shortened | restates § 3 rows |
| 06 | Вариант 3 «Двери» + «От чего зависит» (542–554) | 127 | order of commitment + unverified item | U1, U3 | § 4; § 6 | keep | narrowed variant 3 stated only here and in § 6 |
| 06 | § 3 comparison table (558–580) | 624 | comparison + cost | U1, U4 | 05 § 8.1, § 8.3 | keep | home for the top-3 columns |
| 06 | § 3 `[Д]` note (582–585) | 46 | cost (assumption, restated) | U1 | R2 § 0.2; 05 § 8.3 | keep shortened | link to R2 § 0.2 for the derivation |
| 06 | § 4 order table (589–601) | 307 | order of commitment | U1, U3 | R2 § 4; 05 § 9.1; § 0 item 5 | keep | home; current version |
| 06 | § 4 closing paragraph (603–607) | 64 | cost + order | U1 | 05 § 2.7; R2-F2 | keep | — |
| 06 | § 5 scope line (613–616) | 20 | metatext | U1 | — | keep | — |
| 06 | § 5 В1 (617) | 61 | owner question | U1, U2 | 05 Q-C; § 2.0 «Три написания»; README В1 | keep | home |
| 06 | § 5 В2 (618) | 56 | owner question | U1, U2 | 05 Q-B; README В2 | keep | home |
| 06 | § 5 В3 (619) | 59 | owner question | U1, U2 | 05 Q-G; § 1.2; README В3 | keep | home |
| 06 | § 5 В4 (620) | 55 | owner question | U1, U2 | 05 Q-A (b), Q-J; § 2.0:169; README В4 | keep | home |
| 06 | § 5 В5 (621) | 51 | owner question | U1, U2 | 05 Q-H; README В5 | keep | home |
| 06 | § 5 В6 (622) | 35 | owner question | U1, U2 | 05 § 9.2 F5, F14; § 1.3; README В6 | keep | home; has no Q-letter in 05 |
| 06 | § 5 answers that return rejected candidates (624–626) | 40 | owner question (conditional) | U1 | § 1.1 rows IS′, DF′, CP′; 05 Q-D, Q-E, Q-F | keep | — |
| 06 | § 5 formal confirmations (628–629) | 22 | owner question (formal) | U1 | § 1.1 NE-w; Вариант 1; README | keep | — |
| 06 | § 6 Что не проверено (633–660) | 286 | unverified item | U1, U4 | R1 § 5; R2 § 7; 05 § 12; README | keep | single home of the unverified list |
| 06 | § 7 A.7 (663–678) | 203 | method-trail | U5 | § 0 item 3, § 1.1, § 1.2, § 1.3 | keep shortened | "what it changed" bullets restate §§ 0–2 |
| 06 | § 7 STR.18 (680–692) | 165 | method-trail + flip condition | U5; U1 (bullet 4) | § 4; «Двери» ×3 | keep shortened | bullet 4 (what a failed check removes) is not stated elsewhere in 06 |
| 06 | preference (696–702) | 96 | verdict (preference, marked as such) | U1 | README «Топ-3» item 2 | keep | home; carries its own flip conditions |
| RM | title + intro (1–7) | 53 | metatext (status) | U2 | 06 header | keep | entry point |
| RM | «Где мы остановились» (8–17) | 78 | metatext (reading position) | U2 | — | keep | only record of the position |
| RM | «Следующий шаг» (18–25) | 65 | order of commitment (next step) | U2 | 06 § 4 step 1 | keep | — |
| RM | «Что установил владелец» (26–44) | 174 | established fact (owner statements, paraphrased) | none | 00_owner_brief § 2, § 7 | replace by link | cause 6; one bullet states a reading as the owner's words (table 5) |
| RM | «Топ-3» (45–59) | 131 | option description (restated) | none | 06 § 0, § 2, § 1.1 | replace by link | cause 6; two stale items |
| RM | «Вопросы владельцу» (60–80) | 181 | owner question (restated) | none | 06 § 5 | replace by link | cause 6; keep the pointer to 06 § 5 |
| RM | «Что не проверено» (81–91) | 107 | unverified item (restated) | none | 06 § 6 | replace by link | cause 6; bullet 1 contradicts 06; bullet 4 (web research) belongs to the research stage |
| RM | «Карта артефактов» (92–123) | 257 | metatext (map) | U2, U4 | file headers | keep | only map; only record of the kadmos commit |

## 2. Duplicate clusters

Cause numbers are those of `00_trim_brief.md` § "Where the repetition came from". "Home" is where the statement should live once; every other place links to it.

| id | Statement (label only) | Places | Cause | Single home, and why | Where 05 and 06 differ |
|---|---|---|---|---|---|
| DD-1 | Repository facts E1–E18 | R1 § 1 · 05 § 1 table · 05 § 2.1, 2.2, 2.6 (re-quoted) · R2 § 0.1 (E1, E18 again) · 06 `[П]` marks | 4, 5 | R1 § 1 — only place with paths | 06 § 1.3 corrects E11 and E13; apply at the home |
| DD-2 | Why a composite identifier is not in `aliases`, and which characters it may use | R1-F1 · 05:32 · 05 § 2.3 · 05 § 8.1 row D-006 · 05 § 11.1 row R1-F1 · 05 § 12 «Tentative» · 06 § 0 item 3 · 06 § 1.3 · 06 § 2.0 «Три написания» · 06 § 7 A.7 · 06 В1 · RM В1 | 5, 4, 6 | 06 § 2.0 «Три написания» — the only complete and corrected statement | 06 is correct; 05's reason for `_` is withdrawn |
| DD-3 | The repoint decision (which clauses yield, two standards) | R1-F2 repair · 05 § 1 rows E3, E17 · 05 § 2.2 · 05 § 2.10 M1 · 05 § 8.1 row C6 · 05 § 9.1 corrections · 05 § 11.1 · 06 § 1.1 KN · 06 § 2.0 «Общая база» · 06 Вариант 1 «Что меняется в kadmos» · 06 § 3 row C6 · 06 § 4 step 2 | 5, 4, 6 | 05 § 2.2 — the implementer's wording | none |
| DD-4 | Reading of the owner ruling; what frontmatter is written after landing | R1-F3 · R2-F5 · 05:30–31 · 05 § 2.1 · 05 «Frontmatter after landing» ×5 · 05 Q-A · 05 § 11 rows · 06 § 2.0 «Общая база» · 06:169–171 · 06 В4 · RM «Что установил владелец», В4 | 5, 1, 6 | 05 § 2.1 for the rule; 06 В4 for the question | none |
| DD-5 | Writing rules for links in prose | R1-F7, F12 · R2-F10 · 05 § 2.4 · 05 «Check against the rules» ×5 · 05 § 11 rows · 06 § 1.3 last bullet · 06 § 2.0 «Общая база» · 06 § 4 step 2 · RM «Что установил владелец» | 5, 1, 6 | 05 § 2.4, amended by 06 § 1.3 | 06 amends rule 3 (record kinds) |
| DD-6 | S9 procedure | 05 § 2.6 · 05 § 4 · 05 «Supersession with the S9 judgement» ×5 · 05 § 6 row S9 · R1 «S9 walk» ×5 · R2-F3 · 06 § 0 item 4 · 06 § 2.0 S9 table · 06 «S9 по шагам» ×3 · RM «Что установил владелец» | 2, 1, 6 | 05 § 2.6 for the full rule; 06 § 2.0 table for the owner (performer per profile). Per-form text differs only in identifiers and in where the reason is recorded | 06 requires a record note for KN; 05 has a commit trailer |
| DD-7 | The fixture notes (refund requirement; billing account; verdict record) | requirement: 05 § 5.1, 5.2, 5.3, 5.4, 5.5 (as passage) · 06 Вариант 1, Вариант 3 — seven renderings · term: 05 § 5.1, 5.2, 5.3 · 06 Вариант 2 · record: 05 § 5.2 · 06 Вариант 2 | 1, 6 | 06 Вариант 1 (requirement), 06 Вариант 2 (term) — owner-facing; 05 § 5.2 (record with frontmatter). Other forms as differences | 06 Вариант 3 uses spelling Б; 05 only spelling А |
| DD-8 | Kinds, `change` values, `anchors` | 05 § 2.5 · 05 § 4 · 05 «Kinds» in 5.2–5.4 · 06 § 2.0 «Общая база» · 06 «Что меняется в kadmos» ×3 · 06 § 3 row C8 | 1, 6 | 05 § 2.5 | none |
| DD-9 | Arrangements A1–A3 and the default | R2-F8 · R2 § 3.1(b) · 05 § 3 · 05 «Arrangement» ×5 · 05 Q-G · 06 § 0 item 2 · 06 § 1.2 · 06 § 2.0 (two paragraphs) · 06 В3 · RM «Топ-3», В3 | 1, 6 | 05 § 3 for the specification; 06 § 1.2 for the verdicts | 05 gives NE and DF′ default A1; 06 sets A2 for all three (06 current) |
| DD-10 | The helper script as a temporary second implementation; `health`; `vault_auditor` | R2-F2, F6 · R1-F15(a) · 05:36–37 · 05 § 2.7 · 05 § 8.1 row C8 · 05 § 11 rows · 06 § 2.0 A2 paragraph · 06 § 3 row C8 · 06 § 4 closing paragraph · 06 § 7 STR.18 | 5, 6 | 05 § 2.7 | none |
| DD-11 | What the descendants already hold | R1 E11, F16, DF-4, CP-2 · 05:39–40 · 05 § 1 row E11 · 05 § 2.9 · 05 «Descendants» ×6 · 05 § 7 · 05 § 9.1 · 05 F7, Q-B · 05 § 12 · 06 § 1.1 NE-n · 06 § 1.3 · 06 Вариант 3 ×3 · 06 § 3 last row · 06 В2 · 06 § 6 · RM В2, «Что не проверено» | 1, 4, 6 | 05 § 2.9 after correction (it holds the three-way choice) | 06 is correct: nothing is known about nomos or apme |
| DD-12 | Which forms stand, and on what | R1 «Gate» ×5 · R2 § 3.2 · 05:41–42 · 05 § 7 · 06 § 0 item 1 · 06 § 1.1 · 06 § 7 A.7 last bullet · RM «Топ-3» | 3, 4, 6 | 06 § 1.1 — the acceptance verdict | 06 adds conditions to KN and NE-w and drops 05's `TERM-00042` basis |
| DD-13 | KN and NE-w differ in one thing | R2 § 3.2 · 05 § 7 · 05 Q-C · 06 § 0 item 1 · 06 В1 · RM «Топ-3» | 4, 6 | 06 § 0 item 1 | none |
| DD-14 | Per-form advantages and drawbacks | 05 «Drawbacks that remain» ×5 · 05 § 8.1 · R2 § 2 «Intrinsic» ×5 · 06 «Плюсы» / «Минусы» ×3 · 06 § 3 | 1, 3, 6 | 06 § 3 for the top-3; 05 § 8.1 for K0, IS′, DF′, CP′ | 06 § 3 rows C6, C8 are updated |
| DD-15 | The rate assumption and the numbers that follow | R2 § 0.2 · R2 § 2 «Cost per change» ×5 · 05 § 8.3 paragraph and table · 05 § 12 «Not done» · 06 § 3 last rows and note · 06 § 6 · 06 В5 · RM «Что не проверено» | 4, 6 | R2 § 0.2 for the assumption; 06 § 3 for top-3 numbers; 05 § 8.3 for the other forms | R2 § 2 numbers describe 03's forms and are obsolete |
| DD-16 | What holds at any rate | R2 § 3.1(a) · 05 § 8.3 closing paragraph · 06 § 3 note | 4, 6 | 06 § 3 note | none |
| DD-17 | Order of commitment; one-way doors | R2 § 3.4, § 4 · 05 § 9.1 · 06 § 0 item 5 · 06 § 4 · 06 «Двери в одну сторону» ×3 · 06 § 7 STR.18 | 4, 6 | 06 § 4 | 06 current: the concept door no longer waits on `TERM-00042`; the dot test is back |
| DD-18 | Cheapest checks | R2 § 5 · 05 § 9.1 step 1 · 05 § 9.2 last column · 06:150–151 · 06 «От чего зависит и чем проверить» ×3 · 06 § 4 step 1 · RM «Что не проверено» bullet 1 | 4, 6 | 05 § 9.2 (numbered, with the affected forms); 06 § 4 step 1 as the to-do | RM contradicts 06 (table 5) |
| DD-19 | Questions for the owner | R2 § 4 step 1, § 5 item 2 · 05 § 2.1 (Q-A) · 05 § 9.3 · 06 § 1.1 «возвращается, если» ×3 · 06 «Ваш ответ» ×3 · 06 § 5 · 06 preference · RM «Вопросы владельцу», «Следующий шаг» | 4, 6 | 06 § 5 | В6 and the spelling part of В1 are new in 06; Q-A (c) and Q-I exist only in 05 |
| DD-20 | What is not verified | R1 § 5 · R1 «Unverified assumptions, by load» ×5 · R2 § 7 · 05 § 8.1 row C11 · 05 § 9.2 tail · 05 § 12 · 06 `[Н]` cells · 06 § 3 row C11 · 06 § 6 · RM «Что не проверено» | 6 (each hand-back) | 06 § 6 | none in content; RM bullet 1 stale |
| DD-21 | Work-profile gap (hook on an external vault, who commits, CAD-FR-20) | R1 E13, F14 · R2-F3 · 05 § 2.6 table and walk · 05 F5, F14 · 05 § 9.1 step 2 · 05 § 12 · 06 § 0 item 4 · 06 § 1.1 KN · 06 § 1.3 · 06 § 2.0 S9 step 6 · 06 Вариант 1 · 06 В6 · 06 § 6 · RM В6 | 5, 6 | 05 § 2.6 «Landing and the gate» for the mechanism; 06 В6 for the question | 06 adds: "landed" is undefined where the vault is not a Git repository |
| DD-22 | Reasons the three other forms are out | R1 § 3.3–3.5 · R2 § 1.4–1.6, § 3.2 · 05 § 5.3–5.5 openings · 05 § 7 · 05 § 11 D rows · 06 § 0 item 1 · 06 § 1.1 · 06 § 5 «возвращают» · 06 § 7 · RM «Топ-3» | 3, 5, 6 | 06 § 1.1 for the verdict; the review findings it cites for the evidence | none |
| DD-23 | Finding → disposition row → repaired text → list of repairs | each R1/R2 finding · 05 § 11 row · 05 §§ 2–5 text with `[R…]` tag · 05:28–43 · 05 § 5.3–5.5 opening "Repaired:" lists · 06 § 1.3 first paragraph | 5 | the repaired text in 05 §§ 2–5; 05 § 11 reduced to id / disposition / location | — |
| DD-24 | Passages of 03 quoted as evidence (`03:n`, `[C L…]`) | every finding of R1 and R2 | 5 | 03 (itself superseded) | — |
| DD-25 | Method trail and A.7 self-review | R1 preamble · R2 preamble, § 6 · 05 «Method», § 10 · 06 § 7 · RM map column «Метод» | 6 | RM map column, one line per file | — |
| DD-26 | Legends and vocabulary | R1, R2, 05, 06 mark legends · 05 «Words» · 06 «Слова» | 6 | each file keeps its own marks; vocabulary in 05 «Words», 06 «Слова» as the owner's | — |
| DD-27 | "Nothing implemented, nothing chosen" | R2:10–12 · 05:9 · 05 § 10 last row · 06:5–7 · RM intro, «Где мы остановились» | 6 | RM intro | — |
| DD-28 | One-line description of the three variants | 06 § 0 item 1 · 06 variant headings and «Суть» ×3 · RM «Топ-3» | 6 | 06 | — |

## 3. Findings ledger

Status values: **spent** — repaired, nothing left to act on; **binding** — still acts as the thing named; **re-opened** — closed by 05, live again after 06.

| id | Status | Binding as | Live consequence stated in |
|---|---|---|---|
| R1-F1 | spent (repair re-examined by 06) | — | 06 § 2.0 «Три написания»; В1 |
| R1-F2 | spent | — | 05 § 2.2 |
| R1-F3 | spent | residue: owner question | 05 § 2.1; 06 В4 |
| R1-F4 | spent | — | 05 § 2.6 verdict table |
| R1-F5 | spent | — | 05 § 2.2 |
| R1-F6 | spent | — | 05 § 2.4 positions; § 2.6 «Found» |
| R1-F7 | spent, repair amended | condition (one sentence in the standard) | 05 § 2.4 rule 3; 06 § 1.3 |
| R1-F8 | spent | — | 05 § 8.3 row "Decisions minted" |
| R1-F9 | spent | — | 05 § 2.1 |
| R1-F10 | binding | drawback (KN); owner question; unverified dependency (Obsidian) | 06 § 1.1 KN; Вариант 1 «Минусы»; В1 |
| R1-F11 | spent | residue: owner question (IS′ only) | 05 § 2.4; Q-I |
| R1-F12 | binding | dependency (kadmos decides the sentence) | 05 § 2.4 rule 4 |
| R1-F13 | spent | — | 05 § 2.5 |
| R1-F14 | binding, half corrected | dependency (CAD-FR-20, CAD-FR-34) | 06 § 1.3; В6; 05 § 9.2 F14 |
| R1-F15 | spent | — | 05 § 2.6, § 2.7, § 2.10 M2, § 3 |
| R1-F16 | binding | owner question | 05 § 2.9; 06 § 1.1 NE-n; В2 |
| R1-F17 | spent | — | 05 § 8.1 |
| R1-F18 | re-opened for `.` | unverified dependency (spelling Б) | 06 § 2.0 «Три написания»; § 4 step 1 |
| R1-F19 | spent | drawback | 05 § 2.3; 06 Вариант 2 «На практике» |
| R1-F20 | binding | owner question (formal); one-way door | 06 § 1.1 NE-w; § 5 formal confirmations |
| R1-KN-1 | spent | — | 05 § 5.1 «Identifiers» |
| R1-KN-2 | spent | — | 05 § 5.1 «Referent» |
| R1-KN-3 | binding | drawback | 05 § 4; 06 Вариант 1 «Минусы» |
| R1-NE-1 | spent | — | 05 § 2.3 |
| R1-NE-2 | spent | residue: unverified dependency (Lynkeus, kind without descriptor) | 05 § 5.2 «Lynkeus beyond 2.8»; 06 Вариант 2 «От чего зависит» |
| R1-NE-3 | binding | drawback | 06 Вариант 2 «Минусы» |
| R1-NE-4 | spent | — | 05 § 3 «Fit»; § 5.2 «S9 record» |
| R1-IS-1 | spent | — | 05 § 5.3 |
| R1-IS-2 | binding | drawback (basis of the IS′ verdict) | 06 § 1.1 IS′ |
| R1-IS-3 | spent | — | 05 § 5.3 «Cost of a change» |
| R1-IS-4 | spent | — | 05 § 5.3 «Overrides» |
| R1-IS-5 | binding | owner question | 05 Q-I; 06 § 1.1 IS′ |
| R1-IS-6 | spent | — | 05 § 5.3 |
| R1-DF-1 | binding | owner question (D-043 not opened) | 05 Q-F; 06 § 1.1 DF′ |
| R1-DF-2 | spent | — | 05 § 5.4 |
| R1-DF-3 | spent | — | 05 § 5.4 |
| R1-DF-4 | binding | drawback (basis of the DF′ verdict) | 06 § 1.1 DF′ |
| R1-DF-5 | binding | drawback | 05 § 8.2 row G5 (not in 06) |
| R1-CP-1 … CP-4 | spent | — | 05 § 5.5 |
| R1 § 4 items 3, 6, 7 | spent | — | 05 § 3, § 6, § 8.2 |
| R1 § 5 drawbacks lost in synthesis | spent | — | 05 § 11.1 last row |
| R2-F1 | spent | — | 05 § 4, § 2.11; 06 § 1.1 K0 |
| R2-F2 | binding | drawback / cost with a retirement rule | 05 § 2.7; 06 § 4 closing paragraph |
| R2-F3 | binding | unverified dependency; owner question | 05 § 2.6 «Landing and the gate»; 06 § 2.0 S9 step 6; В6 |
| R2-F4 | spent; one premise rejected | — | 05 § 2.6 «Code»; § 11.2 |
| R2-F5 | spent | residue: owner question | 05 § 2.1; 06 В4 |
| R2-F6 | spent | thresholds are proposals | 05 § 2.7 «health»; «Reconsider when» ×5 |
| R2-F7 | spent | residue: owner question | 05 § 2.6 «Reword shortcut»; 06 В5 |
| R2-F8 | binding | drawback of each arrangement | 05 § 3; 06 § 1.2; § 2.0 |
| R2-F9 | spent | deferred step | 05 § 2.4; 06 § 4 step 6 |
| R2-F10 | spent | — | 05 § 2.4 rule 2 |
| R2-F11 | binding | drawback; unverified dependency (Lynkeus landing mint) | 06 Вариант 1 «Минусы», «От чего зависит» |
| R2-F12 | spent | residue: unverified dependency (Obsidian) | 05 § 5.1 «Writing a link without a handle» |
| R2-F13 | binding | drawback | 06 Вариант 1 «S9 по шагам»; § 3 row C4 |
| R2-F14 | binding under A1 | drawback | 05 § 3 column A1; 06 § 2.0 «Что меняет A1» |
| R2-F15 | spent | — | 05 § 5.2 «Referent» |
| R2-F16 | spent | deferred step | 05 § 5.2 «S9 record»; § 9.1 step 6 |
| R2-F17 | binding | condition (checks before the first landed note) | 06 § 1.1 NE-w; § 4 step 1 |
| R2-F18 | binding | drawback (basis of the IS′ verdict) | 05 § 5.3; 06 § 1.1 IS′ |
| R2-F19 | binding | drawback (basis of the IS′ verdict) | 06 § 1.1 IS′ |
| R2-F20 | spent | — | 05 § 5.3 «Cost of a change» |
| R2-F21 | spent | — | 05 § 5.3 «Overrides» |
| R2-F22 | spent | residue: drawback (extra hop); owner question | 05 § 5.3; Q-D; 06 § 5 «возвращают» |
| R2-F23 | spent | — | 05 § 5.4 |
| R2-F24 | spent | — | 05 § 5.4 |
| R2-F25 | binding | drawback (basis of the DF′ verdict) | 06 § 1.1 DF′ |
| R2-F26 | spent | residue: condition on A3 (lean setting) | 05 § 3 row «Lean profile»; 06 § 1.2 A3 |
| R2-F27 | binding | owner question (blocking) | 05 Q-E; 06 § 1.1 CP′ |
| R2-F28 | half spent | drawback | 05 § 5.5 «Drawbacks» |
| R2-F29 | half spent | drawback | 05 § 5.5 «Drawbacks» |
| R2-F30 | spent | — | 05 § 5.5 |
| R2 § 3.1(b) | spent | — | 05 § 3 |
| R2 § 3.2 "CP dominated on cost" | rejected in part | — | 05 § 11.2; 06 § 1.3 (б) |
| R2 § 3.2 "IS dominated in option value" | accepted with caveat | unverified dependency (reserved stem) | 05 § 7, § 12; 06 § 1.3 (в) |
| R2 § 4 order | adopted, corrected twice | — | 06 § 4 |
| 06 § 1.3, five items (not review findings) | binding | corrections and one condition | 06 § 1.3 only |

## 4. Unique content at risk

| Content | Only in | Needed by |
|---|---|---|
| Three spellings А/Б/В with their costs; the two-carriers note | 06 § 2.0:137–153 (reading position) | U1, U3 |
| Corrections found at acceptance (`TERM-00042`; working record; "landed"; status-rule scope) | 06 § 1.3:83–99 | U3, U4 |
| Conditions attached to each accepted candidate and arrangement | 06 § 1.1, § 1.2 | U1 |
| Performer per profile for each S9 step; where the unsettled state is visible | 06 § 2.0 S9 table | U1, U3 |
| NE-w form of the verdict record; spelling Б rendered in a note | 06 Вариант 2 «S9 по шагам»; Вариант 3 «На практике» | U1, U3 |
| Narrowed variant 3; the three combinations not reviewed as wholes | 06:552–554; 06 § 6 last bullet | U1 |
| The preference with its flip conditions | 06:696–702 | U1 |
| Correspondence between Q-A…Q-J and В1–В6 | nowhere; 06 § 1.1–1.2 cite Q-D, Q-E, Q-F, Q-G, Q-I, defined only in 05 § 9.3 | U1, U2 |
| Q-A level (c); Q-I | 05 § 2.1, § 9.3 | U1 (if IS′ returns), U3 |
| Frontmatter classes L / R / A / T | 05 § 2.1 | U3 |
| Dependency and record positions | 05 § 2.4 | U3 |
| Full S9 verdict table; anchor states; reword certification; work-profile walk | 05 § 2.6 | U3 |
| Script function classes with retirement rule; `health` contents; `vault_auditor` definition | 05 § 2.7 | U3 |
| Lynkeus rules LT–LN6 (seen / new / stand-in) | 05 § 2.8 | U3 |
| Migration steps M0–M8 | 05 § 2.10 | U3 |
| Cause removed by each base element, recorded vs structural | 05 § 2.11 | U4 |
| Arrangement table: claims per holder, files changed, named drawbacks | 05 § 3 | U1, U3 |
| K0 definition | 05 § 4 | U1, U4 |
| KN `resolve` rule and mint stand-in; NE grammar table, key rules, record frontmatter; «Reconsider when» thresholds | 05 § 5.1, § 5.2 | U3 |
| Full forms IS′, DF′, CP′ | 05 § 5.3–5.5 | U4; U1 if a "returning" answer is given |
| Scenario rows S3–S8 | 05 § 6 | U3, U4 |
| Goal-by-form table | 05 § 8.2 | U4 |
| Flip conditions F1–F14 with tests | 05 § 9.2 | U1, U3 |
| Reasons of the X and P dispositions | 05 § 11.1 rows R1-F12, F20, NE-3; § 11.2 rows R2-F4, F27, § 3.2, § 4 | U4 |
| List of the reviser's own choices («Tentative») | 05 § 12 | U4 |
| E1–E18 with repository paths | R1 § 1 | U3, U4 |
| Finding ids cited by 06: R1-F1, F2, F3, F4, F5, F10, F20, IS-5, DF-1; R2-F1, F2, F3, F11, F13, F19, F25, F26, F27 | R1 § 2–3; R2 § 1 | U4 (the ids must stay resolvable) |
| Evidence on `~` / `.` rendering and extension-like names | R1-F18 | U4 (spelling Б) |
| Rate assumption with its derivation | R2 § 0.2 | U4 |
| Tooling-boundary quote; graveyard and `OQ` counts | R2 § 0.1 | U4 |
| Run defects seen by the reviewers (planner drawbacks lost in synthesis; reviews written blind to each other) | R1 § 5 last bullet; R2 § 7 last bullet | U5 |
| Reading position (section, paragraph title, line) | RM:12–14 | U2 |
| kadmos commit the study read (`408316f`) | RM:121 | U4 |
| Network restriction of the web research | RM:87–88 (within this scope) | U4 |

## 5. Stale, corrected or contradictory statements

`[checked]` = verified in this session against `/home/user/kadmos/standards/kadmos_links_vectors.txtpb` or `00_owner_brief.md`.

| # | Location | What is wrong | Corrected by |
|---|---|---|---|
| 1 | R1 § 1 E11 (110–113) | Three vector addresses attributed to nomos; only `INV-00007` is under `nomos`, `SPEC-00003` is under `oikos`, `TERM-00042` under `fpf` `[checked: lines 14, 21, 95, 203]` | 06 § 1.3:86–89 (for `TERM-00042` only); `SPEC-00003` corrected nowhere |
| 2 | 05:39–40; § 1 row E11; § 2.9:346–347; § 4:462–463; § 5.2:724–725; § 7:1323–1324; § 9.1:1431–1433; § 9.2 F7; § 9.3 Q-B | `TERM-00042` used as an indication about nomos; the first one-way door is made to wait on it | 06 § 1.3:86–89; § 4 step 4; § 6:645–646 |
| 3 | 05 § 5.5:1209–1210 | "nomos's `SPEC-00003-store.md`" | row 1 `[checked]` |
| 4 | 05:32; § 2.3:143–148; § 11.1 row R1-F1; § 12:1612–1613 | `_` and `-` justified by D-006's character set, although the identifier is not in `aliases` | 06 § 0 item 3; § 2.0:139–148; § 7:669–670. ("No candidate needs D-006 opened" stays true for spellings А, Б) |
| 5 | 05 § 9.1:1433–1434; § 11.1 row R1-F18 "moot"; § 11.2 row R2-F17 | Obsidian test of `.` declared no longer gating | 06 § 2.0:146, 150; § 1.1 NE-w condition 2; § 4 step 1 |
| 6 | R1 E13, R1-F14; 05 § 1 row E13; § 2.7:323–324; § 9.1:1435–1436; § 11.1 row R1-F14 | "The working record stays outside the vault" | 06 § 1.3:90–93 |
| 7 | 05:20 ("landed"); § 2.6 table | Definition presupposes the vault is a Git repository | 06 § 1.3:94–96; В6 |
| 8 | 05 § 2.4 rule 3 against 05 § 5.2:855–859 | Rule written for all kinds; the record note breaks it | 06 § 1.3:97–99 |
| 9 | 06 § 2.0:115 | Repeats the rule of row 8 without the qualification 06 itself gave in § 1.3 | 06 § 1.3:97–99 |
| 10 | 05 § 5.1:511–514, 649; § 6 column KN; § 8.1 rows C4, C8 (KN); § 8.3 row "Where the reason is"; Q-J | KN's verdict reason in a commit trailer, as the candidate's form | 06 § 1.1 KN condition 1; Вариант 1:252–254; § 3 row C8 |
| 11 | 06 § 1.1 KN condition 1 / Вариант 1:252–254 / В4 / § 6:655 | One item has three statuses: condition "at least on the work profile", unconditional condition, and open owner question; the resulting combination is listed as unreviewed | not resolved |
| 12 | 05 § 7 (whole) | "Stands / does not stand" reads as a verdict; it is the reviser's finding and lacks the later conditions | 06 § 1.1 |
| 13 | 05 § 5.2:728; § 5.4:1102; § 5.2:832; § 6 column NE rows S1, S6 | Default arrangement A1 for NE and DF′ | 06 § 2.0:117 (A2 for all three); a changed choice, not an error |
| 14 | 05 § 5.2:721–722 against 05 § 5.2:699–700, § 8.3 (6 handles), § 9.2 F1 | "LN6 only in NE-n" — NE-w mints a handle per requirement and invariant change | 06 Вариант 2 «Минусы»:412–413 |
| 15 | 05 § 8.1 row C6 "five to seven kinds" against 06 § 3 row C6 "4 видов … 6 видов" | Different count of the kinds under the D-015 override (record kind counted or not) | not resolved |
| 16 | 05:7 "Self-contained"; 06:3 «Читается без остальных файлов» | 06 § 1.1–1.2 use Q-D, Q-E, Q-F, Q-G, Q-I and `[05 §…]`, defined only in 05 | — |
| 17 | 06 § 1 «принят / принята»; § 2.0 «Расстановка по умолчанию — A2» | Acceptance-stage verdicts and a default chosen while В3 is open; A2 "принята" without a condition. Status is recommendation to the owner (06:5–7 says so once) | 06:5–7; RM:6, 15–16 |
| 18 | RM:41–42 | Recorded under "what the owner established": the capability stays, the agent may be replaced. The owner's words name the agent `[checked: 00_owner_brief.md:38–40]`; "capability" is the orchestrator's reading | 06 § 1.2 row A1; § 7:676–677; В3 |
| 19 | RM:53 | Preference attached to the option line, without its conditions | 06:696–702 |
| 20 | RM:57 | DF′ kind called `statement` | 05 § 5.4:1053, 1058 (`spec-statement`) |
| 21 | RM:83–84 | Test named with `~`; its failure said to remove the grammar of variants 2 and 3 | 05 § 2.3 (`~` not used); 06 § 7:689–690 (a failed dot removes spelling Б only) |
| 22 | RM:64–66, 67–68 | В1 drops the difference between first-alias format and character set; В2 drops the narrowed variant 3 | 06 § 5 В1, В2 |
| 23 | RM:13–14 «примерно треть» | Line 137 of 702 is about a quarter of the words; the paragraph title is the reliable anchor | — |
| 24 | R2-F4:169–171; R2 § 2 "dead (code) anchors" ×3 | Premise that an anchor's path stops existing after burial | 05 § 11.2 row R2-F4; 06 § 1.3 (а) |
| 25 | R2 § 3.2 "CP is dominated on cost of change" | Rejected in part | 05 § 11.2; 06 § 1.3 (б) |
| 26 | R2 § 3.3 row 3; § 4 step 1; § 5 item 1 | `~` in the grammar | 05 § 2.3; then row 5 |
| 27 | R2 § 4 step 4 → 05 § 9.1 step 4 → 06 § 4 step 4 | Premise of the first one-way door changed twice; only 06's is current | 06 § 4 |
| 28 | R2-F8:264; 05 § 3:419 "hub term (k = 8)" | Number from the rate assumption without `[A]`; R2 § 0.2 gives 8 for an ordinary term and 40 for a hub | R2 § 0.2 |
| 29 | 05 § 5.2:864–865; § 8.3:1421–1422; § 6 row S2 ("2 dependents", "2 judgements") | Numbers that follow from the rate assumption, unmarked | R2 § 0.2 |
| 30 | 06:537 «сотни файлов в одном каталоге» | Follows from the assumed 120 requirements, no `[Д]` | 06 § 3 note |
| 31 | 05:9, § 12:1625 "nothing is ranked or recommended" against 05 § 8.2 (reached / partly / traded) and § 7 | Assessment vocabulary without the status "reviser's judgement" | 05 § 10 last row states it; 06 § 1 supersedes |

## 6. Totals (words)

| file | keep | keep shortened | replace by link | cut | mapped | file total |
|---|---|---|---|---|---|---|
| 04_review_1 | 1632 | 3061 | 4886 | 0 | 9579 | 9579 |
| 04_review_2 | 186 | 6733 | 3333 | 221 | 10473 | 10473 |
| 05_revised | 5768 | 11982 | 2072 | 762 | 20584 | 20585 |
| 06_acceptance | 6082 | 1278 | 0 | 0 | 7360 | 7422 |
| README | 453 | 0 | 593 | 0 | 1046 | 1046 |
| all five | 14121 | 23054 | 10884 | 983 | 49042 | 49105 |

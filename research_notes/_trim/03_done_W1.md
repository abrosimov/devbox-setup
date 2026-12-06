# W1 done

Keys: K `kadmos_entity_model.md`, I `identifier_schemes.md`, A `current_agents_and_artifacts.md`, R `product_vs_spec_writer_roles.md`, Q `req42_and_requirements_templates.md`, L `requirements_as_linked_notes.md`, G `glossary_ontology_evolution.md`, F `fpf_patterns.md` (all in `research_notes/Спецификация и онтология в Kadmos/`), P `reports/Спецификация и онтология в Kadmos.md`. `00`…`06` are files of `research_notes/Kadmos spec design/`. Words = whitespace-separated tokens. Line numbers are those of commit `6800482`.

## 1. Files

| File | Words before → after | Target (max +15 %) | Operations applied | Why over the maximum |
|---|---|---|---|---|
| K | 8246 → 7710 | 6100 (7015) | header line (kind, question, return path); all Takeaways out; §1 registry and id lines → pointers; §6 gists and §7 bullets shortened; §8 fact lines → pointers to §2–§5; S-4, S-5, S-6 at the statements; link to the design-run answers in §8 | §2–§5 are the single home of DR-1 (links), DR-2, DR-3, DR-16 and are marked "keep" (about 4,000 words with the kind table) |
| I | 10082 → 7247 | 5750 (6612) | header line; legend rewritten, `[fetched via search` → `[search` (S-1); A1 duplicates → pointers to K §2, §4, §5; §A2 → link; §B8 → link; bullets cut in A3, B1–B4, B6, B9; S-5, S-7, S-11 | §A1, §B5, §B7 and the §B9 matrix are unique (RU-5…RU-9), about 3,600 words |
| A | 6786 → 6158 | 5500 (6325) | header line; §2 CAD-FR and vocabulary lines → pointers to K §2–§4; S-3; §7 duplicates → pointers; Takeaways out | within range |
| R | 9477 → 6122 | 4600 (5290) | header line; preamble → pointer to A §1; §A2 → link; §B1 table rows and §B2, §B3 bullets cut; §B5 list → one line; matrix recap → pointers; S-10 legend line | §A1, §A3, §B4, §B5 and the options matrix are unique (RU-14…RU-17) |
| Q | 5878 → 3589 | 2900 (3335) | header line with tag legend; §5 cut; §1–§4, §6, §8 bullets cut or merged; S-9 re-tag | §1, §6 and the §7 table are homes of DR-8, DR-9, DR-25 |
| L | 5425 → 4269 | 3700 (4255) | header line; bullets cut in §1–§4; §3 Volere/OpenSpec → pointer to Q; S-7 at two statements | 14 words over |
| G | 8713 → 6439 | 5200 (5980) | header line; legend rewritten with new tag `[S]` (S-2); bullets cut in §2–§4, §6–§8; method list of §4 → one line; S-7 at three statements | §1, §5, §6, §7 are unique (RU-23…RU-26) and home of DR-13…DR-17 |
| F | 14614 → 5289 | 3900 (4485) | header line; every quotation of the vendored spec → pattern id and line; Q8 → link; five "located, not read" title lists cut; Q9 quotations → two locator lines; S-7 at Q5 | the Inferences (2,110 words) and Gaps (625) are kept whole; the rest is pattern ids with lines |
| P | 11035 → 2082 | 1600 (1840) | header line; lead cut; every `###` of §1–§4, §6, §7 → heading + link; §3 FPF and §5 keep the reconciliation paragraphs; §6 recommendation → link (S-8); §8 questions carry O-numbers; "Заключение" cut | §8 is kept whole by the plan (about 1,130 words) |

## 2. Clusters

| Cluster | Status |
|---|---|
| DR-1 | done: I § A1 (ids, minting); K § 2 (links); P § 6 and § 1 are links |
| DR-2 | done: K § 5; I § A1/§ A3, P § 5 point to it |
| DR-3 | done: K § 3; A § 2, I § A1 point to it |
| DR-4 | done: A § 2; I § A2 and R § A2 are links |
| DR-5 | done: A § 1, § 7; R preamble and § A2, I § A2 point to them |
| DR-6 | done: R § A3; A § 7 points to it |
| DR-7 | done: I § A1 "Parallel branches"; § A3 repeats cut |
| DR-8 | done: Q § 6; L § 3 points to it |
| DR-9 | done: Q § 6 (formats), R § B3 (roles) |
| DR-10 | done: L § 3; I § B2 keeps numbering collisions |
| DR-11 | done: L § 5; I § B5 keeps the OFT quotation on new id against revision (deviated: L lacks that sentence) |
| DR-12 | done: L § 1; I § B2 points to it |
| DR-13 | done: G § 6; I § B1 keeps the GO merge line (deviated: G lacks that detail) |
| DR-14 | done: G § 2; I § B1 points to it |
| DR-15 | done: G § 1; I § B8 is a link |
| DR-16 | done: K § 4, G § 5; I § B4, § B8 point to them |
| DR-17 | done: G § 8; R § B1, § B2 point to it |
| DR-18 | done: Q § 2; L § 3 points to it |
| DR-19 | done: Q § 4; § 8 repeat merged into one line |
| DR-20 | done: F preamble, Q1, Q2; P § 3 keeps only the reconciliation |
| DR-21 | done: I § B3 |
| DR-22 | done: I § B7 |
| DR-23 | done: R § B4 |
| DR-24 | done: I § B9, R "Options matrix"; P matrices are links |
| DR-25 | done: Q § 7; P § 3 is a link |
| DR-26 | deviated: P § 8 "Что не удалось проверить" is the home and the note legends point to it; one line stays at G § 4 Gaps ("blocked hosts", Collibra and Atlan) because it states which claim is unverified |
| DR-27 | done: K § 8 |
| DR-28 | done: no `### Takeaway` remains in the nine files; in-file repeats cut as listed in table 1 |
| DR-29 | done: P § 1–§ 7 are headings with links |

## 3. Unique items

| Item | Status |
|---|---|
| RU-1 | done at K § 1 |
| RU-2 | done at K § 3 |
| RU-3 | done at K § 5 "Documents that contradict current rules" |
| RU-4 | done at K § 6 |
| RU-5 | done at I § A1 "Parallel branches" |
| RU-6 | done at I § A1 |
| RU-7 | done at I § B3 |
| RU-8 | done at I § B7 |
| RU-9 | done at I § B9 |
| RU-10 | done at A § 3 |
| RU-11 | done at A § 5 |
| RU-12 | done at A § 7 |
| RU-13 | done at A § 4, § 6 |
| RU-14 | done at R § A1 |
| RU-15 | done at R § A3 |
| RU-16 | done at R § B5 |
| RU-17 | done at R "Options matrix" |
| RU-18 | done at Q § 1 |
| RU-19 | done at Q § 7 |
| RU-20 | done at L § 5 |
| RU-21 | done at L § 6 |
| RU-22 | done at L § 7 |
| RU-23 | done at G § 1 |
| RU-24 | done at G § 5 |
| RU-25 | done at G § 6 |
| RU-26 | done at G § 7 |
| RU-27 | done at F preamble "Edition warning" |
| RU-28 | done at F Q1 (F.2, F.9, F.17 with lines), Q2 (F.13 with lines); the quoted wording is in history only |
| RU-29 | done at F Q9 Inferences |
| RU-30 | done at P preamble «Как читать пометки достоверности» |
| RU-31 | done at P § 3 «Что даёт FPF — с предупреждением о редакции» |
| RU-32 | done at P § 5 |
| RU-33 | done at P § 8 «Решения до начала проектирования»; no question removed |
| RU-34 | done at P § 8 «Что не удалось проверить», whole, allowlist included |

## 4. Stale rows

| Row | Status |
|---|---|
| S-1 | done at I legend (line 7) and every tag in § B1–§ B7 |
| S-2 | deviated: G legend says `[V]` does not tell a read page from a search extract and points to P § 8; only LinkML (G § 2) is re-tagged `[S]`, the other 40 marks are not re-tagged one by one |
| S-3 | done at A § 2 |
| S-4 | done at K § 3 (two statements); the P statement left with the replaced § 1 |
| S-5 | done at K § 2, § 5, § 8; I § A3; P § 5 (three statements kept apart) |
| S-6 | done at K § 8; P § 8 second group |
| S-7 | done at G § 2, § 6, § 8; L § 1, § 5; F Q5 Inferences; I § B9 |
| S-8 | done at P § 6 «Рекомендация…» (link to `06 § 2`) |
| S-9 | done at Q § 6 |
| S-10 | done at R § B1 (legend line); the § A2 table with the line references is in history only |
| S-11 | done at I § B1 (pointer to G § 2) |
| S-12 | done at F preamble and Q9 Gaps (unchanged text) |
| S-13 | done at A § 5 (unchanged text) |

## 5. Links that depend on other write sets

| Target | Emitted from |
|---|---|
| `00_owner_brief.md § 2` | I § B9 |
| `00_owner_brief.md § 7` | K § 2, § 5, § 8; I § A3; P § 5 |
| `01_goals.md § 8` (rows O1…O12) | P § 8 |
| `04_review_1_distinctions_and_facts.md § 1` | K § 8; P § 8 |
| `05_revised_candidates.md § 2` | K § 8 |
| `05_revised_candidates.md § 2.2` | K § 2, § 5; P § 5 |
| `05_revised_candidates.md § 2.3` | I § B5 |
| `05_revised_candidates.md § 2.7` | L § 6; G § 7 |
| `05_revised_candidates.md § 3` | R "Options matrix" |
| `06_acceptance.md § 1.2` | R "Options matrix" |
| `06_acceptance.md § 1.3` | K § 3 |
| `06_acceptance.md § 2` | K § 8; I § B5; P header, § 4, § 6 |
| `roles/devbox/files/dot_ai/skills/fpf-thinking/SKILL.md` § Workflow, § Domain framework routing, § Boundaries | F Q8 |

## 6. Open points for the link check

| Point | Detail |
|---|---|
| `05 § 2.7` and `vault_auditor` | at the baseline the word occurs in `05` line 362 (§ 2.10); the plan names § 2.7 |
| R § A2 six-writer table | the plan replaces § A2 by a link; the table is in no kept file; R § A2 gives the history reference (lines 53–61) |
| F Q8 Inferences | the division of FPF patterns between the three agents and the SIE/KCAE pointer left with Q8; history only |
| G § 8 collision note | cites D-065 through `kadmos_entity_model.md § 2`; the sentence "No version travels in a link" is quoted in I § A1 |
| P link prefix | P writes `N/` and `D/` and defines both under its header instead of repeating the relative paths |
| P § 8 O-numbers | O1 is attached to the D-040 against D-064 question, O2 to the chain-key and anchors question, O8 to the minting-tool question; the mapping is mine |
| Word targets | eight of nine files are above the plan's target, six above +15 %; reasons in table 1 |
| Commit `de23ae0` | a "WIP: trim…" commit holding these edits appeared on the branch at 20:26 UTC; W1 did not make it |
| Section numbers kept as link-only headings | I § A2, § B8; R § A2; F Q8; Q § 5 is cut whole (heading gone) |

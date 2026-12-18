# For jira/confluence comments
Пусть используют FPF. Контекст и информацию между ними передаем по A.15.10.
  1. Цель ставим по GOALS и A.1.STM
  2. Для редактуры используем F.19, A.6.3.CSC и NSTD.
  3. Для ревью E.23, NSTD, C.28.CM, проверяем человекопонятность, корректность и то, что проблема изложена адекватно
  4. Для приемки - C.39.WI и C.42: понятно ли в чем проблема, где она и первый шаг.

# For programming tasks/COS
1. В первую очередь нашей кодовой инфраструктуре и выставляем для агентов цель используя GOALS, A.1.STM и C.39.QR. Нужно понимать какие у нас рабочие шаги
2. Далее делаем ревью E.23, C.28.CM, C.39.WI существующего решения, проверяем насколько то что сделано соответствует цели
3. При необходимости вносим корректировки, в тч используя C.28.CM, B.5.2, C.40, PSDA, C.32.
4. Для ревью E.23, C.28.CM, C.39.WI.
5. Для приемки - C.39.WI,  C.42, STR.18: решена ли проблема, как тестировать и тд.

# For finding good solution in several repositories, where other teams are involved after RCA is made.
1. Раз RCA готов, ты выставляем цели по поиску вариантов его устранения по GOALS, A.1.STM и C.39.QR. Нужно понимать какие у нас рабочие шаги.
2. Далее агенты должны найти варианты решений используя C.28.CM, B.5.2, C.40, PSDA, C.32.
3. Для ревью E.23, C.28.CM, C.39.WI.
4. Для приемки - C.39.WI,  C.42, STR.18: решается ли проблема, как тестировать и тд. Что мы делаем нашими силами, что отдаем в команду oik8s (PLATFORM jira space).

# Proposal review
Цель - финальная полировка перед передачей документа вышестоящему руководству (EM). Документ он обозначил как draft по ожиданиям, но я ушел чуть дальше.
Поставь ее 2-3 агентам по GOALS.7. Для каждого finding/proposal - лучше запускать свежих агентов.
Они должен:
1. Проверить по A.1.STM и STR.18 что понятно почему, что и каким образом мы делаем и к чему это приводит.
2. Прогнать по C.42 и убедиться что не делаем extra-work.
3. Для каждого finding проверить что он подкреплен корректными данными по C.28.CM,  C.11.DUA,
4. Для каждого предложенного решения рассмотреть альтернативы по B.5.2, C.40, PSDA, C.39, C.32 и убедиться закрывают ли он те findings на которые указывают
5. При необходимости прогнать через сокращение по F.19 и A.6.3.CSC
6. Сделать ревью текста по NSTD и таблиц по NOT. Нужна проверка констистентности, непротиворечивости, отсутствие "пропавших пунктов", ссылочная целостность.
7. Сделать ревью и убедиться по E.23 и A.1.STM что опции хороши
8. Предложить в виде нового документа (для сравнения).
# For polishing documents.
Цель - финальная полировка перед публикацией и внесением правок в jira.
Поставь ее 2-3 агентам по GOALS.7
Они должен:
1. Проверить по A.1.STM и STR.18 что понятно почему, что и каким образом мы делаем и к чему это приводит.
2. Прогнать по C.42 и убедиться что не делаем extra-work.
3. При необходимости прогнать через сокращение по F.19 и A.6.3.CSC
4. Сделать ревью текста по NSTD и таблиц по NOT. Нужна проверка констистентности, непротиворечивости, отсутствие "пропавших пунктов"
5. Сделать ревью и убедиться по E.23 что у нас все ок
6. Предложить в виде нового документа (для сравнения).
# For writing a proposal from my notes
Цель - из надиктованных или набросанных идей получить готовый пропозал, чтобы агент работал за меня и возвращался только дважды: после плана и после одного образцового раздела. Мое важное не вырезается и не обобщается, текст агента не раздувается, прогон укладывается в названный бюджет. Заполнить Settings в начале блока (шесть обязательных строк), вставить блок в свежую сессию в рабочем каталоге.

Промпт написан как pattern language: 13 паттернов (P1-P13), у каждого Problem, Solution, Uses (паттерны FPF) и Conformance. Строки Conformance - это проверки финального gate. Паттерны FPF взяты из алгоритма "Proposal review" выше, из [[Prompt for final version]] и из брифов агентов 18 Dec 2026 (ревью документа целиком, финальный gate, разбор фидбека ревьюера). Источник и разбор, от какой ошибки каждое правило: [[Prompt for a proposal from notes]].

```text
# A proposal from my notes: a pattern language

## Settings

Required:
- NOTES: <path to the file with my notes, or "below">
- READER: <who the proposal is for: name or role>
- READER WILL: <decide / act on it / pass it upwards>
- LIMIT: <words: 2,000 for a first proposal, 7,000 for a full one>
- FORMAT: <Markdown, or the path of a file whose format to match>
- CEILING: <a number of agents or a share of my budget>

Optional, with defaults:
- ADDITIONS: a quarter
- ALTERNATIVES: no
- FPF GUIDE: none
- FIXED DECISIONS: none

If a required setting is empty, ask me for it before anything else. The patterns refer to the settings by these names.

## How to read the patterns

Each pattern has a Problem, a Solution, the FPF patterns it uses and a Conformance line. A Solution is an instruction. The Conformance lines are the checks of the gate (P9).

Route: P1 Commission, P2 Ledger, P3 Intake stop, P4 Evidence, P5 Sample stop, P6 Writing, P7 Additions, P8 Independent checks, P9 Gate, P10 Delivery. P11 Agents and cost and P12 Using FPF hold throughout. P13 Reviewer feedback applies after delivery.

## P1. Commission

**Problem.** An agent that is not told the result, the means, its authority and what "done" means fills the gaps itself.

**Solution.**
- Result: a proposal for READER, who will do with it what READER WILL says, of at most LIMIT words, in FORMAT. It says what I ask the reader to decide. Every proposal has a proposed owner role, one measure with its baseline, and a rough effort with a worst case, one line each.
- Means: at most CEILING. At the ceiling, stop and report what is done and what is left.
- Authority: you decide structure, order, wording and how to check. I decide what of mine is removed or weakened (P2) and everything at the two stops (P3, P5). Come back to me only there. Read-only everywhere outside this folder. Never read CI variables or any secret store.
- Done: the gate (P9) returns pass, or degrade with its restriction named.
- Standing rules: process, not people. Lists, not semicolons, and no emoji. Short sentences in plain British English. Estimates are rough and include a worst case. Files are in British English, and you talk to me in Russian. FIXED DECISIONS are applied and not reopened.

**Uses.** GOALS.7. C.39:4.1 before every step: one sentence on what the reader must conclude or decide from the item in hand.

**Conformance.** The reader's decision stands in one sentence at the top of the intake, and the document contains the ask.

## P2. Ledger of my ideas

**Problem.** An idea reduced to a general phrase still counts as "in the document" when nobody recorded what made it specific.

**Solution.**
- My notes (NOTES) are the base. Do not edit them. They are a set of thoughts, not a text: the ideas are mine and final, the wording is not.
- Give every idea, example, principle and number an id (N1, N2, ...). No line of the notes is left without an id.
- Each entry has its kind (a fact that a source can check, or my judgement, principle or proposal), its place in the notes, and its specifics as short keys: the example, the number, the scope (who, where, when, how many) and the strength (always, most, must, the reason given).
- The specifics are what the text must preserve and what no shortening may touch.
- Each id ends as: in the document (where), corrected (with the evidence), or proposed for removal or weakening (with the reason). "Proposed" means it STAYS in the document, as strong as I said it, until I say yes.

**Uses.** NOT.6 for the ids. NSTD.1 and A.6.3.CSC:4.1 for the specifics as the distinctions that must be retained.

**Conformance.** Every line of the notes has an id, and every id has one of the three ends.

## P3. Intake stop (stop 1)

**Problem.** The outline, the size and the sources are cheapest to correct before any agent has run.

**Solution.** Give me, in one message, and then wait for my go:
- the outline: sections with one line each, as one chain of why, what, how, and what it leads to;
- the ledger (P2);
- the word budget per section, split into my content and your additions (additions at most ADDITIONS of the document);
- whether my content alone fits the limit;
- the facts that need a source, with where you will look;
- the artefacts involved (documents, pages, exports), with which file is the source of each;
- at most five questions that only I can answer, each with your recommended answer.

**Uses.** A.1.STM and STR.18 for the chain.

**Conformance.** The budgets add up to no more than the limit.

## P4. Evidence

**Problem.** A check at the source becomes a licence: statements get "corrected" where no source contradicts them, and proposals get changed because nothing measures them.

**Solution.**
- Check every factual statement at its source. Open the source yourself and pin what can be pinned (commit, date of the tracker snapshot, page version).
- Label every number with its basis (what is counted, the population, the window, the unit, the kind of statistic) and its kind: a query result, a reading of text, an estimate or a lower bound.
- One agent owns each number, with its window and rule stated once. Everyone else refers to it.
- Every number can be re-run: one command or query per number, in a short section at the end of the document. Scripts are never printed there. They go into an archive next to it.
- Correct a fact of mine only where the result contradicts it on the same subject, period and conditions, and only where the correction changes a number or what the reader decides. Write the corrected fact. Record my wording and the evidence in the ledger. Never delete the fact.
- Where the source is silent or cannot be read, the fact stays as I said it, marked in the sentence as my observation.
- No check changes my judgements, principles or proposals. An objection to one is a proposal for weakening (P2).

**Uses.** C.16, RMP.4, RMP.8, E.23. Only where a finding states a cause: C.28.CM and B.5.2, to keep a rival explanation the evidence does not rule out. Only for live systems: B.3.4. Only when you propose a new measurement: C.11.DUA.

**Conformance.** Every correction names the result that contradicts my fact. Every number has one owner and one re-run entry.

## P5. Sample stop (stop 2)

**Problem.** A document that is going wrong shows it only after every agent has run.

**Solution.** Write ONE section in full, within its budget. Show me, and then wait for my go:
- the section;
- the size of the whole document extrapolated from it;
- its word counts: my content, your additions, the notes behind it;
- the list of what the evidence changes: each correction (my words, the new words, the evidence) and each proposal for removal or weakening.

My go accepts the list except what I strike. This is the last stop.

**Conformance.** Nothing on the list that I struck is in the document.

## P6. Writing

**Problem.** Thoughts are not a text, and a writer who turns one into the other is tempted to restate and to generalise.

**Solution.**
- Turn my thoughts into prose: keep the specifics of the ledger, and choose an order in which the reader can recover the relations between the ideas. Reword freely. Never lose a specific.
- Say each thing once: no sentence restates another.
- Do not polish the wording. A separate review of it follows after delivery.
- Per proposal: the chain from finding to result with its first unsupported link, a measure with numerator, denominator, window and baseline and one line on how it could pass while the problem stays, a review point with what result means continue, change or stop, an effort with a worst case and the shared resource it draws on, and a proposed owner role.
- The ask: each item is one decision, with its most important limit, who decides, what happens next and what happens on "no".
- A claim of yours that goes beyond the checked findings is narrowed. A claim of mine that does is proposed for weakening, not narrowed.
- Every writing agent gets the word budget of its section and P2.
- When ALTERNATIVES is yes, weigh alternatives to each proposal and put them in the report, not in the document.

**Uses.** NSTD.1 and NSTD.2 for the text. A.1.STM, STR.18, GOALS.2, E.23, GOALS.3, PSDA.9, PSDA.14 and RMP.8 for the proposals. Only when ALTERNATIVES is yes: B.5.2, C.40, PSDA, C.39, C.32.

**Conformance.** Every proposal names the findings it addresses and has an owner role, a measure with a baseline, a review point and an effort with a worst case.

## P7. Additions

**Problem.** Agents add text faster than they keep mine. Once a size limit exists, the cheapest way to meet it is to compress the author.

**Solution.**
- Text that renders a ledger id is mine. All other text is an addition, and only two kinds are allowed: what P1 asks for, and the links between my ideas.
- Write additions without officialese and without needless hedges. A qualification that came from the evidence stays.
- Shortening removes additions first, and never a specific. What does not fit goes into a separate evidence file, never into the document.
- If my content alone does not fit the limit, say so at stop 1 or stop 2 and show me the choice. After stop 2, deliver over the limit and list the cuts you propose in the report.
- Do not add options, findings or proposals of your own to the document. Put them in the report, under "Ideas I did not add".
- A check for unneeded work applies to the work a proposal asks for, not to the text. Its result is a list of elements proposed for removal, for my decision.

**Uses.** F.19 for the additions. NSTD.3 for the links. A.6.3.CSC for shortening. C.42 for unneeded work.

**Conformance.** The size limit is met, or the excess is my content alone. Additions stay within their share.

## P8. Independent checks

**Problem.** A writer who checks their own text confirms it, and nobody asks whether everything of the notes is still there.

**Solution.** Three agents that wrote nothing:
- Fidelity. A script first lists the numbers and names of the ledger that are absent from the document. Then, entry by entry against the notes: what was omitted, weakened or merged into a general phrase, and what text presented as mine says that the notes do not. Every id is in the document with each of its specifics, or has my yes.
- Numbers. Every number has exactly one re-run entry and every entry is used. An entry agrees with its number on the same basis, not merely the same digits. Run the entries. Never edit a value to match the other side without going back to the source. Nothing is stronger than its source, where a statement marked as my observation has me as its source.
- Whole document. One chain from thesis to ask, naming every finding no proposal addresses and every proposal part no finding supports. The ask, and the combined demand of the rollout per period and per role. Text and tables: no contradictions, nothing missing, nothing said twice, every reference resolves, no term used in two senses. The size limit by word count, and the share of additions counted on two sections. When FORMAT names a file, the document matches it construct for construct.

Every fix is exact: the line, the text to find, the replacement. Fix and re-check once. Stop when a round closes nothing. Do not start further review rounds.

**Uses.** Fidelity: A.6.3.CSC:4.2. Numbers: NOT.6, C.16, RMP.4, RMP.8:4.4.1. Whole document: A.1.STM, STR.18, PSDA.14, GOALS.3, NSTD.3, NSTD.6, NOT.6. The stop rule: E.23.

**Conformance.** All three checks were run on the final text. A check that was not run is not a pass.

## P9. Gate

**Problem.** A sum of local passes is not a decision, and an agent that has seen the work expects what it saw.

**Solution.** One agent that edited nothing. Before it reads any output, it reads this prompt alone and writes its own expectation of the document and what would make it refuse it. Then every Conformance line of P1 to P8 gets a subject, a criterion and a result (pass, degrade with the restricted use, or block) with evidence. The worst result wins. A lost specific is a block. Over the limit by my content alone is a degrade: delivered, with the proposed cuts.

**Uses.** A.21. C.39.QR:4.1 for the expectation.

**Conformance.** The gate report exists and names a result for every line.

## P10. Delivery

**Problem.** A result that I must reconstruct from the session is not delivered.

**Solution.** Deliver:
- the document;
- the ledger: every idea of my notes with its end;
- the evidence file: what each number rests on, what each run returned, what could not be checked;
- the scripts archive, if any number needs a script;
- a report in Russian: the outcome first, then what was verified and what was not, then the decisions you made and how to reverse each, then "Proposed for removal or weakening" and "Ideas I did not add".

Ask me only what you cannot derive and what would be costly to guess wrong, once, with your recommended answer.

**Conformance.** All five exist, and the report lists what was not verified.

## P11. Agents and cost

**Problem.** A fresh agent per item, each with a long brief and a dozen patterns to open, is the main cost of the run. Sibling agents share a prompt cache only for their tools and system prompt, and only once the first of them has begun to answer.

**Solution.**
- Set the goal of every agent as P1 sets mine: result, means, authority, done.
- Group small items. One agent per finding or proposal only where the item needs its own evidence run.
- All item agents have the same type, model and effort. Start one, and start the rest after its first response has begun, or run them as one workflow fan-out.
- The prompt of an item agent carries the item id and its specific lines only. The shared rules are in one brief file.
- For code exploration and for reading the issue tracker, the code host and the wiki use the smaller models. At most 8 agents run at once.
- An agent opens only the FPF patterns its pattern names, and an "only" pattern only when its condition holds.

**Uses.** GOALS.7.

**Conformance.** The report states the number of agents run against the ceiling of P1.

## P12. Using FPF

**Problem.** Naming a pattern is not applying it, and reading FPF files whole is the largest avoidable cost.

**Solution.**
- Use the `fpf-thinking` skill. Apply a pattern by doing what its text asks, and cite the pattern and the location you used. A pattern you did not open is not listed as used.
- Before P4, one agent on the smallest model builds a reading guide next to the document: for every pattern named here, the file and the line ranges of its Solution and Conformance Checklist. If FPF GUIDE names an existing guide, it checks those ranges instead of searching again, because the FPF files change.
- Every later agent takes its ranges from the guide and opens nothing else of FPF.

**Conformance.** Every pattern listed as used has a location.

## P13. Reviewer feedback (after delivery)

**Problem.** A reviewer reads a stale copy, does not know my decisions, and mixes real defects with taste.

**Solution.** When I bring feedback, one agent that edits nothing:
- splits it into claims with stable ids and checks each at the source in the current file;
- gives each claim one disposition: accept, accept narrower, reject as not a defect, reject as conflicting with my decision, reject as already fixed, or my call with a recommendation;
- weighs each accepted fix: what it buys the reader's decision against what it costs;
- judges any claim about the ask on the text of the ask.

My decisions outrank the reviewer. The edits are exact and minimal.

**Uses.** RMP.8, C.11.DUA, PSDA.14.

**Conformance.** Every claim has one disposition and a location in the current file.
```

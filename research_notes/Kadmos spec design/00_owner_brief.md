# Owner brief and shared handoff (read first, every agent)

Answers: what the owner asked and ruled, in his words, and how the design run and the trim run were
set up (uses: resuming the work; checking a claim against the owner's words; setting up the next run).

Kind: owner statements — the Russian quotations in § 2, § 7 and § 8, which are authoritative; the
`> *EN:*` line beneath each quotation is a translation into English for the reader, not the owner's
wording, and where the two differ the Russian prevails; every other sentence is the orchestrator's
reading or the run's method, written by the orchestrator from the owner's messages for a
multi-agent design study (FPF A.15.10), and is marked where uncertain.

## 1. The question

Design *options* (not an implementation) for how a software project's specification is kept in a
kadmos vault and how three agents write it:

- changes to **kadmos itself** (new or reworked note kinds, relations, identifiers, lifecycle rules) —
  made directly in kadmos, **not** filed as feature requests ("не как fr", "not as an fr" in English);
- changes to the **agents** in devbox-setup: `technical_product_manager`, `domain_expert`,
  `domain_modeller` (and whatever consumes their output).

The specification may span several domains; it is kept as short notes; it links to existing kadmos
entities (decisions, open questions, ...); it has a glossary and an ontology that develop over time;
the requirement entity may be reworked. The deliverable of the whole study is a **top-3 of whole
options with their advantages and drawbacks** for the owner to choose from. Nothing is implemented.

## 2. Owner statements (verbatim, authoritative)

Original task:
> Их артефакты нужно завязать на cadmos. Для этого нам нужно продумать изменения в них и новые
> сущности в kadmos, для того, чтобы была возможность вести спецификацию проекта (мульти домен
> возможен) в формате коротких заметок, связать их с уже существующими сущностями в cadmos
> (decisions, open questions, etc), потенциально переработать сущность requirements, если таковая
> есть. Нотация спецификации, построение глоссария и онтологии, её развитие во времени, и пр. За
> основу можно взять req42 и альтернативы.
>
> *EN:* Their artefacts need to be tied to cadmos. For this we need to think through changes in them and new entities in kadmos, so that it is possible to keep a project specification (multi-domain is possible) in the form of short notes, to link them with entities that already exist in cadmos (decisions, open questions, etc), and potentially to rework the requirements entity, if there is one. The specification notation, building the glossary and the ontology, its development over time, etc. req42 and its alternatives can be taken as the basis.

On keys:
> Особенно интересно как давать ключи, возможно схема cadmos должна быть расширена — термы со
> счётчиками недостаточны/неудобны.
>
> *EN:* Especially interesting is how to assign keys; perhaps the cadmos schema should be extended — terms with counters are insufficient/inconvenient.

On the TPM role:
> возможно ли что нам нужно заменить tpm на более общего агента или же выкинуть и сделать spec
> writer. Хотя агент product manager всё равно будет нужен для формулирования требований,
> стратегии, метрик и пр.
>
> *EN:* is it possible that we need to replace the tpm with a more general agent, or else throw it out and make a spec writer. Although a product manager agent will still be needed for formulating requirements, strategy, metrics, etc.

After the research report (the constraints for THIS study):
> D-015 и D-033 мы можем пересмотреть и расширить. Числовые номера у DECISION/INV/etc могут быть
> оправданы в части случаев, но лишни в другой. Соответственно мы можем думать в сторону составных
> Id (например как в том же fpf), которые в т.ч. могут быть развёрнуты в путь до файла в kadmos.
> Счётчики будут выдаваться автоматикой, когда lynkeus будет внедрён сюда на постоянной основе.
> По поводу B.5.WN: тут есть нюанс в том, что мы работаем в obsidian, и заметка — это единица
> смысла, да. Но читать это будут не только люди, но и агенты + kadmos, не забываем, является
> obsidian vault, поэтому и связывать заметки мы можем и должны через obsidian links внутри одного
> инстанса kadmos, сохраняя связность текста. Сейчас часто ссылки идут в тексте в скобках после
> объяснения.
> Предлагаю принять это во внимание и потом подумать над вариантами изменения как в kadmos (не как
> fr), так и в агентов, чтобы найти хорошее решение.
>
> *EN:* We can revise and extend D-015 and D-033. Numeric numbers on DECISION/INV/etc may be justified in some cases but superfluous in others. Accordingly, we can think in the direction of composite Ids (for example, as in fpf itself), which, among other things, can be expanded into a path to the file in kadmos. Counters will be issued by automation when lynkeus is introduced here on a permanent basis. Regarding B.5.WN: there is a nuance here in that we work in obsidian, and a note is a unit of meaning, yes. But it will be read not only by people but also by agents + kadmos, let's not forget, is an obsidian vault, so we can and should link notes through obsidian links within one kadmos instance, keeping the text coherent. Now links often go in the text in parentheses after the explanation.
> I propose to take this into account and then think about options for changes both in kadmos (not as fr) and in the agents, to find a good solution.

## 3. Orchestrator's reading of those constraints

1. **Identifier rules are open.** D-015's clause "one primary-key timestamp, typed handle in
   `aliases`, no letter sub-ids" may be revised and extended. Numeric counters may stay where they
   earn their place (e.g. decisions) and be dropped where they add nothing. **Composite ids in the
   manner of FPF pattern ids** (`A.15.10`, `C.32.ADR`, `GOALS.7`, `PSDA.1`) are an explicitly
   invited direction, including ids that **expand deterministically into a file path** in the vault.
2. **Counters will be minted by automation** (Lynkeus, once adopted permanently). Do not optimise a
   design around manual `max+1` minting or branch collisions as if they were permanent; do say what
   each option requires of Lynkeus.
3. **D-033 / D-003: which rule the owner reopened.** Closed by § 7: body immutability stays; only
   D-015's identifier clause is open.
4. **Notes are Obsidian notes and units of meaning, read by humans and by agents.** Within one
   kadmos instance, notes are connected by Obsidian links (wikilinks) **woven into the prose so the
   text stays coherent**. The owner observes that links today often trail in parentheses after an
   explanation; the orchestrator reads this as a defect to design away (link in the sentence where the
   thing is named), not as a convention to keep. FPF B.5.WN ("Develop Lines of Thought with Notes",
   FPF-Spec.md line ≈48961) applies with this nuance. Cross-vault and code-to-note links remain
   `kadmos://` links / `ariadne-kadmou[...]` per accepted kadmos D-065.
5. **A product-manager capability stays** (requirements formulation, strategy, metrics). Whether it
   is the current TPM agent, a broader agent, a skill, or a main-session posture is open; a pure
   "spec writer" without authority over content was the worst-supported option in the research.

## 4. Established material (read what your task needs; do not re-research)

- Research report (Russian, ~140 KB at commit `6800482`, which is what the design run read; since the
  trim run the file is an index of the notes): `/home/user/devbox-setup/reports/Specification and ontology in Kadmos.md`
- Research notes, one file per strand, with read/search/recall tags:
  `/home/user/devbox-setup/research_notes/Specification and ontology in Kadmos/`
  (`kadmos_entity_model.md`, `current_agents_and_artifacts.md`, `fpf_patterns.md`,
  `req42_and_requirements_templates.md`, `requirements_as_linked_notes.md`,
  `glossary_ontology_evolution.md`, `identifier_schemes.md`, `product_vs_spec_writer_roles.md`)
- kadmos repository (read-only): `/home/user/kadmos` — `.vault-spec.txtpb`, `standards/`,
  `decisions/`, `graveyard/`, `roadmaps/note-kinds/`, `roadmaps/identifiers/`, `requests/`,
  `templates/`, `vocabulary/`. Accepted decisions that shape the design: D-007 (3–5 concrete cases
  before an abstraction), D-042 (identity and paths permanent), D-043/D-056 (one home per kind),
  D-054/D-064 (landed body immutable, change by successor, burial), D-065 (links: wikilinks inside a
  vault, `kadmos://` by path across vaults, `ariadne-kadmou[<kadmos-link>]` from code; cross-vault
  term registry rejected), D-020 (no manual indexes), D-061 (no tags), D-006/D-013 (Latin aliases,
  English documents), D-015 (see above). The descendant vaults daidalos, apme, nomos are NOT
  available here.
- devbox-setup repository (read-only): `/home/user/devbox-setup` — agents in
  `roles/devbox/files/dot_ai/agents/`, skills in `roles/devbox/files/dot_ai/skills/`
  (`config/SKILL.md` holds the delivery-unit table, stale against D-065).
- FPF (vendored edition; cite ITS ids, several popular FPF terms are retired in it):
  `/home/user/devbox-setup/roles/devbox/files/dot_ai/skills/fpf-thinking/references/`
  - Core: `FPF-Spec.md` (142k lines; lines are long). Never load it whole. Find a pattern with
    `grep -n -E '^## <ID> ' FPF-Spec.md`, list its `###` headings, read Problem frame, Solution and
    Conformance Checklist up to the `<ID>:End` heading. Line numbers in this edition:
    A.1.STM 4203 · A.7 26512 (one-page review at 26850) · A.15.10 33900 · B.5.WN 48961 ·
    B.5.2 52018 (B.5.2.1 NQD 52568) · C.28.CM 72028 · C.32 80231 (C.32.PAD 84139, C.32.ADR 84507) ·
    C.38 87146 · C.39 87367 · C.40 89855 · E.23 123234 · F.9 / F.13 / F.17 / F.18 (term work).
  - DPFs: `DPFs/DECISION-DESIGN-PRINCIPLES-FRAMEWORK.md` (PSDA.*; PSDA.1 at line 462),
    `DPFs/Management DPF Suite/GOAL-CONSTRUCTION-AND-REGULATION-PRINCIPLES-FRAMEWORK.md`
    (GOALS.7 at line 868), `DPFs/Management DPF Suite/STRATEGY-PRINCIPLES-FRAMEWORK.md`
    (STR.18 at line 354).
  - Reading rules: `USING-FPF.md` and `../SKILL.md`.

## 5. Governing method (set by the owner)

Orchestration follows A.15.10 (every handoff carries the question, the method, what is established
vs tentative, the material and the next operation). **A.7 is mandatory for every agent**: keep
description / method / capability / work, role / holder, episteme / carrier, and — for this subject —
note (carrier) / statement (claim) / concept / term (designation) / identifier / path distinct, and
run the A.7 one-page review on your own result before returning it.

1. Goals and their justification — GOALS.7, A.1.STM, C.28.CM.
2. Planning — PSDA, B.5.2, C.40, C.32, C.39, C.38; search for synergy between options so that each
   point yields more advantage and the drawbacks are closed.
3. Candidate review — A.7, STR.18, E.23.
4. Acceptance — A.7, STR.18.

Then the orchestrator presents the top 3 options with advantages and drawbacks to the owner.

## 6. Rules for every agent

- Read-only everywhere except your own output file in
  `/home/user/devbox-setup/research_notes/Kadmos spec design/`. No commits, no edits to kadmos or
  devbox-setup, no installs, no make targets.
- Network reaches only github.com, raw.githubusercontent.com and web search; the research is done —
  work from the material above.
- Apply an FPF pattern by reading its Solution and checklist in the vendored file; cite the id and
  say in one line what it changed in your result. Do not decorate with FPF vocabulary; write the
  result in plain English about kadmos and the agents.
- Mark every statement as fact (with path), research finding (with its read/search/recall tag), or
  your inference. Do not present an inference as settled.
- Show concrete examples: a real-looking note with frontmatter and prose with woven wikilinks, an
  id and the path it expands to, a supersession, a cross-domain homonym.
- Final message to the orchestrator: where the file is, a summary a decision-maker can use, what is
  tentative, what you could not do.

## 7. Owner ruling received after stage 1 (supersedes point 3 of section 3)

Owner, verbatim:
> Неизменяемость остаётся, меняться могут только ссылки на другие заметки для актуализации и
> принятия решения о том, а валидна ли заметка в новом контексте. Т.к. если у нас есть 3 связанные
> заметки, и две из них мы пересмотрели, похоронив старые и создав новые, то встаёт вопрос об
> актуальности третьей заметки.
>
> *EN:* Immutability stays; only the links to other notes may change, to bring them up to date and to decide whether the note is valid in the new context. Because if we have 3 linked notes, and we have revised two of them, burying the old ones and creating new ones, then the question of the currency of the third note arises.

Reading (orchestrator):
- **Body immutability stays** (D-054/D-064). No candidate may rely on in-place edits of a landed
  statement, append-only sections, or version bumps. The earlier uncertainty about D-033 is closed
  in this sense; only the identifier rules (D-015) remain open for extension.
- **The one admitted change to a landed note is its links to other notes**: a link may be updated to
  point at the successor of a note that was superseded and buried. This is an extension of today's
  rule (kadmos does not repoint links in landed bodies; they resolve as `stale`). (corrected by
  review: it takes precedence over D-062 point 3 and D-064 clause 3 — `05_revised_candidates.md § 2.2`)
- **Repointing is not mechanical — it is the occasion of a judgement**: when notes a third note
  depends on have been revised, someone must decide whether the third note is still valid in the new
  context. The owner's case: three linked notes, two are revised (old ones buried, new ones created);
  the question of the third note's currency arises. Every candidate must design this explicitly:
  how the affected dependents are found, who decides (role), what the outcomes are (still valid →
  links repointed, with what trace; no longer valid → successor written; undecided → what state it is
  in meanwhile and how a reader sees it), how the decision is recorded without editing the statement,
  what distinguishes a link in prose from a relation in frontmatter for this purpose, and what
  Lynkeus must detect and enforce (e.g. a landed body diff that touches anything but link targets).
- Treat this as reference scenario **S9** in addition to S1–S8.

## 8. Owner statements on the trim run (after the design run)

Owner, verbatim; the two words in square brackets (kept in the same place in the translation) are
the orchestrator's reading of typos, not the owner's spelling:

> "он заложен в устройство прогона" где? Я хочу его искоренить.
> Ну давай запустим агентов по текущим документам по известному алгоритму только [ревью] сначала, а
> потом уже урезание известным PSDA, B.5.2, C.40, C.32, C.39 и C.38 из fpf-thinking.
> И про F.19, C.11.DUA, C.39.QR, A.15.10, A.6.3.CSC и [NSTD] не забудь при урезании текстов.
>
> *EN:* "it is built into the design of the run" — where? I want to eradicate it.
> Well, let's run the agents over the current documents by the known algorithm, only [review] first, and
> then the cutting with the known PSDA, B.5.2, C.40, C.32, C.39 and C.38 from fpf-thinking.
> And don't forget about F.19, C.11.DUA, C.39.QR, A.15.10, A.6.3.CSC and [NSTD] when cutting the texts.

Orchestrator's reading: review the current documents first; then cut. The first pattern list is for
planning the cut, the second for cutting the texts. "The known algorithm" is `§ 5`.

Earlier owner statements that still bind, in the orchestrator's paraphrase (not quotations): no
artefact may be lost — Git history at commit `6800482` satisfies this, so removed text is not
copied; the owner is partway through `06_acceptance.md` and will send questions later, so that
document's content, the questions V1–V6 and his reading position (`../README.md`) must stay
findable; a new session must be able to resume from the corpus alone.

## 9. Why the design run repeated itself, and the rule for the next run

Kind: the orchestrator's account of its prompts (causes 1–6) and the trim planner's additions (7–9);
a rule is a recommendation, not an owner statement. The counts are of the duplicate clusters the
trim run's reviews found in the research layer, in `00`–`03` and in `04`–`06` plus the README. H =
`git show 6800482:"research_notes/Kadmos spec design/01_goals.md"` lines 397–447.

| # | Cause | Clause | Duplicate clusters explained (research / upstream / downstream) | Rule for the next run |
|---|---|---|---|---|
| 1 | each planner candidate had to be whole; the shared base retold twelve times | H 403–418 | 0 / 37 / 8 | the shared base is written once, before the planners; a candidate states its differences |
| 2 | scenarios walked per candidate | H 413–414; § 6 | 0 / 2 / 1 | one walk per value of the axis the outcome depends on |
| 3 | the synthesis re-described five candidates | `git show 233fcd3:research_notes/_trim/prompts.md` § 19 | 0 / 30 / 3 | a synthesis writes axes, lineage and combinations, and links the rest |
| 4 | the revision was a new self-contained file | `git show 233fcd3:research_notes/_trim/prompts.md` § 22 | 0 / 25 / 11 | a later stage edits the earlier file; Git keeps the old one |
| 5 | reviews quoted; the revision restated every finding | `git show 233fcd3:research_notes/_trim/prompts.md` § 20–22 | 0 / 1 / 10 | a review cites `file § heading`; a finding is one ledger row |
| 6 | acceptance file and README self-contained; hand-backs were summaries | § 6, last rule | 0 / 12 / 25 | entry files route; a hand-back is a path and five lines |
| 7 | research: a report over the notes, a takeaway per section | `git show 233fcd3:research_notes/_trim/prompts.md` § 9 | 4 / 0 / 0 | notes and an index only |
| 8 | parallel agents re-read the same repositories | § 4 | 23 / 1 / 0 | each repository fact gets one home file before parallel work |
| 9 | each agent carried its own legend, pattern trail, self-review, unverified list | § 5; § 6 rules 3, 4; H 418 | 2 / 5 / 4 | one legend and one unverified list per run; one kind line per file |

The reviewers on the set-up:

- Review 1: "No STR.18 or E.23 judgement — the second reviewer's lens."
- Review 2: "Review 1's findings were not available to me, so overlaps and contradictions with them are unresolved."

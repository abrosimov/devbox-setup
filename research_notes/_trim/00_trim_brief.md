# Trim run: brief (read first, every agent)

## Question

The corpus under `/home/user/devbox-setup/research_notes/` and `/home/user/devbox-setup/reports/`
(21 files, ≈220,000 words) answers one question for the owner: how to keep a project specification
as short notes in a kadmos vault, and how to change kadmos and three agents for it. The owner found
it heavily repetitive and wants the repetition **eradicated**: the same candidates, shared base,
scenarios and findings are retold at up to four levels (planners → synthesis → revision →
acceptance), the research report retells the eight research notes, and research strands overlap.
Verbatim duplication is low (≈1.5 % of lines); the repetition is restatement in other words.

Everything is committed (branch `claude/kadmos-spec-design-research`, commit `6800482`), so nothing
is lost by cutting: the originals stay in Git history. `research_notes/README.md` is the entry point
and says where the owner stopped reading.

## Owner statements (verbatim, authoritative)

> "он заложен в устройство прогона" где? Я хочу его искоренить.
> Ну давай запустим агентов по текущим документам по известному алгоритму только [ревью] сначала, а
> потом уже урезание известным PSDA, B.5.2, C.40, C.32, C.39 и C.38 из fpf-thinking.
> И про F.19, C.11.DUA, C.39.QR, A.15.10, A.6.3.CSC и [NSTD] не забудь при урезании текстов.

Orchestrator's reading (two words were typos and are read as marked): review the current documents
first; then cut. Planning of the cut uses PSDA, B.5.2, C.40, C.32, C.39, C.38; the cutting of texts
uses F.19, C.11.DUA, C.39.QR, A.15.10, A.6.3.CSC and NSTD. "The known algorithm" is: goals with
justification (GOALS.7, A.1.STM, C.28.CM) → planning → review (A.7, STR.18, E.23) → acceptance
(A.7, STR.18); A.7 is mandatory for every agent; orchestration follows A.15.10.

Earlier owner statements that still bind: no artefact may be lost (Git history satisfies this — say
so, do not copy); the owner is one third through `Kadmos spec design/06_acceptance.md` (stopped at
section 2.0, "Три написания составного идентификатора", line 137) and will send questions later, so
that document's content, the questions В1–В6 and the reading position must stay findable; a new
session must be able to resume from the corpus alone.

## Receiving uses (what the trimmed corpus is for)

- **U1** the owner chooses among the options and answers the open questions;
- **U2** a new session resumes the work without this conversation;
- **U3** whoever later implements the chosen option in kadmos and in the agents;
- **U4** someone checks why an option was rejected or a claim was made (evidence and rationale);
- **U5** the next design run is set up without repeating this run's defects.

Content that serves none of these is cut. Content that serves one is kept **once**, in one home, and
everything else links to it.

## Where the repetition came from (the orchestrator's own prompts)

1. every planner candidate had to be "whole" — 12 full descriptions, shared base retold per candidate;
2. scenarios S1–S9 walked per candidate instead of once per value of the decision axis they depend on;
3. the synthesis re-described five candidates in full instead of selecting and linking;
4. the revision was written as a new self-contained file instead of a change to the previous one;
5. reviews quoted passages, and the revision restated every finding in a disposition table;
6. the acceptance file and the README were required to be self-contained; each hand-back was a summary.

## FPF locations (vendored edition; lines are long — read by line range, never whole files)

`/home/user/devbox-setup/roles/devbox/files/dot_ai/skills/fpf-thinking/references/FPF-Spec.md`:
A.1.STM 4203 · A.6.3.CSC 18754 · A.7 26512 (one-page review 26850) · A.15.10 33900 · B.5.2 52018 ·
C.11.DUA 60560 · C.28.CM 72028 · C.32 80231 · C.38 87146 · C.39 87367 · C.39.QR 87684 ·
C.40 89855 · E.23 123234 · F.19 135362.
`DPFs/DECISION-DESIGN-PRINCIPLES-FRAMEWORK.md` (PSDA.1 at 462) ·
`DPFs/Management DPF Suite/GOAL-CONSTRUCTION-AND-REGULATION-PRINCIPLES-FRAMEWORK.md` (GOALS.7 at 868) ·
`DPFs/Management DPF Suite/STRATEGY-PRINCIPLES-FRAMEWORK.md` (STR.18 at 354) ·
`DPFs/Narrativization-and-Narrative-Studies-Principles-Framework.md` (NSTD.1 518, NSTD.2 865,
NSTD.3 1128, NSTD.6 2059).
Find a pattern with `grep -n -E '^## <ID> ' <file>`; read Problem frame, Solution, Conformance
Checklist up to `<ID>:End`. Cite the id and say in one line what it changed in your result.

## Rules for every agent in this run (they exist to stop this run repeating the defect)

- **Do not restate.** Never reproduce, quote, summarise or paraphrase content that has a home in
  another file. Refer to it as `file.md § heading` (or `file.md:line`). A reference plus your own
  judgement is the whole of what you write about someone else's text.
- **Write maps and decisions, not accounts.** Tables and short lists; no introductions, no recaps of
  the task, no description of your process, no closing summaries.
- **No self-contained rewrites.** A later stage changes the earlier stage's file in place; Git keeps
  the old version.
- **Working files of this run** go in `/home/user/devbox-setup/research_notes/_trim/` and are
  themselves subject to the same rules; they are scaffolding and will be removed at the end.
- Read-only everywhere except the file(s) your task names. No commits, no pushes.
- A.7 on your own output before returning: note / statement / claim / evidence / example, candidate /
  option / decision, recommendation / authorisation, superseded / wrong / unverified must not be merged.
- Hand-back message: the path and what is in it in five lines or fewer, plus what you could not do.

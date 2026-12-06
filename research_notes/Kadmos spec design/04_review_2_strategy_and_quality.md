# Review 2 of the consolidated candidates: strategy and quality (stage 3 of 4)

Kind: reviewer's findings — a reviewer's judgement of defects under FPF STR.18 and E.23; nothing
here ranks the candidates, rewrites them or authorises anything; a severity is the reviewer's
judgement and a "repair" is a proposal to the author. Use: the rate assumption behind every
cost number of the design (section 0.2), and the findings that still bind a choice (section 1).

Object reviewed: `03_consolidated_candidates.md` (the shared base and the candidates KN, NE, IS,
DF, CP); now `git show 6800482:"research_notes/Kadmos spec design/03_consolidated_candidates.md"`.
Review 1 was not available to this reviewer.

Spent findings: `05_revised_candidates.md § 11` — every `R2-…` id resolves there to its
disposition and the place of the repaired text. The findings kept below still bind; the verdicts
resting on them are in `06_acceptance.md § 1.1`. The review as written:
`git show 6800482:"research_notes/Kadmos spec design/04_review_2_strategy_and_quality.md"`.

**Marks.** `[G]` `01_goals.md` · `[O]` owner statement quoted in `00_owner_brief.md` ·
`[F path]` fact read in a repository in the review session · `[I]` the reviewer's inference ·
`[A]` a number that follows from the rate assumption of section 0.2 and is not a measurement.

**Ids.** KN, NE, IS, DF, CP: `03_design_space.md § 2`. K, G, S, C: `01_goals.md` § 2.1, § 3, § 3,
§ 6; S9: `00_owner_brief.md § 7`. E-n: `04_review_1_distinctions_and_facts.md § 1`. "Flip
condition F-n": `05_revised_candidates.md § 9.2`. LN-n: `05 § 2.8`. N-n: `03_design_space.md § 4`.

## 0. Basis

### 0.1 What I read and what I checked

Three facts not in `04_review_1_distinctions_and_facts.md § 1` (the others checked here are its
E1 and E18):

- `/home/user/kadmos/standards/tooling-boundary.md` and `scripts/README.md` — "Executable vault
  automation belongs to the external `vault-tool`. … Missing behaviour is reported as an
  implementation gap, not prototyped here."
- `/home/user/kadmos/open_questions/.vault-spec.txtpb` — `blocks` exists, `target_kinds {}` empty;
  `OQ` handles have width 3; five `OQ-*` notes exist in the vault; 12 notes lie in `graveyard/`
  against 262 elsewhere.
- `roles/devbox/files/.config/git/hooks/prepare-commit-msg` and the repository's `CLAUDE.md` — the
  playbook already deploys a global Git hooks directory (`core.hooksPath` → `~/.config/git/hooks/`)
  that applies to every repository on the machine.

### 0.2 Rate assumption for cost per change

No rate was measured ([G] U7; flip condition F6 is open). I use one stated assumption and mark
every number that depends on it `[A]`.

*A product in active specification work:* 3 domains, 60 concepts, 120 requirements grouped in
about 25 capabilities, 40 invariants — 220 items. Inbound links: a term is linked by 8 live notes
(a hub term by 40), a requirement by 2 notes and 2 code anchors on acceptance blocks, an invariant
by 2 notes and 1 anchor. *Ten changes a week:* 4 to terms (3 rewords or renames, 1 change of
meaning), 5 to requirements (3 rewords, 2 changes of meaning), 1 to an invariant (meaning). So 6
rewords and 4 meaning changes a week; 44 dependent notes touched, 14 of them needing a judgement;
11 code anchors left on a superseded target, 6 of them after a mere reword.

The conclusions I draw from it are of the kind "this cost is linear in k and is paid by that
role", which hold for any rate; the absolute numbers are illustrations.

---

## 1. Findings

Severity: **blocking** — the candidate cannot deliver a must-goal, or depends on a means known not
to exist; **serious** — changes the comparison or hides a one-way door; **minor**.

### 1.1 Shared base

R2-F1, F4, F5, F6, F7, F9, F10 → `05_revised_candidates.md § 11`.

**R2-F2 — One script is promised for every gap, and it is a second implementation of what the
owner assigned to Lynkeus.** *Shared base. Serious.*
Evidence: the candidates answer every unverified Lynkeus rule with "script"; one `kadmos_note.py`
is asked to show a note, list dependents, print the vocabulary view and its legacy form, resolve
placeholders, derive relation fields, mint against the default branch, renumber, repoint in bulk,
check grammar and read the vault's own directory specs. kadmos places executable vault automation
with the external tool and says missing behaviour is "reported … not prototyped"
`[F standards/tooling-boundary.md]`; the owner: counters are minted by automation "когда lynkeus
будет внедрён сюда на постоянной основе" `[O]`.
STR.18 link: feasible means (a described provider is not an available one; one means promised
many times) and the anti-pattern "treat a useful preparation as adoption". Located cause (E.23):
"the script stands in" is what turns each unverified Lynkeus capability from a risk into a
footnote.
What follows: (a) the largest single piece of new work is in no candidate's cost row; (b) cause K1
is recreated one level down — script rules, Lynkeus rules and the vault spec are three texts, and
the deploy test pins only skill text to the kadmos distribution; (c) nothing says which checker
wins or when the script's checks are deleted once Lynkeus evaluates the same rule: in S5 and S9 a
note may pass one checker and fail the other.
*Now.* The repair is `05 § 2.7`. What binds is the cost with its retirement rule —
a temporary second implementation in every option: `06_acceptance.md § 4`, closing paragraph.

**R2-F3 — "Landing", "the same change set" and the landing gate have no performer on the work
profile, and S9 is never worked on lean.** *Shared base. Serious; it becomes blocking for G8 on the
lean profile if the observation of flip condition F5 fails.*
Evidence: the candidates repoint "in the same change set", let a supersession land "only with its
dependents settled or covered by an open question" and have a guard that "refuses", while noting
as unverified "whether hooks can guard a vault that is another repository on a work machine", where
"its commit is its owner's"; S6 is worked in every candidate as "S1 on lean" only.
STR.18 link: explained way — the outcome ("settled or covered at landing") is named, the step that
obtains it on the profile where the session does not commit is missing. Three further gaps in the
same step `[I]`: a `PreToolUse` hook on Edit/Write does not see a change made through Bash
(`git mv` into `graveyard/`, `sed`), an edit made in Obsidian, or a Codex or Antigravity session;
and after two branches merge (S5), a note written on one branch against an edition the other
branch buried is stale on arrival — the gate must then run on the merged tree, which no role is
given.
What follows in S9 on lean and in S5: stale dependents land unjudged and uncovered; "undecided is
derived from the stale link" then means "unnoticed" for as long as nobody runs the report.
Repair proposed: define "landed" as "present on the default branch of the vault's own repository"
and name, per profile, who lands and who runs the gate; move guard and gate to a Git `pre-commit` /
`pre-merge-commit` hook in the directory the playbook already deploys (section 0.1). That the Git
hook suffices is my inference; it should be the first form tested for F5.
*Now.* The repair is `05 § 2.6`, "Landing and the gate, per profile". What binds: the hook on an
external vault is unverified, and "landed" presupposes that the vault is a Git repository —
`06_acceptance.md § 1.3`, В6 in `06 § 5`.

**R2-F8 — The same holders are promised several times.** *Shared base. Serious.*
Evidence: read from the candidates' agent tables, one main session (one context window)
orchestrates the run, relays the modeller's stop-list, the expert's verdicts and the checker's
findings, lands every open question and its answer, and writes the drafts of agents without a
write tool; where it also holds product judgement it writes goals and requirements, enforces on
itself the rule that a challenge run precedes acceptance and judges S9 for every requirement and
goal — nine claims; on lean it is also the engineer. A `domain_modeller` run (a fresh subagent,
no memory) authors its kinds, weaves term links into other roles' unlanded notes, judges S9 for
its kinds, sweeps a domain and carries two migration steps. The owner answers product questions,
receives S9 verdicts "that need the owner" (who decides that they do was not said), decides the
reword shortcut once and commits the vault on a work machine.
STR.18 link: "Separate statements that each initiative is affordable can conceal the same
specialist or resource being promised several times."
What follows in S1 followed by S9 on lean: one context holds the owner dialogue, the drafts, the
relays and 8 judgements for a change of an ordinary term — 40 for a hub term `[A, section 0.2]`;
the candidates count sessions (C13), not what one session must hold.
*Now.* The counts per arrangement and the rule for which verdict reaches the owner are in
`05 § 3` and `05 § 2.6`. What binds is a drawback of each arrangement: `06_acceptance.md § 1.2`.

### 1.2 KN — Kept numbers

R2-F12 → `05_revised_candidates.md § 11`.

**R2-F11 — KN's one load-bearing means is the one the owner said comes later, and KN multiplies
the exposure meanwhile.** *KN. Serious.*
Evidence: KN needs a mint at landing "for every new kind, with a provisional handle on the branch
rewritten at landing — load-bearing, and with no stand-in across branches"; "every change mints".
STR.18 link: feasible means, and commitment before the enabling condition. `[A]` 10 handles a week
are minted by a hand-run script against the default branch, in the period when the first
specification notes of a project are written and no Lynkeus runs. What follows in S5: the recorded
`TASK-00080` defect recurs for every new kind.
Smallest repair within KN: none that keeps `HANDLE-slug` basenames (N10). A bounded one: KN is
adopted for a kind only after the landing-time mint is observed working.
*Now.* A drawback of option 1 and its unverified dependency: `06_acceptance.md § 1.1` (row KN),
flip condition F1.

**R2-F13 (KN part) — A repoint in KN cannot be reviewed by eye.** *KN. Minor.* A repoint replaces
one handle by an unrelated one (`TERM-007-…` by `TERM-031-…`); that 031 succeeds 007 is knowable
only from frontmatter or the tool, where an edition suffix is visible in the diff. Before Lynkeus
the correctness of every S9 edit rests on the hook. No repair inside KN.
*Now.* A drawback of option 1: `06_acceptance.md § 3`, row C4.

### 1.3 NE — Named editions

R2-F15, F16 → `05_revised_candidates.md § 11`.

**R2-F14 — The challenge that gives the main session its independence is enforced by the main
session.** *The posture arrangement (A1 in `05 § 3`), which NE carried as written. Serious.*
Evidence: "the challenge is a condition, not an option" is a rule of the command, left to a named
role and checked by nothing; the candidate's own drawback: "independence rests on a command rule".
STR.18 link: explained way (the checker and the checked are one holder) and feasible means
(R2-F8: nine claims on that holder). What follows in S1 and S6: under context pressure the rule is
the first to go, and nothing shows that it went.
*Now.* The fact was made observable (`05 § 3`, row "Independent challenge"); that one holder
enforces it on itself stays a drawback of A1: `06_acceptance.md § 1.2`.

**R2-F17 — The grammar is a one-way door that hangs on a ten-minute test not yet made.**
*NE, IS, DF, CP. Serious as an ordering matter, not as a defect of content.*
Evidence: the candidates' own failure line — Obsidian mishandling the identifier's characters in
a basename — and their own test: "a scratch vault with six files; ten minutes by hand". A landed
path is permanent (D-042). Repair: none in the text; the test precedes any decision.
*Now.* A condition of options 2 and 3: `06_acceptance.md § 1.1` (row NE-w, condition 2), step 1
of `06 § 4`.

### 1.4 IS — Items and statements

R2-F20, F21, F22 → `05_revised_candidates.md § 11`.

**R2-F18 — A root carries prose that can never be reworded.** *IS. Serious; no repair within the
candidate that does not trigger its own "fails if".*
Evidence: as written, a root's body is "the need in a few sentences: who lacks what, why it
matters"; "a root's identifier never changes"; "a changed *need* is a new item"; the evolution
table has rows for statements only. A root is a landed note; its body is immutable; it has no
edition, so a clearer wording, a corrected fact or a goal link that must move has no carrier
except "new item", which breaks every link the root exists to keep stable.
E.23: located cause — the root is at once the identity carrier and a statement.
Repairs and what each costs: (a) a root holds no claim — then it is the "empty stub" of the
candidate's own failure line and the "hand-kept pointer" planner C set aside under D-020; (b) the
need moves into the statement — then the root's "product framing" reason is gone.
*Now.* The revision took (a) and (b) together (`05 § 5.3`); the resulting note that states
nothing is a basis of the verdict on IS′: `06_acceptance.md § 1.1`.

**R2-F19 — IS makes the unjudged dependent the quiet default.** *IS. Serious.*
Evidence: "Its body links are untouched and still correct, because they name items"; "a reader in
Obsidian who follows a body link lands on the item and its current statement and learns of the
doubt only from the dependent's properties"; the candidate's drawback "the doubt on a dependent is
quiet".
STR.18 link: worthwhile contribution — the owner's ruling makes the repoint "the occasion of a
judgement" (`00_owner_brief.md § 7`); IS removes the visible occasion from the prose and keeps it
in a list. On cause K6 it removes the sight of staleness, not staleness. Combined with R2-F3 the
reader is shown the new definition under a sentence nobody re-read.
What follows in S9: the fixture's requirement reads as current from the moment the new definition
lands, before the product role has judged it. The quietness is intrinsic.
*Now.* A basis of the verdict on IS′: `06_acceptance.md § 1.1`.

### 1.5 DF — Domain folders

R2-F23, F24 → `05_revised_candidates.md § 11`.

**R2-F25 — DF closes more later moves than any other candidate, and its D-007 position is the
reverse of the rule.** *DF. Serious (one-way doors).*
Evidence: the candidate's own words — "one general kind over four sorts of statement is itself
the abstraction D-007 warns about"; "moving a statement to another domain is … a new item"; "a
re-cut of domains re-identifies every statement that moves"; `term` and `vocabulary/` (D-005,
accepted) stay "declared, unused".
Once notes land in one folder per domain under one subtype: splitting the kind later cannot move
them to typed homes (D-042); a re-cut of domains breaks every identifier; descendants that keep
invariants or glossary entries as kinds of their own would be offered a form that merges what
they separate. No repair within the candidate — these are what DF is.
*Now.* A basis of the verdict on DF′: `06_acceptance.md § 1.1`.

**R2-F26 — The agent arrangement attached to DF is not DF's.** *DF. Serious.* The part repaired —
the arrangement detached from the vault form — is in `05_revised_candidates.md § 11`. The part
that binds: the merged-analyst arrangement deploys a product agent on the lean profile, where
`technical_product_manager` is excluded by a deliberate setting `[F core.yml:153-174]`.
*Now.* A condition on arrangement A3: `05 § 3`, row "Lean profile"; `06_acceptance.md § 1.2`.

### 1.6 CP — Capability passages

R2-F30 → `05_revised_candidates.md § 11`.

**R2-F27 — CP does not deliver "one checkable demand per note" nor a per-demand state, and its own
S1 fixture shows it.** *CP. Blocking against G4 and against the owner's "в формате коротких
заметок" as those are written; only the owner can lift it.*
Evidence: "one unsettled demand keeps the passage `proposed`"; the worked passage is
`status: proposed` because an open question concerns the window of its first demand, while its
second demand (the destination, settled by a decision) reads as proposed with it. G4: "A reader of
one requirement note sees one checkable demand" `[G]`; the bound is seven demands and about
eighty lines; the candidate: "A passage is not a short note".
What follows in S1: a planner or engineer cannot tell from the note which demands may be built.
Repair within CP: none (N6 is its defining cost). What CP uniquely contributes — a capability read
as one connected text — may be obtainable in the other forms as a *generated reading view* over
atomic notes, the way the vocabulary view is generated; that is my inference and was not tried.
*Now.* The basis of the verdict on CP′ and an owner question (Q-E in `05 § 9.3`):
`06_acceptance.md § 1.1`.

**R2-F28 — Every edition of a passage creates work in the product's code, done by another role.**
*CP. Serious; intrinsic.*
Evidence: as written, every link and code anchor into a passage, to any key, is stale after any
edition, and "code must be edited for each". `[A]` a passage of five demands has about 10 inbound
note links and 10 code anchors; five requirement changes a week in separate passages are about
100 edits, half of them commits in the product repository; NE pays about 55 with 11 in code.
Batching lowers the count only when changes fall in one capability.
*Now.* The code half was removed for unchanged keys (`05 § 5.5`, "Cost of a change"); the note
links remain a drawback of CP′: `05 § 5.5`, "Drawbacks that remain".

**R2-F29 — "No counter and no minting" hides a writer-kept counter with the hazard the study set
out to remove.** *CP. Serious.*
Evidence: as written, a key is "local to the passage item, next unused, by the writer", and "a
retired key is never used again"; in S5 both branches create the same next edition — "a Git
conflict, resolved by hand into one edition". Two branches each take `^req-3` for different
demands and each writes tests anchored on it; the conflict is loud, but whoever merges must
renumber one demand and edit that branch's code anchors, and "next unused" requires reading every
buried edition. A passage is also a shared file for up to seven demands, so parallel work on one
capability always conflicts — cause K2 at a smaller size.
*Now.* Keys are issued by the script (`05 § 5.5`); the contention remains a drawback of CP′:
`05 § 5.5`, "Drawbacks that remain".

---

## 2. Per candidate

The chains, door lists and costs of this section described the forms before the revision.

### 2.1 KN

→ `05_revised_candidates.md § 5.1`; `06_acceptance.md § 2`, Вариант 1.

### 2.2 NE

→ `05_revised_candidates.md § 5.2`; `06_acceptance.md § 2`, Вариант 2, Вариант 3.

### 2.3 IS

→ `05_revised_candidates.md § 5.3`.

### 2.4 DF

→ `05_revised_candidates.md § 5.4`.

### 2.5 CP

→ `05_revised_candidates.md § 5.5`.

## 3. Across candidates

### 3.1 The three things the planners flagged

→ `06_acceptance.md § 3`, the note under the table (what holds at any rate);
`05_revised_candidates.md § 3` (the arrangement belongs to no form).

### 3.2 Jointly defensible and dominated, after repair

→ `06_acceptance.md § 1.1`; the two claims of this section that the revision did not take whole:
`05_revised_candidates.md § 11`.

### 3.3 What falls and what stands when a premise changes

→ `05_revised_candidates.md § 9.2`.

### 3.4 Preparations and one-way doors, ordered

→ `06_acceptance.md § 4`.

## 4. Proposed order of commitment (common to all five)

→ `06_acceptance.md § 4`.

## 5. Cheapest observations that would most change the comparison, in order

→ `05_revised_candidates.md § 9.2` (each condition with its test); `06_acceptance.md § 4`, step 1.

## 7. What I could not assess

→ `06_acceptance.md § 6`. The observation that the two reviews were written without sight of
each other: `00_owner_brief.md § 9`.

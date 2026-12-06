# Review 2 of the consolidated candidates: strategy and quality (stage 3 of 4)

Object of review: `03_consolidated_candidates.md` (the shared base and the candidates KN, NE, IS,
DF, CP). Lens: FPF STR.18 (the chain *strategic question → worthwhile contribution → explained way
→ feasible contributions and means → justified choice and commitment → realization, use and
renewed questions*) and E.23 (observed defect → located cause → targeted change → re-check), with
A.7 applied to my own text. Distinctions in depth and conformance with the repositories belong to
review 1 and are touched here only where they change a strategic or quality finding.

Nothing here ranks the candidates for the owner, rewrites them or authorises anything. A severity
is my judgement of a defect; a "repair" is a proposal to the author; the "order of commitment" in
section 4 is a proposal to the acceptance stage and the owner.

**Marks.** `[C L<n>]` text of `03_consolidated_candidates.md` at that line · `[G]` `01_goals.md` ·
`[B]` `00_owner_brief.md` · `[O]` owner statement quoted there · `[F path]` fact I read in a
repository in this session · `[I]` my inference · `[A]` a number that follows from my stated rate
assumption (section 0.2) and is not a measurement.

**What each pattern changed in this review.**
- STR.18 (Solution, 4.1, checklist, anti-patterns read at lines 382–451 of the Strategy framework)
  — made me ask of each mechanism which named reader it changes something for; count simultaneous
  claims on the main session, the modeller and the owner; add the missing smaller alternative;
  separate one-way doors from preparations; and trace, per changed premise, what falls and what
  stands.
- E.23 (Problem frame, 4.1 steps 1–10, 4.3, 5.1, checklist read at 123240–123813) — every finding
  has an observable defect, the construction that causes it, the smallest change and the scenario
  on which the re-check is made. Its section 5.1 ("improve the way further improvements are
  obtained") is the source of finding R2-F6: the design is itself a practice that needs a signal
  when it is not working.
- A.7 (one-page review at 26850) — section 6.

## 0. Basis

### 0.1 What I read and what I checked

Read in full: the brief, the goals file, the consolidated candidates. Spot-read: planner D lines
190–197 and 640–647 (work-machine vault). Checked in the repositories:

- `/home/user/kadmos/standards/landed-note-lifecycle.md:29-41` — a landed note may change in three
  ways only: **frontmatter** under its directory spec, **location** on retention change (a retained
  note keeps its file name), and **link targets that follow a moved note**.
- `/home/user/kadmos/standards/tooling-boundary.md` and `scripts/README.md` — "Executable vault
  automation belongs to the external `vault-tool`. … Missing behaviour is reported as an
  implementation gap, not prototyped here."
- `/home/user/kadmos/open_questions/.vault-spec.txtpb` — `blocks` exists, `target_kinds {}` empty;
  `OQ` handles have width 3; five `OQ-*` notes exist in the vault; 12 notes lie in `graveyard/`
  against 262 elsewhere.
- `/home/user/devbox-setup/roles/devbox/defaults/main/core.yml:153-174` — the lean exclude list
  holds `technical_product_manager`, `architect`, `implementation_planner` and the engineers;
  `domain_expert`, `domain_modeller`, `consistency_checker`, `statement_checker` are deployed on
  lean.
- `roles/devbox/files/dot_ai/agents/consistency_checker.md:2-8` — it is the *agent-and-skill
  library* auditor, model `sonnet`, tools `Read, Grep, Glob, Bash`.
- `roles/devbox/files/.config/git/hooks/prepare-commit-msg` and the repository's `CLAUDE.md` — the
  playbook already deploys a global Git hooks directory (`core.hooksPath` → `~/.config/git/hooks/`)
  that applies to every repository on the machine.

### 0.2 Rate assumption for cost per change

No rate was measured ([G] U7; [C L1624] F6 is open). I use one stated assumption and mark every
number that depends on it `[A]`.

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

**R2-F1 — The comparison has no smaller alternative; its reference point (KN) is not small.**
*Shared base, all five. Serious.*
Evidence: "KN is the reference because it changes least in kadmos" `[C L1600]`. Yet KN carries a
`lineage` field, four S9 fields, script-derived relation fields, a placeholder resolver, a script
with at least eight subcommands, two hooks and LN1–LN6 `[C L287, L292-297, L338-345]`. The goals
file says the failures behind three goals are "what the structure permits; no artifact showing
them was examined" `[G §2 registration warning, K3, K2, K14]`.
STR.18 link: justified choice — "Compare the assembled account with its serious alternative at the
same scope. Retaining current work, making a smaller commitment or stopping can be adequate
alternatives." Neither "today's handles plus the missing kinds and nothing else" nor "only repair
K1 and the agents' target directory" is on the table, so every "buys / pays" line of section 8 is
measured from a point that already contains most of the machinery.
What follows: the owner cannot see what the shared machinery itself costs, nor which candidate
features are answers to observed failures (K1, K5, K7, the daidalos stale tests) and which to
structural possibilities.
Smallest repair: one reference row **K0**, not a sixth candidate: M0 corrections + kinds for
requirement, invariant, domain and a reworked `term` under today's handle rule + the prose-link
standard (B1) + the repoint rule (B8) + the S9 procedure done by hand, with no derived fields, no
placeholder, no record kind. State per base element (B1–B18, Y3–Y12) which cause of `[G §2.1]` it
removes and whether that cause is recorded or inferred; restate section 8 against K0.
Re-check: S1, S2 and S9 worked once on K0 with the same counts as section 7.

**R2-F2 — One script is promised for every gap, and it is a second implementation of what the
owner assigned to Lynkeus.** *Shared base. Serious.*
Evidence: "A script and a write-time hook stand in for Lynkeus" `[C L120]`; the "Stand-in" column
answers every N row with "script" `[C L147-157]`; the same `kadmos_note.py` is asked to `show`,
list `dependents`, print `vocab` and `vocab --legacy`, resolve `[[?word|word]]`, derive relation
fields, mint against the default branch, `renumber`, repoint in bulk, check grammar and read the
vault's own directory specs `[C L171-180, L258, L273, L546, L628, L1451]`. kadmos places executable
vault automation with the external tool and says missing behaviour is "reported … not prototyped"
`[F standards/tooling-boundary.md]`; the owner: counters are minted by automation "когда lynkeus
будет внедрён сюда на постоянной основе" `[O]`.
STR.18 link: feasible means (a described provider is not an available one; one means promised
many times) and the anti-pattern "treat a useful preparation as adoption". E.23 step: located
cause — "the script stands in" is what turns each unverified Lynkeus capability from a risk into a
footnote in all five candidates.
What follows: (a) the largest single piece of new work is in no candidate's cost row (C8 counts
"1 skill"); (b) cause K1 is recreated one level down — script rules, Lynkeus rules and the vault
spec are three texts, and the deploy test pins only skill text to the kadmos distribution
`[C L119]`; (c) nothing says which checker wins or when the script's checks are deleted once
Lynkeus evaluates the same rule. In S5 and S9 a note may pass one checker and fail the other.
Smallest repair: split the script's functions into *reading* (show, dependents, vocab — needed
whatever Lynkeus does), *bridging* (`--legacy`, removed at M7) and *standing in* (mint, renumber,
derive, grammar, body-diff guard). For each stand-in function name the Lynkeus rule that retires
it and the test that fails when both exist; put the script's size in C8 and C10 for every
candidate; mark per candidate which stand-in function is load-bearing (KN: mint; CP: bulk repoint
and paragraph comparison; IS: `as_of` fill; NE and DF: none before the first parallel branch).
Re-check: S5 without Lynkeus, then with it.

**R2-F3 — "Landing", "the same change set" and the landing gate have no performer on the work
profile, and S9 is never worked on lean.** *Shared base. Serious; it becomes blocking for G8 on the
lean profile if observation F5 fails.*
Evidence: the reword shortcut repoints "in the same change set" `[C L111]`; "a supersession lands
only with its dependents settled or covered by an open question" `[C L173]`; the landed-body guard
"refuses" `[C L120]` with the note "`[U]` whether hooks can guard a vault that is another
repository on a work machine"; "On a work machine the vault is another repository and its commit
is its owner's" `[C L800-801]`; planner D: "on a lean machine a specification note is *not* in the
branch's commit" (D L193-196). S6 is worked in every candidate as "S1 on lean" only
`[C L488, L800, L1084, L1344, L1548]`.
STR.18 link: explained way — the outcome ("settled or covered at landing") is named, the step that
obtains it on the profile where the session does not commit is missing. Three further gaps in the
same step `[I]`: a `PreToolUse` hook on Edit/Write does not see a change made through Bash
(`git mv` into `graveyard/`, `sed`), an edit made in Obsidian, or a Codex or Antigravity session;
and after two branches merge (S5), a note written on one branch against `…~1` can be stale on
arrival because the other branch buried `~1` — the gate must then run on the merged tree, which no
role is given.
What follows in S9 on lean and in S5: stale dependents land unjudged and uncovered; "undecided is
derived from the stale link" `[C L173]` then means "unnoticed" for as long as nobody runs the
report.
Smallest repair: define "landed" as "present on the default branch of the vault's own repository"
and name, per profile, who lands and who runs the gate. Consider moving the landed-body guard and
the gate from a Claude Code hook to a Git `pre-commit` / `pre-merge-commit` hook in the directory
the playbook already deploys for every repository `[F roles/devbox/files/.config/git/hooks/;
CLAUDE.md "core.hooksPath"]` — it runs for any writer (session of any engine, the owner in
Obsidian), for Bash-made changes and for an external vault, and it is not a pipeline hook. That it
suffices is my inference; it should be the first form tested in F5. Work S9 once on lean and S5
once with a supersession on one branch and a new dependent on the other.

**R2-F4 — A code anchor after a mere reword has no defined state and no counted cost.**
*KN, NE, DF, CP; IS for acceptance-block anchors. Serious.*
Evidence: acceptance cases end in a block id and tests cite the block `[C L98]`; notes are repointed
by the rewording role in the change set, "*Code* is not a note: an anchor is changed by an ordinary
code change by the file's owner" `[C L110]`; the buried note declares `code_follows` ("the anchor
is work to do") or `anchors_kept` ("the anchor is true as it stands"), "an anchor on a buried note
with neither is a defect" `[C L178]`. Section 7 counts code edits per change only for CP
`[C L1582]`.
E.23 step: observed defect — after `change: reword` neither declaration fits: there is no work to
do in the implementation and the anchor is not kept on purpose; the anchor's path
(`…/requirements/REQ-12~1.md#^a2`) has simply stopped existing because burial moved the file.
What follows in S2 `[A]`: 6 anchors a week go dead for no reason a developer cares about; either
the product repository takes a stream of commits caused by spec rewording, made by a different
role from the one that reworded, or a standing population of dead anchors makes "stale" say
nothing — cause K6 again ("kept on purpose and forgotten look the same" `[G K6]`). IS escapes only
for anchors on a whole requirement, and its own finding N3 says the normal test anchors a block
`[C L192]`.
Smallest repair: a third state, reported and not stored: an anchor whose target reaches the live
edition through `reword`-only successors is reported "current by reword" by the tool and needs no
code change (the reference stays loud because it still names the old edition; the report says
why); count code edits per change for all five in section 7.
Re-check: S2 step one, per reference type, in each candidate.

**R2-F5 — The premise "frontmatter of a landed statement note may be written after landing" is
load-bearing in four candidates and is asked of the owner only for one family of fields.**
*Shared base; KN, CP, IS most. Serious.*
Evidence: the owner — "меняться могут только ссылки на другие заметки" `[O, B §7]`; kadmos today
— frontmatter may change `[F landed-note-lifecycle.md:31]`. N2 treats this as the owner's call
for designations only and says "No consolidated candidate relies on it" `[C L191]`; Q3 asks about
designation fields only `[C L1647]`. But after landing the candidates also write: `confirmed_under`
(a link *added*, KN and CP `[C L320, L1428]`), `pinned_to` / `keeps` (added), `code_follows` and
`anchors_kept: <reason>` (text on a buried note `[C L178]`), the derived relation fields
(repointed), and in IS "`aliases` [id, Latin labels mirrored from the live definition]" on the
concept root `[C L874]` — an edit of non-link frontmatter on every rename, although the evolution
row says "root unchanged" `[C L899]`.
STR.18 link: selective return. If the owner reads his ruling as "nothing but link targets changes
in a landed note, frontmatter included": KN's and CP's verdict record falls (it is an added
entry); the reason text of `anchors_kept` falls; IS's alias mirror falls; declared pins fall in
all five. NE's record note, DF's answer note, IS's `as_of` repoint and every body repoint stand.
Smallest repair: replace Q3 by the wider question — "which frontmatter fields of a landed note of
a statement kind may be changed, and which added, after landing?" — and give per candidate a list
of post-landing frontmatter writes in four classes: link repointed to a successor / link added /
text added / lifecycle fields kadmos already edits. For IS state how alias completion reaches a
root when the labels live only on the definition (it then offers the definition, which is the
target IS forbids in bodies — see R2-F13).
Re-check: S3 rename and S9 "holds" under both readings.

**R2-F6 — The design has checks on form and no loop that tells the owner the form is not
working.** *Shared base, all five. Serious.*
Evidence: each candidate has a "Fails if" line (e.g. "writers label meaning changes as rewords"
`[C L821]`; "passages grow past the bound" `[C L1564]`; "roots are written as empty stubs"
`[C L1102]`; "chains grow long enough that walking them is the normal way to read" `[C L505]`) and
none names the observation that would show it, who makes it, or when. The auditor "lists
contradictions, forbidden or former words in use, unsettled dependents" `[C L122]` when started;
nothing starts it.
E.23 step: section 5.1 — changing an instruction, using the changed way, and obtaining better
further work are three results; only the first is designed. First signals, all derivable from the
vault with no stored index (D-020 safe) `[I]`: number and age of live statement notes with a link
to a buried note; number and age of open questions whose `blocks` is non-empty; share of
successors labelled `reword`; share of links failing the B1 pattern in notes landed this month;
forbidden or former words in live notes; ids in bodies or commit messages that resolve to nothing
(invented); how often `show` is asked for a buried id.
What follows `[A]`: 14 judgements a week arrive; the gate is satisfied by filing an open question,
so the backlog moves into `blocks` lists and stays there; nobody is named to drain it or to notice
that it grows.
Smallest repair: one derived report with those counts; a named reader and moment (the session that
opens specification work shows it to the owner before anything else); per candidate one number
attached to each "Fails if" line at which the form is reconsidered. This is a report and a rule in
the skill, not a new kind.
Re-check: replay the S9 fixture with the judgement of the invariant left undecided for a month and
show where that becomes visible and to whom.

**R2-F7 — The reword shortcut lets the role that benefits certify its own label.**
*Shared base; CP in a stronger form. Serious.*
Evidence: `change` is "asserted by the author role (a judgement, not a check)" `[C L108]`; a
`reword` lets "the role that reworded" repoint all dependents "without a per-note judgement"
`[C L111]`; in CP the same key in the successor means the same statement and "the script can
compare bytes, not meaning" `[C L1432-1433]`.
STR.18 link: explained way — the step "a reword really is one" has no second holder; E.23:
"Goodharted pass" — the cheapest path through S9 (no judgements, no record, no owner) is opened by
one word the writer chooses. Q4 `[C L1648]` asks the owner whether a judgement is wanted after a
reword, which is a different question from who confirms that it was a reword.
What follows in S2/S9: a change of meaning labelled `reword` repoints k dependents silently and
leaves no stale link to find — the one failure the owner's ruling was written against.
Smallest repair, at no new kind: every `reword` successor with dependents is listed in the
auditor's next run together with the byte difference of the two editions, and the author role of
any dependent may reject the label, which turns the repoint into an ordinary S9 judgement. In CP
the same list per key.
Re-check: S2 with the second step (meaning) mislabelled.

**R2-F8 — The same holders are promised several times.** *Shared base; NE and DF most. Serious.*
Counts of simultaneous claims, read from the agents tables `[C L349-358, L634-647, L939-947,
L1204-1213, L1446-1452]` and the base:

| Holder | Claims | Where it is highest |
|---|---|---|
| **Main session** (one context window) | orchestrates the run; relays the modeller's stop-list, the expert's verdicts and the checker's findings; lands every open question and answer note; writes the drafts of agents without a write tool (`architect`) — in all five. In NE also: holds product judgement in both profiles, writes goals and requirements, enforces on itself the rule that a challenge run precedes acceptance, judges S9 for every requirement and goal, lands the revalidation note. On lean in all five it is also the engineer. | NE: 9 claims; every candidate's lean profile: 8–9 |
| **`domain_modeller`** (a fresh subagent per run, no memory) | authors term, invariant, domain (and mapping); weaves term links into other roles' unlanded notes; judges S9 for all of its kinds; does the "domain sweep" (which needs a domain's live notes loaded, against "never a whole home" `[C L121]`); carries migration steps M4 and M6. In DF and CP also the challenger of every demand. | DF, CP: 7 claims |
| **Owner** | answers product questions; receives S9 verdicts "that need the owner" (who decides that they do is not said `[C L110]`); decides the reword shortcut once; commits the vault on a work machine; in DF finds S9 traffic among his open questions | DF |
| **`consistency_checker`** | its present job (the agent and skill library) and a new one (a product's vault) under one file — "exists, deployed on lean, has no write tool" `[C L176]`; it has `Bash` `[F]` | all five equally |

STR.18 link: "Separate statements that each initiative is affordable can conceal the same
specialist or resource being promised several times."
What follows in S1 followed by S9 on lean: one context holds the owner dialogue, the drafts, the
relays and 8 judgements for a hub-term change; the candidates count sessions (C13), not what one
session must hold.
Smallest repair: add to C13 "notes and judgements held by the main session in S1 and in S9, per
profile"; state the rule for which verdict goes to the owner (for instance: a "holds" on an
accepted requirement after a `meaning` change of something it uses is shown to him in one batch);
count the vault auditor as a new role description in C8 for all five.

**R2-F9 — Derived relation fields (Y3) are a mechanism whose recipient is not shown.**
*Shared base, all five. Serious for cost, since it doubles every repoint.*
Evidence: "the script derives the frontmatter relation fields from the body links by the kinds of
both ends; Lynkeus checks the fields as typed edges" `[C L171]`; "every `target_kinds {}` in kadmos
is empty" `[C L150]`; "body target and mirror field move together" `[C L320]`; a new rule "mirror
fields equal body links" appears in every candidate's Lynkeus list `[C L343, L627, L1182]`; the
kadmos distribution admits no community plugin `[F scripts/README.md]`, so nothing queries
properties.
STR.18 link: worthwhile contribution — for which named reader does the stored copy change
anything? A human reads the prose; a session reading raw text gets each target twice (in the
worked notes the frontmatter is as long as the body, and for term notes longer `[C L421-455]`);
the script that derived the field can classify the body links again whenever asked. The one
recipient is a typed-edge check in Lynkeus that nobody has seen used. Costs are certain: k extra
edits per repoint, one new agreement rule, one more thing that disagrees when a note is edited
outside the script.
Smallest repair: keep stated fields for same-kind relations (`refines`, `broader`, `part_of`,
`distinct_from`, succession); compute cross-kind relations from body links on demand; add stored
mirrors only when Lynkeus is known to check typed targets and something reads them (a preparation
that can be adopted later without touching landed bodies, since frontmatter may be added).
Re-check: G4 "by links he can follow and a checker can verify" on S1 with the computed form.

**R2-F10 — The worked notes pass the strip-brackets test and still show three unstated rules for
what the display text is.** *Shared base. Minor.*
Evidence, identical in all five examples: a noun phrase naming the concept
(`[[…|the account]]`), a whole clause stating the target's claim
(`[[D-012-…|a refund always returns to the paying instrument]]`), and a predicate that does not
name the target at all (`Whether annual plans get the same window [[OQ-007-…|is still open]]`)
`[C L395-415]`. B1 says the link "sits on the words that name the linked thing" `[C L97]`; the
third form fails that sentence while passing checks (a)–(c) of G1. A pattern check cannot tell the
three apart, so "link-placement patterns" in the stand-in `[C L120]` checks less than B1 states.
Repair: state in the standard which forms are right for which target kind (concept: the naming
words; decision: its claim; open question: the question's words) and correct the fixture.

### 1.2 KN — Kept numbers

**R2-F11 — KN's one load-bearing means is the one the owner said comes later, and KN multiplies
the exposure meanwhile.** *KN. Serious.*
Evidence: "LN6 for every new kind, with a provisional handle on the branch rewritten at landing —
load-bearing, and with no stand-in across branches" `[C L339-341]`; "Every change mints"
`[C L501]`; without it "the duplicate waits for an audit" `[C L487]`.
STR.18 link: feasible means, and commitment before the enabling condition. `[A]` 10 handles a week
are minted by hand-run script against the default branch, in the period when the first
specification notes of a project are written and no Lynkeus runs. What follows in S5: the recorded
`TASK-00080` defect recurs for every new kind.
Smallest repair within KN: none that keeps `HANDLE-slug` basenames (N10). A bounded one: KN is
adopted for a kind only after the landing-time mint is observed working (order of commitment,
section 4).

**R2-F12 — The placeholder that hides the handle is an unexplained step.** *KN (load-bearing); NE,
IS, DF, CP where they use Y4. Serious for KN, minor elsewhere.*
Evidence: "The writer types `[[?account|the account]]`; the script resolves the word against the
vocabulary of the note's domain … or refuses when the word has no entry or two" `[C L292-294]`.
Missing: when the script runs and who invokes it (a session that forgets leaves a broken link; a
human in Obsidian sees an unresolved one); how "a refund", "accounts", "refunded" are matched to
`preferred: "refund"` (inflection is unspecified); what the writer does on refusal.
What follows in S1 and S6: with a mute handle and no working resolver, the writer copies
`TERM-007-account-billing` from a listing — the lookup the candidate promised to remove; a guessed
number resolves to a real, wrong note (T10, `[C L500]`).
Repair: state the invocation point (the same pre-commit check of R2-F3 refuses a remaining `[[?`),
the matching rule (exact match against `preferred` and `admitted` after a stated normalisation,
otherwise refuse) and count refusals in the report of R2-F6.

**R2-F13 (KN part) — A repoint in KN cannot be reviewed by eye.** *KN. Minor.* A repoint replaces
`TERM-007-account-billing` by `TERM-031-account-billing` `[C L467]`; that 031 succeeds 007 is
knowable only from frontmatter or the tool, where NE's `~1` → `~2` is visible in the diff. Before
Lynkeus the correctness of every S9 edit rests on the hook. No repair inside KN; a cost to state
in C4.

### 1.3 NE — Named editions

**R2-F14 — The challenge that gives the main session its independence is enforced by the main
session.** *NE. Serious.*
Evidence: "*The challenge is a condition, not an option*: `/techne-spec` does not offer a
requirement for acceptance … until a challenge run on it has returned — a rule of the command,
left to a named role, not checked by Lynkeus" `[C L644-647]`; drawback "independence rests on a
command rule" `[C L817-818]`.
STR.18 link: explained way (the checker and the checked are one holder) and feasible means
(R2-F8: nine claims on that holder). What follows in S1 and S6: under context pressure the rule is
the first to go, and nothing shows that it went.
Smallest repair without changing the arrangement: make the fact observable — the acceptance step
shows the owner the challenge record or the words "no challenge run", and the report of R2-F6
counts accepted requirements landed without one. A larger repair is the *manager* wrapper on full,
which the candidate itself calls a coherent swap `[C L527-528]`; that is an arrangement choice
(section 3.2), not a defect of the vault form.

**R2-F15 — "Changed since referenced is visible in the reference itself" needs a lookup the text
does not mention.** *NE, DF. Minor.*
Evidence: "lets a reader see 'changed since referenced' in the reference itself (`~1` while `~3`
is live)" `[C L525-526]`. A session holding one note sees `~1`; that `~3` is live it learns from a
directory listing or `show` — the same one lookup IS needs for `as_of`. The advantage over KN is
that the lookup is a glob by rule, not that none is needed. Repair: say so in C2.

**R2-F16 — The record kind grows faster than the kinds it serves, and its coverage rule is the
heaviest new check in NE.** *NE. Minor (movable part).*
Evidence: one `revalidation` note per change set with a non-reword change `[C L600-602]`; Lynkeus
is asked that "every repoint across a non-reword change is covered by a `revalidation` whose `of`
names the old target and whose `covers` names the note" `[C L609-611]` — a rule over a diff and a
second note. `[A]` up to 4 record notes a week, about 200 a year against 220 items.
Repair: the candidate already says the place of the reason is movable `[C L1609-1611]`; it can
start without the coverage rule (the record is written, its completeness is audited) and add the
rule when Lynkeus's diff-level checks are known.

**R2-F17 — NE's grammar is a one-way door that hangs on a ten-minute test not yet made.**
*NE, IS, DF, CP. Serious as an ordering matter, not as a defect of content.*
Evidence: "Fails if Obsidian mishandles `~` in a basename or does not complete from aliases
`[U]`" `[C L819]`; F3 "a scratch vault with six files; ten minutes by hand" `[C L1621]`.
A landed path is permanent (D-042). Repair: none in the text; the test precedes any decision
(section 4).

### 1.4 IS — Items and statements

**R2-F18 — A root carries prose that can never be reworded.** *IS. Serious; no repair within the
candidate that does not trigger its own "fails if".*
Evidence: root body — "the need in a few sentences: who lacks what, why it matters" `[C L872]`,
worked at `[C L974-976]`; "A root's identifier never changes; a retired root is buried under its
own name" `[C L863-864]`; "a changed *need* is a new item" `[C L898]`. The evolution table has rows
for statements only `[C L895-902]`. A root is a landed note; its body is immutable; it has no
edition, so a clearer wording, a corrected fact or a goal link that must move (the worked root
links `[[goal.fewer-support-contacts~1|…]]`, an edition that will be superseded) has no carrier
except "new item", which breaks every link the root exists to keep stable.
E.23: located cause — the root is at once the identity carrier and a statement.
Repairs and what each costs: (a) a root holds no claim — then it is the "empty stub" of the
candidate's own failure line `[C L1102]` and the "hand-kept pointer" planner C set aside under
D-020 `[C L925-929]`; (b) the need moves into the statement — then the root's "product framing"
reason `[C L839-841]` is gone. Either way the "holds together because" line changes.
Re-check: S2 applied to the *need* of REQ-12, and a reword of the goal it links.

**R2-F19 — IS makes the unjudged dependent the quiet default.** *IS. Serious.*
Evidence: "Its body links are untouched and still correct, because they name items" `[C L905]`;
"a reader in Obsidian who follows a body link lands on the item and its current statement and
learns of the doubt only from the dependent's properties" `[C L910-913]`; drawback "The doubt on a
dependent is quiet" `[C L1099]`.
STR.18 link: worthwhile contribution — the owner's ruling makes the repoint "the occasion of a
judgement" `[B §7]`; IS removes the visible occasion from the prose and keeps it in a list. On
cause K6 it removes the sight of staleness, not staleness. Combined with R2-F3 (no gate performer
on the work profile) the reader is shown the new definition under a sentence nobody re-read.
What follows in S9: the fixture's requirement reads as current from the moment `billing.account~2`
lands, before the product role has judged it.
Smallest repair: `show` and the vocabulary view print the doubt (already said); for the human, the
report of R2-F6 is the only place — say so, and make the gate's performer explicit (R2-F3). The
quietness itself is intrinsic.

**R2-F20 — The advantage claimed for frequent rewords is not in the counts.** *IS, and flip
condition F6. Serious (it changes the comparison).*
Evidence: IS reword — "**no body touched**; `as_of` entries repointed in the change set"
`[C L897]`; NE reword — k one-token edits `[C L591]`; F6 — "frequent rewords favour IS (no body
touched)" `[C L1624]`.
Both edit k landed dependents per reword; IS edits a frontmatter list, NE a body link (and, until
R2-F9 is repaired, a mirror). IS still needs the body-diff rule LN1 for links to decisions, goals,
domains and mappings, which have no roots `[C L859, L916-917]`, and adds three `as_of` rules.
`[A]` 30 mechanical edits a week either way.
Smallest repair that would make the claim true: an `as_of` entry reached from the live statement
through `reword`-only successors is *reported* current and never edited; then a reword in IS
costs zero dependent edits and the advantage is real. Without it, F6 should read "IS moves the k
edits from bodies to frontmatter".
Re-check: S2 step one with k = 8.

**R2-F21 — Two means IS needs do not exist and one is outside every tool's reach as described.**
*IS. Serious.*
Evidence: "whether the statement changed after the anchor's line was last touched is a Git
comparison `[P A2, new]`" asked of Lynkeus `[C L918-919, L933-934]` — a comparison across the
history of the product's code and the vault's; "writers link statements where they meant items"
`[C L1102]` with alias completion as the aid, while the labels sit on the definition (R2-F5). For
a root anchor the Git comparison is the only thing that distinguishes *current* from *changed
since referenced* (G2); without it an item-level anchor "never goes stale" and never says anything.
Repair: name the Git comparison as a demand on ariadne-kadmou or a devbox script with its inputs,
or drop the claim that item-level anchors satisfy G2 from code.

**R2-F22 — IS splits the owner's "unit of meaning" in two and no owner question asks about it.**
*IS. Serious.*
Evidence: the owner — "заметка — это единица смысла" `[O]`; C1 — "Meaning is split: the need on
the root, the wording in the statement" `[C L1579]`; the concept root "says little beyond its
definition" `[C L1098]`; in the worked notes the statement has no title and packs need, demand,
reason and open point into its `## Demand` paragraph (no `## Why`) `[C L1003-1010]`, and the
definition is a three-line body under no heading `[C L1050-1054]`. A human who follows
`[[billing.account|the account]]` lands on a note that does not say an account has one payer.
Q7 asks the owner about CP's long note `[C L1651]`; nothing asks about IS's divided one.
Repair: add the owner question; for concepts consider roots only where a kind's rewords prove
frequent — the hedge the file itself describes in Y2 `[C L170]`.

### 1.5 DF — Domain folders

**R2-F23 — An open question is used as a verdict record, and the "nothing minted" candidate mints
a hand-numbered handle on every change of meaning.** *DF. Serious.*
Evidence: "the role that makes the change files **one open question** … if all are judged in the
change set, question and answer land together, resolved" `[C L1174-1177]`; "LN6 only for the `OQ`
counter, which S9 now uses more (today's hand-minted, dense series — K7's exposure …)"
`[C L1198-1200]`; headline "no counter, no minting" `[C L1352]`. kadmos holds five `OQ` notes and
the handle is three digits wide `[F]`.
A.7 on the candidate: a question that is filed already answered is a record under a question's
name; the owner's protected condition is that he "is asked only what a session cannot find out"
`[G §4]`, and his list of open questions is where he looks for what waits on him.
`[A]` up to 4 question–answer pairs a week: about 400 notes and 200 `OQ` numbers a year, forty
times today's population, on the one counter with a recorded double-mint mechanism (S5,
`[C L1342-1343]`).
Smallest repair: take NE's date-and-slug record note for settled verdicts and keep the open
question for the undecided case only — the file says this part is movable `[C L1609-1611]`. DF
then has two new kinds, not one; its "S9 with no new kind" line goes.

**R2-F24 — DF's invariant identifiers state the claim, so the item changes identity exactly when
the claim changes.** *DF. Serious; cheap to repair.*
Evidence: `billing.inv.account-has-one-payer~1` `[C L1141]`; in the S9 fixture it "does not hold;
replaced by `billing.inv.charge-names-one-payer~1`, `change: context`, a new stem because the
claim in the name changed" `[C L1324-1326]`; for demands the name is "a topic mnemonic, not a
claim" `[C L1149]`. The owner named invariants among the kinds where a number may be justified —
"Числовые номера у DECISION/INV/etc могут быть оправданы в части случаев" `[O]` — and
`se_output.schema.json` and TLA+ properties join on invariant ids `[G K4]`.
What follows in S9 and S8: G2 (one referent through change) is lost for invariants in the very
scenario the owner posed; legacy `INV-n` survive only as `former_ids`.
Smallest repair: the mnemonic rule for invariants too (`billing.inv.account-payer`), or the number
for this one `job`. The same remark applies to CP's `#^inv-k` (R2-F27).

**R2-F25 — DF closes more later moves than any other candidate, and its D-007 position is the
reverse of the rule.** *DF. Serious (one-way doors).*
Evidence: "one general kind over four sorts of statement is itself the abstraction D-007 warns
about" `[C L1188-1190]`; "Moving a statement to another domain is … a new item" `[C L1129-1131]`;
"A re-cut of domains re-identifies every statement that moves" `[C L1358]`; `term` and
`vocabulary/` (D-005, accepted) stay "declared, unused" `[C L1151, L1187-1188]`.
Once notes land in `spec/<domain>/` under `subtype: statement`: splitting the kind later cannot
move them to typed homes (D-042); a re-cut of domains breaks every identifier; descendants that
keep invariants or glossary entries as kinds of their own (F7, unread) would be offered a form
that merges what they separate.
No repair within the candidate — these are what DF is. They fix its place in the order of
commitment: after F7 and F10 are observed.

**R2-F26 — The agent arrangement attached to DF is not DF's.** *DF, and section 7 as a whole.
Serious (it changes the comparison); see section 3.2.*
Evidence: DF is charged with "the analyst validates its own framing", "the relay to the owner
stays", "M5 is the widest … about 50 files" `[C L1216-1218, L1358-1360]`; the file itself:
"The agent arrangement attached to each candidate is the parents' choice, not a necessity"
`[C L1680]`. Nothing in one kind, one folder and name-only ids needs the product manager and the
expert merged. A further cost of this arrangement that the candidate does not name: it deploys a
product agent on the lean profile, where `technical_product_manager` is excluded by a deliberate
setting `[F core.yml:153-174]`.

### 1.6 CP — Capability passages

**R2-F27 — CP does not deliver "one checkable demand per note" nor a per-demand state, and its own
S1 fixture shows it.** *CP. Blocking against G4 and against the owner's "в формате коротких
заметок" as those are written; only the owner can lift it (Q7).*
Evidence: "one unsettled demand keeps the passage `proposed`" `[C L195]`; the worked passage is
`status: proposed` `[C L1473]` because `OQ-007` concerns the window of `^req-1`
`[C L1510-1512]`, while `^req-2` (the destination, settled by `D-012`) reads as proposed with it.
G4: "A reader of one requirement note sees one checkable demand" `[G]`; the bound is seven demands
and about eighty lines `[C L1406-1407]`; "A passage is not a short note" `[C L1563]`.
What follows in S1: a planner or engineer cannot tell from the note which demands may be built.
Repair within CP: none (N6 is its defining cost). What CP uniquely contributes — a capability read
as one connected text — may be obtainable in the other four as a *generated reading view* over
atomic notes, the way the vocabulary view is generated `[C L177]`; that is my inference and was
not tried (the embed variant N12 is untested).

**R2-F28 — Every edition of a passage creates work in the product's code, done by another role.**
*CP. Serious; intrinsic.*
Evidence: "**every** link and code anchor into the passage, to any key, is stale" `[C L1420]`;
"code must be edited for each" `[C L1560-1561]`; S2 — "15 one-token edits, none judged"
`[C L1539-1540]`. `[A]` a passage of five demands has about 10 inbound note links and 10 code
anchors; five requirement changes a week in separate passages are about 100 edits, half of them
commits in the product repository; NE pays about 55 with 11 in code. Batching lowers the count
only when changes fall in one capability. With R2-F4's repair (anchors current by reword are
reported, not edited) the code half shrinks for surviving keys; the candidate should adopt it and
restate the count.

**R2-F29 — "No counter and no minting" hides a writer-kept counter with the hazard the study set
out to remove.** *CP. Serious.*
Evidence: key `k` is "local to the passage item, next unused, by the writer"; "a retired key is
never used again" `[C L1394, L1398-1400]`; S5 — both branches create `…~2.md`, "a Git conflict,
resolved by hand into one edition" `[C L1546-1547]`. Two branches each take `^req-3` for different
demands and each writes tests anchored on `#^req-3`; the conflict is loud, but whoever merges must
renumber one demand and edit that branch's code anchors, and "next unused" requires reading every
buried edition. A passage is also a shared file for up to seven demands, so parallel work on one
capability always conflicts — cause K2 at a smaller size.
Repair: the script hands out keys from the union of live and buried editions and the merge rule is
written down; the contention is intrinsic.

**R2-F30 — An addressed paragraph read alone has lost its links.** *CP. Minor.*
Evidence: B1 — "First mention in a section is linked, later ones are plain words" `[C L97]`; the
worked `^req-1` paragraph contains no link, the term is linked in the opening paragraph
`[C L1484-1489]`. A plan or test cites `…#^req-1`; a session that loads the block gets a sentence
with no vocabulary links. Repair: in a passage each anchored paragraph links its own terms.

---

## 2. Per candidate

### 2.1 KN

**Chain.** *Question:* how to keep a specification as notes while changing no accepted identifier
rule. *Contribution:* for descendants and for kadmos maintainers, no second scheme `[U3]`; for
writers, nothing they did not have — the owner's remark on term counters is "answered only by
tooling" `[C L498]`. *Way:* `lineage` names the item; the script hides the handle. *Means:* a
landing-time mint with rewrite (not yet available), the placeholder resolver (unexplained,
R2-F12), `show` for every id-to-file step. *Choice:* displaces nothing in kadmos; keeps every later
move open at the price of a mixed scheme if names are adopted later. *Realization:* each change
mints two ids.
**Weakest link:** worthwhile contribution measured against the owner's own statement on keys,
then feasible means (R2-F11).

**One-way doors:** `REQ-NNNNN`, `INV-NNNNN`, `TERM-NNN` basenames of every landed note; `lineage`
values. **Reversible preparations:** everything else — kinds can be declared and tried on an
unlanded branch; the placeholder, the fields and the script are devbox-setup text.

**Simultaneous claims:** main session 5 on full, 8 on lean; modeller 5; the minting means is
claimed by every new kind at once.

**Cost per change `[A]`:** 10 new notes, 10 burials, 20 ids minted a week; 44 dependents edited
twice each (body and mirror) to handles unrelated to the old ones; 14 judgements, each leaving a
`confirmed_under` entry on a landed note (about 700 added entries a year); 11 dead code anchors a
week. Notes per item: 1 live; the graveyard passes the live set in about five months.

**Removable by revision:** R2-F12 (explain the resolver), R2-F9 (drop the mirror), R2-F4.
**Intrinsic:** the mute term handle; the load-bearing mint; unreviewable repoints (R2-F13); an id
in a commit message that "dies at the next successor" `[C L499]`.

### 2.2 NE

**Chain.** *Question:* how may an identifier name the item, the edition and the file at once.
*Contribution:* for a session reading raw text, a link target that says domain, word and edition
without opening anything; for anyone holding an id from a commit, the path by rule (S7); for
parallel writers, a Git conflict in place of a silent double mint. For the owner in Obsidian the
gain is none to negative — requirement files are mute in the explorer `[C L816]`. *Way:* the
edition suffix makes staleness a pattern and the stem the item; explained in S2–S5 except code
anchors after a reword (R2-F4) and the lookup of R2-F15. *Means:* Obsidian behaviour with `~` and
`.` (untested), alias completion (untested), a main session with nine claims (R2-F8), a record
kind. *Choice:* reopens D-015's clause; leaves the item-root move open by reserving the bare stem
(Y2) `[C L170]`. *Realization:* k one-token edits per reword.
**Weakest link:** feasible means — the main session and the untested basenames.

**One-way doors:** the grammar (`~n`, the dot, unpadded numbers); undated flat homes;
`vocabulary/<domain>/` and the domain inside every term stem; kind names; dropping the `TERM`
descriptor. **Reversible preparations:** the arrangement (posture or wrapper); the record kind
(may be added later; once landed, its home is permanent); derived fields; the challenge rule.

**Simultaneous claims:** main session 9 in both profiles; modeller 6.

**Cost per change `[A]`:** 10 new, 10 buried, 10 `note_id`, well under one counter a week; 44
dependents with a one-token diff (88 edits with the mirror, 44 without); 14 judgements recorded as
sentences in up to 4 record notes a week; 11 dead anchors. Notes per item: 1 live, plus about one
record per item per year.

**Removable by revision:** R2-F14 (make the challenge observable), R2-F15, R2-F16, R2-F9, R2-F4.
**Intrinsic:** every reword edits every dependent; mute requirement file names; a concept's
identity tied to its domain.

### 2.3 IS

**Chain.** *Question:* should a reference follow the item. *Contribution:* a body link that always
reaches the current statement; one address per requirement for its whole life. For the judgement
the owner asked for, the contribution is ambiguous: the record is natural (`as_of`), the occasion
is hidden (R2-F19). *Way:* naming goes to the root, reliance to `as_of`; the explanation lacks the
case of a root's own prose (R2-F18), of links to kinds without roots, and of labels for completion
(R2-F5). *Means:* eight kinds, three `as_of` rules, a pointer accepted under D-020, a cross-
repository Git comparison (R2-F21), writers who choose the right one of two targets. *Choice:* the
least reversible of the five; reachable later from NE per kind (Y2), while the reverse move would
repoint every body link in the vault. *Realization:* two notes per item.
**Weakest link:** the explained way at the root, then worthwhile contribution against the ruling's
intent.

**One-way doors:** root notes at bare-stem paths; the pair kinds; the convention that bodies link
roots (every landed body embodies it). **Reversible preparations:** almost none specific to IS;
`as_of` as a field could be tried on NE notes first.

**Simultaneous claims:** main session 5 on full, 8 on lean; modeller 6 with twice the notes to
write; Lynkeus is asked for the most new rules.

**Cost per change `[A]`:** 10 new statements, 10 buried, 10 root pointers edited; 44 `as_of`
entries edited (the same count NE edits in bodies — R2-F20); 14 judgements with the reason in the
commit; anchors on acceptance blocks go dead as elsewhere. Notes per item: 2 live — 440 for the
assumed product; S1 writes 8 notes (goal, root, statement, open question, two concept roots, two
definitions) where NE writes 5.

**Removable by revision:** R2-F20 (do not edit `as_of` across rewords), R2-F21 (name the
comparison's owner), R2-F22 for concepts (roots only where earned).
**Intrinsic:** R2-F18, R2-F19, two notes per item, the stored pointer.

### 2.4 DF

**Chain.** *Question:* what is the least kadmos must add. *Contribution:* for kadmos maintainers,
one kind and one path rule; for the owner and the modeller, a domain that opens as a folder. For a
reader of a single note, nothing beyond NE. *Way:* one kind gives one home, so a folder can be a
domain; S9 reuses the open question (R2-F23). *Means:* checks by name and by `job` that Lynkeus is
not seen to make; a merged analyst deployed on both profiles; the hand-minted `OQ` series. *Choice:*
closes the most later moves (R2-F25) and stands on D-007 in reverse. *Realization:* as NE plus a
question–answer pair per change of meaning.
**Weakest link:** justified choice.

**One-way doors:** the kind name `statement` and home `spec/`; the domain as first segment of every
identifier; names without numbers for demands and invariants; `job` values and middle segments.
**Reversible preparations:** the arrangement; the S9 record; the folder idea can be tried on an
unlanded branch at no cost.

**Simultaneous claims:** analyst 5 (product judgement, its own assumption check, challenger of
definitions, S9 judge for demands, one consolidated report); modeller 7; owner's question list
shared with S9 traffic.

**Cost per change `[A]`:** as NE, plus up to 8 notes and 4 `OQ` numbers a week for verdicts; a
term rename is a new stem and a k-link batch. Notes per item: 1 live.

**Removable by revision:** R2-F23 (record note), R2-F24 (mnemonic or number for invariants),
R2-F26 (detach the arrangement). **Intrinsic:** R2-F25.

### 2.5 CP

**Chain.** *Question:* can the reader have the whole capability as one text. *Contribution:* for a
human reading a capability, coherence with reasons and open points in one load; for a session, the
fewest loads — whether it answers better from one passage is unknown `[C L1567-1568]`. *Way:*
anchor continuity carries identity, trace and the scope of S9; it rests on the author keeping keys
right (R2-F7, R2-F29). *Means:* a bulk repoint tool and a paragraph comparison, neither existing;
fragment resolution from `kadmos://` links, unread. *Choice:* strains the owner's "short notes";
gives up per-demand state (R2-F27). *Realization:* every edition touches every inbound link and
the product's code (R2-F28).
**Weakest link:** worthwhile contribution against the owner's verbatim statement, then
realization cost.

**One-way doors:** the passage as unit; block-anchored identifiers written into code; invariants
inside term notes; the domain in every id. **Reversible preparations:** the capability reading
order can be tried as a generated view over atomic notes.

**Simultaneous claims:** product role as KN; modeller 7 (terms, invariants in them, challenger).

**Cost per change `[A]`:** 5 to 8 editions a week after batching; 110 to 150 link edits, about
half in code; 14 judgements, located by computation; no ids minted by a tool, local keys by the
writer. Notes per item: fewer than 1 — about 88 live notes for the assumed product.

**Removable by revision:** R2-F30, R2-F29 in part (script-issued keys), the code half of R2-F28
through R2-F4. **Intrinsic:** R2-F27, mass staleness, contention on one file.

---

## 3. Across candidates

### 3.1 The three things the planners flagged

**(a) Notes per item and repoint effort** — section 2 under the stated assumption. Three results
do not depend on the numbers `[I]`: every candidate edits k landed dependents per reword, IS
included (R2-F20); the difference between candidates is *where* the edit lands (body, mirror,
`as_of`, code) and whether a person can verify it by eye; and the only construction that makes a
reword free for dependents — reporting a reword-only chain as current without editing — is used
by none and is available to IS for notes and to all five for code anchors.

**(b) Arrangement against form.** On the lean profile the product role is held by the main session
in KN, NE, IS and CP `[C L351, L636, L941, L1447]`. So the *posture* is not an option attached to
NE: four candidates need it to work wherever lean runs, and observation F8 bears on all four. The
*manager* arrangement is the posture plus a wrapper on full. Only the *analyst* arrangement is a
distinct alternative.

| Form | Real ties to an arrangement | Accidental in the candidates |
|---|---|---|
| KN | the writer must never type a handle → a script in every writer's path; any arrangement | "agents unchanged, smallest M5" is the manager arrangement's property |
| NE | several holders write one record note per change set → someone orchestrates; any arrangement | "0 relays" and "judges its own framing" are the posture's |
| IS | root and statement of one item need one author role; any arrangement | — |
| DF | one kind with two author roles divided by `job` → S9 judge by `job` | the merged analyst, the relay, "~50 files", Y11 as compensation (R2-F26) |
| CP | the modeller must read every passage (invariants live in terms) | "expert merged away" |

Rows C9, the M5 part of C10, the sessions of C13 and four "buys / pays" entries of section 8
describe arrangements and are attributed to forms.

**(c) "Short notes" and woven prose, in the worked notes.** All five pass G1 (a)–(c) on the
fixture; all share R2-F10. Against "в формате коротких заметок": KN, NE, DF notes are short and
whole, with frontmatter as long as the body; IS notes are shorter still but the unit of meaning is
divided (R2-F22); CP is whole and not short (R2-F27). Against "связывать … сохраняя связность
текста": the best-woven text in the file is NE's record note `[C L765-774]`; the weakest is IS's
demand paragraph, where the root link, two terms, a decision and an open question sit in two
sentences `[C L1005-1010]`.

### 3.2 Jointly defensible and dominated, after repair

Stated as findings for the acceptance stage, not as a ranking.

- **NE and KN** are whole alternatives that differ, once arrangement, record location and derived
  fields are factored out, on one thing: whether an identifier is a minted number with a slug or a
  name with an edition. Each is defensible under a different observation: KN if Obsidian
  mishandles the new basenames or the descendants already number these kinds; NE otherwise. KN's
  term handles remain against the owner's statement in either case.
- **IS** as a *first* commitment is dominated in option value by NE with the bare stem reserved
  `[I]`: NE can add roots later for a kind that earns them (Y2), IS cannot remove them; with
  R2-F20 unrepaired it pays the same edits. It is not dominated on question Q1: if the owner wants
  references to follow the item, only IS answers.
- **DF**, with R2-F23, R2-F24 and R2-F26 repaired, is NE with one kind, one folder per domain and
  no numbers. It is defensible only if the descendants do not separate these kinds and domains are
  stable; it is the candidate whose choice should come last because it closes the most.
- **CP** is dominated on cost of change under any rate at which code anchors exist, and blocked on
  G4 unless the owner accepts passages. Its distinct contribution may be reachable as a generated
  reading view; if that view works, CP has no remaining advantage `[I]`.
- **The shared base** is where the candidates are least defensible as wholes: R2-F2, R2-F3 and
  R2-F6 apply to all five equally and decide whether any of them works on a work machine.

### 3.3 What falls and what stands when a premise changes

| Changed premise | Falls | Stands |
|---|---|---|
| Lynkeus cannot mint at landing and rewrite | KN in S5 for every new kind | NE, IS (conflict on the path, `renumber`); DF once its record is not an open question; CP |
| Lynkeus never checks typed targets or body diffs | the stated purpose of derived fields (R2-F9); enforcement of LN1 by Lynkeus | the repoint rule under a pre-commit check; every kind and identifier |
| Obsidian mishandles `~` or `.` | the grammar of NE, IS, DF, CP | kinds, B1, B8, the S9 procedure, the agents; KN whole |
| The owner rules that frontmatter of a landed note is content | `confirmed_under` as record (KN, CP); `anchors_kept` text; declared pins; IS's alias mirror | NE's record note, DF's answer note, `as_of`, all body repoints |
| Hooks cannot guard an external vault | the write-time guard and the landing gate as designed | the script as a check someone runs; a Git hook in the vault's repository, if it is one; the steward fallback |
| Descendants keep their own kinds and ids | DF, CP (merge what they separate); a second grammar in NE, IS | KN mostly; the base |
| A skill-held posture yields weaker requirements | NE in both profiles; the lean profile of KN, IS, CP | DF's analyst; the vault forms |
| The owner wants a judgement after every reword | B10; the cost rows of KN, NE, DF | IS's and CP's located judgements, at higher volume |

### 3.4 Preparations and one-way doors, ordered

From most reversible to least `[I]`:

1. Text in devbox-setup — the skill, the commands, the arrangement, the script, the hooks. Changed
   back by an edit and a deploy.
2. kadmos standards and decisions that add no path — the prose-link standard, the repoint rule,
   the split into statement kinds and record kinds. Landed, but superseded like any decision.
3. A kind tried on a branch or in a throwaway vault. kadmos lets a note change freely until it
   lands `[F landed-note-lifecycle.md]`; a pilot that never reaches a default branch passes no
   door.
4. Fields added to a declared kind — may be added later without touching bodies.
5. A record kind — can be added later; once it has notes, its home and name stay.
6. Kind names and homes of statement kinds.
7. The identifier grammar, the domain inside identifiers, the unit of a note, root notes — fixed
   by the first landed note under D-042.

---

## 4. Proposed order of commitment (common to all five)

A proposal for the acceptance stage. "Decide" below means "is ready to be put to the owner", not
that anyone here has authority to decide.

**Step 0 — corrections that are not choices.** M0 `[C L130]`.

**Step 1 — observations that cost minutes and gate one-way doors.** The Obsidian scratch vault
(F3, F4); the owner's answers on short notes (Q7), on following the item (Q1) and on the widened
frontmatter question (R2-F5); the owner's list of kinds and one identifier per kind from each
descendant (F7).

**Step 2 — low-regret adoptions needed by every candidate.** The prose-link standard with the
display-text rule made explicit (R2-F10); the repoint rule and the statement/record split; the
mechanics skill; the health report of R2-F6. None fixes an identifier or a home.

**Step 3 — bounded trials that inform the choice and land nothing.** (a) One real project's
existing specification carried into a branch vault under the K0 reference of R2-F1 and under the
one or two forms still standing after step 1; count rewords against meaning changes, fan-in and
dead anchors there (this is F6 measured, and it replaces my assumption). (b) One S1 run with the
main session under the skill against one with the present agent, same owner input (F8). (c) The
guard as a Git hook on a vault outside the project on the work profile (F5, R2-F3).

**Step 4 — the first one-way door, where the evidence is strongest.** The `term` kind: it has no
landed note `[G K5]`, the owner's statement on its keys is explicit, and no legacy join depends on
it. Its grammar waits only for step 1.

**Step 5 — the doors that wait for a named observation.** Requirement and invariant identifiers
(number or name) — after F7 and the Lynkeus landing contract (F1). The domain as address or as
property — after F10 and the trial. The unit of a note — after Q7. Root notes — after the trial
shows a kind whose rewords are frequent, and only for that kind.

**Step 6 — parts that should follow, not lead.** Derived relation fields (after U2); the record
kind's coverage rule; Codex and Antigravity.

The arrangement is not in this order: it is reversible at every point and can be chosen and
changed independently of the vault form.

## 5. Cheapest observations that would most change the comparison, in order

1. **Obsidian with `~` and `.` in basenames, alias completion, property links in backlinks**
   (ten minutes). A failure removes the grammar of four candidates at once.
2. **Three one-line owner answers**: are passages acceptable (decides CP); should a reference
   follow the item (decides whether IS is wanted at all); which frontmatter of a landed note may
   change (decides where every S9 record may live).
3. **The descendants' kinds and one id each**, listed by the owner. Decides DF and CP, KN's main
   advantage, and whether D-007 is met.
4. **Rewords against meaning changes and fan-in in one real project's history.** Sets the rate;
   shows whether the S9 machinery is needed at the proposed weight.
5. **A guard on an external vault on the work profile**, Git hook first. Decides whether the
   shared base stands on lean or the steward returns for all five.
6. **The Lynkeus landing contract** (mint with rewrite; diff-level rules). Decides KN and the
   derived fields.
7. **The posture against the agent on one S1.** Bears on four candidates through the lean profile.

## 6. A.7 on this review

- *Acting subject.* Sessions, the owner, Git, Obsidian and Lynkeus act; "the candidate", "the
  script", "the standard" are descriptions and appear as subjects only of "says", "counts",
  "asks". Where I wrote that a hook "runs for any writer" it is Git that runs it.
- *Recommendation and authorisation.* Repairs, the order of commitment and "dominated" are
  proposals and judgements of mine. No decision of kadmos is treated as open beyond what the brief
  opens; R2-F27 says "blocking as written" and names the owner as the only one who can lift it.
- *Preparation and adoption.* Section 3.4 and step 3 keep trials apart from landings; the stand-in
  script is called a preparation in R2-F2 exactly because the candidates let it pass for adoption.
- *Goal and metric.* The counts of section 2 follow from an assumption and are marked `[A]`; the
  signals of R2-F6 are observations proposed for a report, not targets.
- *Role and holder.* R2-F8 counts claims on holders (a main session, a subagent run), not on role
  descriptions; R2-F26 separates a form from the arrangement its parents attached.
- *Episteme and carrier.* R2-F18 and R2-F22 turn on a note (carrier) made to bear two things — an
  item's identity and a statement; R2-F23 on a question note used to carry a verdict.

## 7. What I could not assess

- Anything about Lynkeus, Obsidian or hook behaviour: nothing was run. The Git-hook suggestion in
  R2-F3 rests on what the playbook deploys, not on a test against an external vault.
- The descendant vaults and any real `spec.md` / `domain_model.md`; hence every rate. Section 0.2
  is an assumption.
- Whether a skill-held posture matches the agent, and whether the merged analyst loses what the
  expert finds.
- Whether Y2's hedge (adding a root at the reserved stem later) survives Obsidian's link
  resolution and kadmos's reading of D-042; I took it from the candidates file.
- Whether a generated capability view would give CP's reading benefit.
- The planner files beyond two spot reads, and the research report; I did not verify `[P …]`
  attributions or check any worked note against `.vault-spec.txtpb`. Review 1's findings were not
  available to me, so overlaps and contradictions with them are unresolved.

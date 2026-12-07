# Acceptance of the candidates and the top 3 whole options (stage 4 of 4)

Addressed to the owner. Reads without the other research files. The object of acceptance is
`05_revised_candidates.md` (candidates K0, KN, NE-w, NE-n, IS′, DF′, CP′ and agent arrangements
A1, A2, A3), checked against `00_owner_brief.md`, `01_goals.md` and the two reviews. Nothing is implemented and
nothing is chosen for you: below are the verdicts, three whole options with pros and cons, and the questions
whose answers separate them.

**Marks.** `[C]` — checked by me reading the repository in this session · `[05]`, `[R1]`, `[R2]` —
taken from the revised candidates and the reviews, not re-checked · `[I]` — my inference · `[U]` — not
checked by anyone · `[H]` — the number follows from an assumption about the rate of change, not from a measurement.

**Words.** *Element* — a requirement, concept or invariant that lives longer than any of its
wordings. *Edition* — one landed note that states it. *Base* —
the identifier without the edition number. *Dependent note* — a live note with a link to the given one.
*Landed* — having reached the main branch of the vault's repository.

---

## 0. The main points on one page

1. **After the reviews, one axis of choice for the vault's form remains**: how far composite
   identifiers reach. Nowhere (KN) — only for kinds whose natural key is a word: concept, domain, goal
   (NE-w) — for all kinds of the specification, including requirements and invariants (NE-n). The top 3 are
   honestly three points on one axis, not three different architectures. The three "other" architectures (IS′,
   DF′, CP′) run into either your own statement or a kadmos decision that you have not
   opened; each comes back with one answer of yours (section 1).
2. **The agent arrangement barely depends on the form** and is reversible at any moment (it is text in
   devbox-setup). I did not spread A1/A2/A3 across the options for the sake of variety: all three use A2 by
   default, because it is closest to your words «агент product manager всё равно
   будет нужен» ("a product manager agent will still be needed"); what a different arrangement changes is said once (section 2.0).
3. **The spelling of a composite identifier is a separate choice, and the revision made it for you.** It
   replaced `billing.account~2` with `billing_account_2` and moved the identifier out of `aliases` into the field
   `spec_id`, "so as not to open D-006". The check showed: D-006 restricts only `aliases`
   `[C]`; as soon as the identifier lives in a separate field, D-006 does not touch its characters at all.
   That is, **an FPF-like spelling with a dot (`billing.account.2`, `REQ.12.2`) is possible without
   opening D-006**; D-006 is needed only if you want the composite identifier to be the first
   alias. The three spellings and their cost are in section 2.0; I do not choose.
4. **Scenario S9** (two of three linked notes are revised — is the third still current) is resolved in all
   three options by one procedure and is carried through to the end in the personal profile, provided that the
   Git hook works; in the work profile enforcement rests on the unverified (a hook in the repository of the
   external vault) and on kadmos not yet having defined the external vault (CAD-FR-20).
   This is a shared gap; it does not separate the options, except for one place in KN (section 2, option 1).
5. **What is common to all three can be accepted first**, and reversibly: the M0 fixes, the decision on
   repointing links, the writing standard with links in the text, the mechanics skill, the vault
   health report, a trial migration of one real specification into a branch (section 4).

---

## 1. Acceptance verdict

### 1.1 Vault forms

| Candidate | Verdict | Reason |
|---|---|---|
| **K0** — the minimum by hand: 4 kinds, numbers as today, no script and no hook | **accepted as the reference point, not as an option** | Passes the gate (C6) more cleanly than any, but leaves the recorded defect of a number being issued twice (K7, `TASK-00080`), checks nothing at the moment of writing (goal G8 — "must") and does not answer your «термы со счётчиками неудобны» ("terms with counters are inconvenient") `[05 §4; R2-F1]`. Needed to see what each option buys. |
| **KN** — numbers stay, plus tools | **accepted with a condition** | Revokes only item 3 of D-062 and item 3 of D-064 (you ruled this) and the field description in D-005. Conditions: (1) the S9 verdict record is a note in the vault, not a commit trailer, at least in the work profile: there the commit is made by the vault's owner, not by the session `[C: SK/config, lines 109–111]`; (2) it is honestly named as going against your remark about counters on terms `[R1-F10, R2-F11]`. |
| **NE-w** — names with an edition for concepts, domains, goals; numbers for requirements and invariants | **accepted with a condition** | Opens only the identifier item of D-015, which you opened. Conditions: (1) the identifier spelling is chosen by the owner (section 2.0); (2) before the first landed note — a check of Obsidian and of the Lynkeus template; (3) the name of the kind is decided (`term` or another) `[R1-F20]`. |
| **NE-n** — composite identifiers for requirements and invariants too (`REQ-12_2`) | **accepted with a condition** | The same conditions, plus your answer about descendants: daidalos already holds `INV-00017` → `INV-00035` `[C: CAD-FR-32, lines 70–73]`, they cannot be renamed (D-042), so the `invariant` kind there will have two identifier forms or a separate kind `[05 §2.9]`. |
| **IS′** — a "root" of the element without text + separate wording notes | **not admitted to the top 3; conditionally admissible** | The root is a note that asserts nothing, which contradicts your «заметка — это единица смысла» ("a note is a unit of meaning"); the doubt is "silent": after a definition is revised, the dependent note's text immediately shows the new meaning under a phrase nobody has read `[R2-F19]`; the "current wording" field is a "hot pointer" in the words of D-020, which you have not opened `[R1-IS-5]`. Comes back if you say that a link should follow the element, not the wording that was read (Q-D), and accept the pointer (Q-I). |
| **DF′** — one kind for everything, one folder per domain | **not accepted** | Does not pass the gate: one broad kind with a `job` field is what D-043 calls debt; you have not opened D-043 `[R1-DF-1]`. Against D-007: the only known case (daidalos) keeps invariants and scenarios as separate kinds. Closes the most future moves `[R2-F25]`. Comes back only by opening D-043 (Q-F). |
| **CP′** — requirements as paragraphs inside a "passage" per capability | **not accepted** | Against your «в формате коротких заметок» ("in the format of short notes") and goal G4: a requirement has no note of its own and no status of its own; one file for seven requirements always conflicts under parallel work `[R2-F27]`. Comes back if you lift the short-notes condition (Q-E). |

### 1.2 Agent arrangements

| Arrangement | Verdict | Reason |
|---|---|---|
| **A1 "Posture"** — product judgement is held by the main session under a skill; there is no manager agent | **accepted with a condition** | Zero retellings between you and the note. But it literally diverges from «агент product manager всё равно будет нужен» ("a product manager agent will still be needed"); the reading "a posture will do too" is the orchestrator's, not yours. Condition: your explicit answer (Q-G). On a lean machine this is the only possibility anyway. |
| **A2 "Manager"** — a `product_manager` agent (the TPM renamed and thinned down over a skill) on the full profile; the main session under the same skill on lean | **accepted** | Closest to your words; the smallest migration. Cost: one retelling per round of questions in the full profile (the reason for K14 is structural; losses were not measured) and two holders of the same judgement in two profiles. |
| **A3 "Analyst"** — one agent `product_analyst` (TPM + `domain_expert`) | **accepted with a condition, not by default** | This is exactly the "more general agent". But the analyst checks its own framing; the strength of the remaining opponent (the modeller) is formalisation, not product meaning; about 50 files of migration; on the work profile it requires you to lift the exclusion of the product agent from lean `[R2-F26; C: core.yml, line 174]`. |

### 1.3 Did the revision keep its promises

Checked selectively. The fixes are accepted: identifiers outside `aliases` (R1-F1), "takes precedence over
the item" instead of "extends" (R1-F2), a single reading of your ruling (R1-F3), no "pinning
to buried text" (R1-F4), a single permission and a per-kind obligation (R1-F5), the K0 row
(R2-F1), the script as a cost with a retirement rule (R2-F2), the per-profile landing table (R2-F3).
Three partial rejections by the revision hold: (a) the `kadmos://` address does not contain the storage root and
after burial resolves as `stale` rather than disappearing `[C: standards/kadmos-links.md, lines
42, 105–126; vector "superseded and buried"]`; (b) "CP loses on code edits" is withdrawn; the block on
CP is short notes; (c) "IS yields to NE on option value" is accepted with a reservation.

What the acceptance found beyond the reviews (all taken into account below):

- **The argument about D-006 conflated the identifier and its carrier** (section 2.0).
- **`TERM-00042` is not an observation about nomos.** In the kadmos vectors this address belongs to an imaginary
  vault `fpf`, and the neighbouring vectors for nomos write `D-00017`, which kadmos does not have `[C:
  standards/kadmos_links_vectors.txtpb, lines 169–205]`. Nothing is known about the form of terms in descendants;
  there is one observation — the invariants and scenarios of daidalos.
- **The working record of a run already has a temporary home**: `SK/config` writes it to
  `{VAULT}/agent_artifacts/<yyyy>/<mm>/` as kind `agent-artifact`, which the root specification
  of kadmos admits without a contract `[C: SK/config, lines 91–113; .vault-spec.txtpb, lines 23–29]`.
  The revision's claim "stays outside the vault" is out of date; it does not affect the choice.
- **"Landed" is not defined where the vault is not a Git repository** (work profile): immutability starts
  from that moment, so the condition for all options is that the external vault is
  a repository with a main branch.
- **The rule "the body does not assert the status of another note" is written for all kinds**, while the verdict
  record note of NE says "does not hold, replaced by…". The fix is one sentence in the standard: the rule
  applies to kinds kept current; a record is dated and says what happened.

---

## 2. The top 3 whole options

### 2.0 What is the same in all three (so as not to repeat it)

**Shared base `[05 §2]`.** Four kinds: requirement, invariant, concept with its terms, domain
(in the 2nd and 3rd also goal). The body of a landed note is immutable; only a link's target can change —
to the successor of the old target, and only if the phrase around the link still says the same thing (this is
D-062's own phrase about the revision condition `[C: D-062, line 41]`). A successor declares
`change` (`reword`, `meaning`, `rename`, `correction`, `split`, `merge`, `context`, `move`) and
`anchors: carry | move` (whether the anchor in code stays correct). Relations between kinds are not duplicated in
frontmatter: the link in the text is the relation. Writing standard: a link sits on the words that name the
thing; remove the brackets — the phrase reads; remove all round brackets — no link has disappeared; there is no
section made only of links; the body does not assert the status of another note.

**The default arrangement is A2.** Product judgement: the `product_manager` agent on the full
profile, the main session under the `product-judgement` skill on lean (there the TPM is excluded by your own
setting). Questions reach you through the main session (one retelling per round; on lean —
directly). `technical_product_manager` is renamed and thinned down to a wrapper over the skill.
`domain_expert` stays an independent opponent: its record is shown to you at the step of accepting a
requirement, or the words "there was no opposition". `domain_modeller` is the author of concepts, invariants,
domains, mappings; the skip rule in `/techne-domain-analysis` changes: the modeller is not
skipped if a requirement needs a word that has no record. The mechanics of writing notes are described once — in
the skill loaded by all writing roles and by the main session on lean; the form is declared in the vault
(templates, directory specifications). Curation belongs to a new role `vault_auditor` (read-only, launched
by the main session at the end of work on a specification; this is not `consistency_checker`, which checks the
agent library). Fixes are always made by the kind's author — as a successor.

*What A1 changes:* there is no manager agent in either profile; the main session itself asks you the questions;
nine obligations end up in one context; whoever must wait for the opponent wants to
move on themselves. *What A3 changes:* the TPM and `domain_expert` merge into `product_analyst`, the modeller
remains the opponent; an agent is needed on lean. The vault form does not change because of this; there are only two links:
in option 1 no writer types a number by hand (the `resolve` script is in everyone's path), in the 2nd and
3rd the verdict record note is written by the main session from what the judging runs returned.

**Three spellings of a composite identifier (concerns options 2 and 3).**

| | A. As in the revision | B. With a dot, as in FPF | C. The identifier is the first alias |
|---|---|---|---|
| Example | `billing_account_2`, `REQ-12_2` | `billing.account.2`, `REQ.12.2` | either of the two, but in `aliases[0]` |
| Where it lives | the `spec_id` field with a template; file name = `spec_id`; no `aliases` | the same | `aliases`; file name = alias |
| What it revokes | the identifier item of D-015 (opened by you) | the same; **D-006 is not affected**, it speaks only of `aliases` `[C]` | D-015 and the D-006 item "the first alias is `<TYPE>-<NNNN>[-<slug>]`" (follows from the D-015 item you opened, but must be named); with a dot — also the D-006 character set (**not opened, must be asked**) |
| Readability | parts and words inside a part are separated by similar signs; `REQ-12_2` reads worse | part boundaries are visible; closest to `A.15.10`, `GOALS.7` | as for the chosen spelling |
| Lynkeus | a field template is seen in kadmos only with the separator `-` and the sets "upper case / lower case / digits" `[C: requests/.vault-spec.txtpb]`; a word with a hyphen inside (`REQ-12`, `ledger-account`) does not occur `[U]` | `REQ.12.2` fits the seen template more precisely (words without a hyphen), separator `.` `[U]`; a multi-word key — the same question | the "typed identifier" role is tied to `aliases`, and its descriptor can only do "prefix + width" `[C: .vault-spec.txtpb, line 35; vocabulary/.vault-spec.txtpb]` — a new capability is needed `[U]` |
| Obsidian | a name without dots — no known risks; suggestion by a word in the file name `[U]` | the root specification of kadmos allows a dot in names and forbids only a trailing dot `[C: entry_names]`; how Obsidian resolves `[[billing.account.2]]` is not checked `[U]`; the last part is always digits, so the name does not look like an extension | the same as for the chosen spelling |
| What it leaves open | can later be moved into `aliases` by naming one item of D-006 | a later move into `aliases` will require opening the D-006 character set | one identifier carrier for all kinds (today decisions have an alias) |
| Door | after the first landed note the spelling does not change (D-042) | the same | the same |

The cheapest check for A and B is the same: a trial Obsidian vault of six files (ten minutes)
and one Lynkeus run on the field template. In the 2nd and 3rd options with spellings A and B one
vault will have two identifier carriers: `aliases` for decisions, questions and numbered kinds,
`spec_id` for named ones; spelling C removes this at the cost of D-006.

**S9 — the common procedure** (the options below show only the difference).

| Step | Who performs it (personal profile, A2) | Who performs it (work profile, lean) |
|---|---|---|
| 1. Find dependents: live notes of kinds kept current with a link to the replaced or withdrawn note or to the closed question | the run that made the change, with the `dependents` command (search by file name — links inside the vault go by name); later Lynkeus | the same |
| 2. Distribute: the author of the change judges the dependents of its own kinds and returns a list of the others' | the `domain_modeller` run → the main session launches one run per author role | `domain_modeller` (it is deployed on lean) → the main session judges the requirements itself |
| 3. Judge: does the phrase around the link say the same thing against the successor | `product_manager` — requirements and goals; `domain_modeller` — concepts, invariants | the main session; `domain_modeller` |
| 4a. "Holds" | the judge changes the link's target (and the relation field, if there is one); the reason is recorded | the same |
| 4b. "Does not hold" / "holds only against the old meaning" | the kind's author writes a successor (`change: context`), its dependents enter the procedure | the same |
| 4c. "Undecided" | nothing is edited; a new open question is created, whose `blocks` names the dependent note | the same |
| 5. Visibility of the undecided | the `health` report at the start of every session on the specification; `show <id>`; in Obsidian — the backlink from the question `[U: whether Obsidian shows links from properties in backlinks]` | the same |
| 6. Enforcement: "the diff of a landed body touches only link targets within the successor chain" and "every unsettled dependent is named in the `blocks` of an open question" | a Git hook `pre-commit` and `pre-merge-commit` in the hooks directory the playbook already deploys globally (today there is one `prepare-commit-msg` there `[C]`); later Lynkeus | the session runs the same check and says "ready to commit"; the commit is made by the vault's owner; the same hook, if the vault is a Git repository `[U]` |
| 7. Who is told | you: always "does not hold" on an accepted requirement or goal; in a batch — "holds" after a change of meaning | the same |

What is in none of the options: a doubt mark **on the dependent note itself** (the revision
accepted the strict reading — after landing, only lifecycle fields and
repointed links are written in frontmatter). If you want to see the doubt by opening the note itself, that is your answer to
question V4. A fast-forward merge does not run hooks; `--no-verify` bypasses them; then what remains is the
`health` report at the start of the next session.

---

### Option 1. "Numbers stay" (KN + A2)

**Essence.** All new kinds get a number with a slug in today's form: `REQ-00012-refund-window`,
`INV-00003-…`, `TERM-007-account`, `DOM-001-billing`. Every edition is a new number. So that nobody
types or invents numbers, the writer puts a placeholder `[[?account|the account]]` in the text, and a
script substitutes the number by the `preferred` / `admitted` words of the concepts in the note's domain; numbers are issued by
a tool. The kadmos identifier rules do not change at all.

**In practice.**

| What | Key | Path |
|---|---|---|
| Requirement | `REQ-00012` | `requirements/2026/12/REQ-00012-refund-window.md` |
| Invariant | `INV-00003` | `invariants/2026/12/INV-00003-account-has-one-payer.md` |
| Concept | `TERM-007` | `vocabulary/billing/TERM-007-account.md` |
| Decision, question | `D-012`, `OQ-007` | as today |

From one identifier the file is found by the search `**/REQ-00012-*.md`; the path cannot be derived from the key
(it contains the year and month). Homonym: `vocabulary/billing/TERM-007-account.md` and
`vocabulary/identity/TERM-019-account.md` — they differ by number and folder, the slugs are the same;
each has `distinct_from` pointing at the other.

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
aliases: ["REQ-00012"]
bounded_context: ["billing"]
kind: functional
status: proposed
change: new
refines: []
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
# REQ-00012: Refund within fourteen days

## Demand

When a customer asks for [[TERM-008-refund|a refund]] within fourteen days of a charge on a
monthly plan, the system returns the full charge to [[TERM-007-account|the account]] that was
charged, without a support agent taking part.

## Acceptance

Given a charge made on 1 March, when the customer asks for a refund on 15 March, then the full
charge is back on the charged account and its history shows a refund. ^a1

Given the same charge, when the customer asks on 16 March, then the request is refused and the
reason is shown. ^a2

## Why

Refunds are the most frequent reason to write to support, and
[[D-014-fewer-support-contacts-is-billings-goal|billing's goal is fewer such contacts]]. The money
goes back where it came from because
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
The demand covers monthly plans; annual plans are the subject of
[[OQ-007-refund-window-for-annual-plans|the question of their window]].
```

**S9 step by step.** The modeller lands `TERM-031-account` (`meaning`) and `TERM-032-refund`
(`reword`), buries `TERM-007` and `TERM-008`. It repoints the link to refund in `REQ-00012` itself
(a rewording). It judges its own `INV-00003` itself: does not hold → `INV-00009` (`context`).
It returns: "`REQ-00012` links to `TERM-007`, that is not mine". The main session launches
`product_manager`; the verdict is "holds"; the link's target changes from `TERM-007-account` to
`TERM-031-account`. The difference from the common procedure: in the diff one number has changed to another, in no way
related to it — the edit cannot be checked by eye, its correctness is held only by the `guard` check
`[R2-F13]`; the reason for the verdict in the candidate lies in the commit trailer `Revalidated: …`. **Acceptance
condition:** the reason is written as a record note in the vault (as in options 2 and 3), because in the
work profile the commit is not made by the session, and because a trailer cannot be read in Obsidian.

**What changes in kadmos.** New kinds `requirement`, `invariant`, `domain`; the `term` kind gets
a status, succession fields and term fields. One decision takes precedence over item 3 of D-062 and
item 3 of D-064 — this is your ruling; successors of two standards (`landed-note-lifecycle`,
`kadmos-links`); the writing standard. The description of the `term` fields in D-005 is refined (you did not name this, but
D-005 remains the authority on the kind, home and layout — **must be asked, formally**). D-015 and
D-006 are not affected. A goal is recorded as a decision (`D-014`); there is no "goal" kind.

**What changes in the agents.** Section 2.0, plus: the `resolve` script is in the path of every writer;
the hook rejects a commit with a leftover placeholder `[[?`.

**Pros.**
- Not a single new door on identifiers: the form already exists in kadmos and in daidalos
  (`INV-00017`); the descendants' notes are already notes of this kind, nothing happens to them.
- The shortest list of what is revoked; the gate is passed without questions to you, except the formal one on D-005.
- The smallest agent migration; `FR-n`, `INV-n` are carried over by rewriting, the old numbers stay
  in `former_ids`.
- Does not depend on Obsidian's behaviour with the new names or on the Lynkeus templates.

**Cons and open matters.**
- **Against your remark**: a concept is still reached by number; the word is only in the slug
  and in the script's suggestion. A person in Obsidian types the word and picks the file by the slug `[U]`.
- Every change issues a number (10 a week `[H]`); safe issuing rests on Lynkeus,
  which does not exist yet (issuing at landing with a rewrite of the temporary number). Until then — a
  merge hook that does not cover fast-forward.
- An identifier in a commit message "dies" at the next successor; the element is the `supersedes`
  chain, which a tool walks.
- A goal is a decision, that is, a permanent statement in a record kind; it changes only by a new decision.
- Composite identifiers that unfold into a path — the direction you invited — are not
  used.

**One-way doors.** The names of the kinds and their homes; the width of the numbers (`TERM` — three digits per the declared
specification, `REQ`/`INV` — five). **Reversible before them:** everything in section 4; the trial migration into a branch.

**What it depends on and how to check.**
- Lynkeus: issuing a number at landing — request the landing contract; meanwhile count
  duplicate numbers in the Git history.
- Obsidian: suggestion by the word in the slug — a trial vault.
- Hooks: section 2.0, step 6 — one commit and one merge on the work machine.
- Your answer: whether `TERM-007-account` is enough (V1).

---

### Option 2. "A name where the key is a word; a number where people cite by number" (NE-w + A2)

**Essence.** Concepts, domains, goals and mappings between domains get a composite identifier
"domain + key + edition number", which unfolds into a path by a rule and stands in every raw
link. Requirements and invariants keep a number, as in option 1 and as already lies in daidalos.
This is the literal reading of your «номера оправданы в части случаев, но лишни в другой» ("numbers are justified in some cases but superfluous in others"). The door to
composite identifiers for requirements (option 3) stays open and waits for observations.

**In practice** (spelling A; in spelling B — `billing.account.1`, `goal.fewer-support-contacts.1`).

| What | Key | Path of the live edition |
|---|---|---|
| Requirement | `REQ-00012` | `requirements/2026/12/REQ-00012-refund-window.md` (as in option 1) |
| Invariant | `INV-00003` | as in option 1 |
| Concept | `billing_account_1` | `vocabulary/billing/billing_account_1.md` |
| Domain | `domain_billing_1` | `domains/domain_billing_1.md` |
| Goal | `goal_fewer-support-contacts_1` | `goals/goal_fewer-support-contacts_1.md` |
| Verdict record | `2027-01-14-billing-account-per-contract` | `revalidations/2027/01/…` |
| Decision, question | `D-012`, `OQ-007` | as today |

A buried edition is `graveyard/<year>/<month>/<the same name>`. The key is a mnemonic chosen at
issue, not "the current word": it is never issued again; for a Russian term it is a Latin
transliteration or a gloss, and the term itself lies in the `preferred` field. Homonym:
`vocabulary/billing/billing_account_1.md` and `vocabulary/identity/identity_account_1.md` — the raw
link itself says which meaning is meant.

```markdown
---
note_id: "20261206094200"
created: 2026-12-06
type: note
subtype: term
gov_self_evolvement: false
retention: active
language: en
spec_id: "billing_account_1"
bounded_context: ["billing"]
preferred: "account"
admitted: ["billing account"]
forbidden: ["wallet", "customer"]
former: []
category: entity
distinct_from: ["[[identity_account_1]]"]
status: accepted
change: new
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/2"
---
# Account (billing)

An account is the running record of what one [[billing_payer_1|payer]] has been charged, has paid
and has been refunded. It has exactly one payer and one currency.

It is not [[identity_account_1|the account a person signs in with]]: one sign-in may pay through
several billing accounts, and a billing account outlives the sign-in that opened it. It holds no
money, which is why "wallet" is not a word for it.

A company with one sign-in and two cards has two accounts.
```

The requirement is the note of option 1, in which the links to concepts are written
`[[billing_refund_1|a refund]]` and `[[billing_account_1|the account]]`, and "why" links to
`[[goal_fewer-support-contacts_1|the goal of fewer such contacts]]` instead of a decision.

**S9 step by step.** The modeller lands `billing_account_2` (`meaning`) and `billing_refund_2`
(`reword`); the `_1` files go to `graveyard/2027/01/` under their own names. In `REQ-00012` the link to
refund changes by one character (`_1` → `_2`) — by the modeller, without judgement. It replaces `INV-00003` with
`INV-00009`. The product role judges the requirement: "holds"; `billing_account_1` →
`billing_account_2`. The main session writes one record note per set of changes (the body is shown; in frontmatter — `subtype: revalidation`, `of`, `covers`):

```markdown
# Account becomes the record of one contract

## Verdicts

[[REQ-00012-refund-window|The fourteen-day refund]] holds: it speaks of the account that was
charged, however many payers stand behind it, and its link is repointed.
[[INV-00003-account-has-one-payer|The rule of one payer per account]] does not hold for a jointly
signed contract and is replaced by [[INV-00009-charge-names-one-payer|the rule that every charge
names one payer]].
```

The difference from option 1: any reviewer checks the edit of a link to a concept by eye; the raw
link shows that this is the first edition, and one listing of `billing_account_*` shows whether there is a newer one.
Links to requirements and invariants behave as in option 1.

**What changes in kadmos.** Kinds `requirement`, `invariant`, `domain`, `goal`, `revalidation`;
`term` is reworked and loses the `TERM` descriptor (kadmos has no notes of this kind `[C]`);
`term-mapping` — at the first need. A decision takes precedence over the identifier item of D-015 for
`term`, `domain`, `goal`, `term-mapping` (a typed identifier in a declared field with a
template, no alias, file name = identifier) — **you opened it**. The D-062/D-064 items — as in
option 1. D-005: the fields and the identifier of `term` change — **ask formally**. D-006 — according to the
chosen spelling (section 2.0): A and B do not touch it, C does. The roadmap items
`requirement-and-adr-subtypes` and `specification-subtype` get a different answer — these are plans, not
decisions.

**What changes in the agents.** Section 2.0. The modeller chooses a key for each concept (judgement, not
rewriting). The record note is written by the main session.

**Pros.**
- Answers your remark where it was made: a concept has no counter; the key reads in the
  link, in the file explorer and in code; homonyms are distinguishable without opening the file.
- The identifier unfolds into the path of the live edition by a rule — for the kinds where you
  invited it.
- The first door opens where there is not a single landed note and no observations against.
- Requirements and invariants match daidalos in form; the question "two forms in descendants" does not arise.
- Number issuing is needed 1.7 times less often (6 against 10 a week `[H]`); 32 of the 44 weekly link edits
  are checked by eye `[H]`.
- The reasons for S9 verdicts can be read in the vault; a goal has its own kind with status and succession.

**Cons and open matters.**
- Two identifier regimes in one vault and (in spellings A, B) two identifier carriers.
- For requirements and invariants all the cons of option 1 remain: a number per change,
  dependence on Lynkeus issuing, a link edit that cannot be checked by eye.
- Every rewording of a concept edits every dependent note (by one character); a concept is on
  average linked to eight notes `[H]`.
- Relations between elements (`distinct_from`, `broader`) name editions: a rewording of the
  *identity* concept repoints a field on the *billing* concept.
- A concept's identity is tied to its domain: a move to another domain is a new element.
- The records kind grows by roughly one note per element per year `[H]`.
- More new kinds than in option 1 (five and a reworked `term` against three to four).

**One-way doors.** The name of the concept kind (`term` or another); the identifier spelling (section
2.0); the homes `vocabulary/<domain>/`, `domains/`, `goals/`; after the first records — the `revalidations/` home.
**Reversible before them:** section 4; a trial migration of one project's glossary into a branch — notes in a branch
are not landed and are renamed freely.

**What it depends on and how to check.**
- Obsidian: suggestion by a word inside the file name without an alias; for spelling B — resolution of a link
  with dots; links from properties in backlinks. One trial vault, ten minutes.
- Lynkeus: a field template with the chosen separator and a word with a hyphen; a kind without a descriptor (precedent —
  `external-feature-requirement`); "a base is not issued again" taking `graveyard/` into account — new.
  Check: one run on three notes. Number issuing — as in option 1, at a smaller volume.
- Hooks: as in option 1.
- Your answers: V1 (including the spelling), V4.

---

### Option 3. "Composite identifiers for the whole specification" (NE-n + A2)

**Essence.** Everything in option 2, plus requirements and invariants: a number is issued once per
element, and the edition is the last part of the identifier (`REQ-12_2` or `REQ.12.2`). A rewording
issues nothing; the element is visible in every link; the identifier unfolds into a path for all
kinds of the specification. Decisions and questions remain `D-NNN`, `OQ-NNN`.

**In practice** (shown in spelling B, so that it is visible in full; in spelling A —
`REQ-12_1`, `billing_account_1`).

| What | Key | Path of the live edition |
|---|---|---|
| Requirement | `REQ.12.1` | `requirements/REQ.12.1.md` |
| Invariant | `INV.3.1` | `invariants/INV.3.1.md` |
| Concept | `billing.account.1` | `vocabulary/billing/billing.account.1.md` |
| Domain, goal | `domain.billing.1`, `goal.fewer-support-contacts.1` | `domains/…`, `goals/…` |
| Decision, question | `D-012`, `OQ-007` | as today |

Homonym — as in option 2: `billing.account.1` and `identity.account.1`.

```markdown
---
note_id: "20261206101500"
created: 2026-12-06
type: note
subtype: requirement
gov_self_evolvement: false
retention: active
language: en
spec_id: "REQ.12.1"
bounded_context: ["billing"]
kind: functional
status: proposed
change: new
refines: []
supersedes: []
superseded_by: []
authorship: agent
run: "refunds/1"
---
# Refund within fourteen days

## Demand

When a customer asks for [[billing.refund.1|a refund]] within fourteen days of a charge on a
monthly plan, the system returns the full charge to [[billing.account.1|the account]] that was
charged, without a support agent taking part.

## Acceptance

Given a charge made on 1 March, when the customer asks for a refund on 15 March, then the full
charge is back on the charged account and its history shows a refund. ^a1

Given the same charge, when the customer asks on 16 March, then the request is refused and the
reason is shown. ^a2

## Why

Refunds are the most frequent reason to write to support, and this demand serves
[[goal.fewer-support-contacts.1|the goal of fewer such contacts]]. The money goes back where it
came from because
[[D-012-refunds-return-to-the-paying-instrument|a refund always returns to the paying instrument]].
The demand covers monthly plans; annual plans are the subject of
[[OQ-007-refund-window-for-annual-plans|the question of their window]].
```

**S9 step by step.** As in option 2, but uniformly: `billing.account.2` (`meaning`),
`billing.refund.2` (`reword`); in `REQ.12.1` both edits are one character each; the invariant `INV.3.1`
is replaced by `INV.3.2` (`context`) — the same base, the same element is visible. The verdict record
links to `[[REQ.12.1|The fourteen-day refund]]` and to both editions of the invariant. Two branches
writing the next edition of the same requirement collide on the file path — a Git conflict instead of
a silent duplicate number.

**What changes in kadmos.** As in option 2, and the identifier item of D-015 also yields for
`requirement` and `invariant` (**opened by you**). New compared with option 2: the homes of requirements and
invariants are flat, without year and month (otherwise the path cannot be derived from the key); the `invariant` kind in
a descendant vault that already holds `INV-00017` gets **two identifier forms or a separate kind**.
The rule "a descendant extends, does not override" and D-042 allow this only as the addition of a second
form; **you have not decided this — must be asked** (V2).

**What changes in the agents.** Section 2.0. Migration: `INV-3` from `domain_model.md` keeps its number
(`INV.3.1`); the old `FR-n` stay in `former_ids`.

**Pros.**
- Follows the direction you invited most fully: a composite identifier on all kinds of the
  specification, unfolds into a path, reads like an FPF identifier.
- Element and edition are visible in any raw link, in a commit message and in a code anchor; "is there
  a newer one" is one file listing.
- Counter issuing — less than once a week `[H]`: the dependence on Lynkeus automation almost
  disappears; parallel branches give a conflict, not a duplicate.
- All 44 weekly link edits are checked by eye `[H]`.
- One identifier regime for the whole specification.

**Cons and open matters.**
- The requirement file name is mute in the file explorer (`REQ.12.1` without a slug) and has no suggestion by word; a word
  can be added to the name only at the cost of the path no longer being derivable from the key.
- A second identifier form next to those already landed in descendants — observable for the invariants of
  daidalos; nothing is known about requirements in descendants.
- Every rewording of a requirement or invariant edits the dependent notes (by one character).
- Flat homes: hundreds of files in one directory `[H]`; a departure from the dated layout that
  `SK/config` already describes for `requirements/`.
- The longest list of what is unverified in Lynkeus and Obsidian of the three options.
- The largest number of doors closed at once.

**One-way doors.** Everything from option 2, plus the spelling and flat homes for requirements and
invariants. **Reversible before them:** section 4; this option is reachable from option 2 later (the
`REQ-000NN` notes then stay as they are, new elements come in the new form — the same "two forms"),
the reverse movement is impossible.

**What it depends on and how to check.**
- Everything from option 2.
- Your answer V2 on descendants; confirmation by one identifier per kind from daidalos, apme, nomos.
- Frequency: if requirement rewordings are few, the option buys little beyond option 2 —
  count `reword` against `meaning` in the history of one `spec.md`.
- Narrowing, if the answer to V2 is "invariants take the daidalos form": a composite identifier only for
  requirements, invariants as in option 1. This combination is assembled from the parts considered, but
  **was not itself reviewed**.

---

## 3. Comparison of the top 3 (observations, not scores)

| Characteristic | 1. Numbers stay | 2. Name / number by kind | 3. Composite everywhere |
|---|---|---|---|
| C1 Reading coherence | The note is whole; the raw link has a number and a slug | Whole; a link to a concept shows domain, key, edition; to a requirement — number and slug | Whole; a link to a concept is telling, to a requirement — a mute `REQ.12.1` |
| C2 Link continuity | The old number leads to the buried note; the element is a chain that `show` walks | For named kinds element = base, whether newer — by one listing; for numbered kinds as in 1 | Base and listing for all kinds |
| C3 Fitness of identifiers | The existing form; a counter on all kinds, including terms | Keys on word kinds, numbers on those cited by number — as you said | A number once per element; no counter per change |
| C4 Cost and trace of a change | 1 created + 1 buried + a number; k edits to an unrelated number | The same for requirements and invariants; for concepts no number and a one-character edit | 1 + 1, no issuing; k one-character edits |
| C5 Strength of the vocabulary | Homonyms by folder and number; loss in a mapping — only in the text | Homonyms read in the link; a mapping note with loss; a rename is distinguishable from a redefinition | As 2 |
| C6 Conformance (gate) | Item 3 of D-062, item 3 of D-064 (ruled by you); D-005 fields (ask formally) | The same + the identifier item of D-015 for 4 kinds (opened); D-006 only with spelling C | The same + D-015 for 6 kinds; a second form in descendants (ask) |
| C7 Requirements on Lynkeus | Issuing at landing with a rewrite — load-bearing and does not exist yet | Field template, a kind without a descriptor, a base not issued again; issuing — at a smaller volume | As 2; issuing is almost not needed |
| C8 Economy | 3 new kinds + `term` (4 with the record note per the acceptance condition); script (8 functions + `resolve`); hook; 1 auditor agent; 2 skills | 5 new kinds + `term` (+1 mapping); script without `resolve`; hook; auditor; 2 skills | As 2 |
| C9 Ownership and lean | By arrangement; the same in all three | — | — |
| C10 Migration | Rewriting; old numbers in `former_ids` | A key for each concept — the modeller's judgement; the rest as 1 | Keys for concepts; `INV-n` keeps its number |
| C11 Load of assumptions | Lynkeus issuing; suggestion by slug; a hook on the external vault | Suggestion by file name; template form; a kind without a descriptor; hook | As 2, plus descendants (for invariants — already against) and flat homes |
| C12 Coherence of the whole | Mute number ⇒ `resolve`, `show`, issuing by a tool — all present | Edition in the name ⇒ element by base, check by eye, conflict instead of duplicate — for half of the kinds | The same — for all kinds |
| C13 Running cost (S1) | Main + 2–3 runs; 1 note + 4 loads | The same | The same |
| Notes per live element | 1 | 1 | 1 |
| Link edits in landed dependents per week `[H]` | 44, all to unrelated numbers | 44: 32 by one character, 12 to numbers | 44, all by one character |
| Judgements per week `[H]` | 14 | 14 | 14 |
| Identifiers issued beyond `note_id` per week `[H]` | 10 numbers | 6 numbers | less than one counter |
| Code edits per week `[H]` | 5; the report calls 6 more anchors "current by succession" | the same | the same |
| Compatibility with what is landed in descendants | The same form | The same for requirements and invariants; nothing known about terms in descendants | Two forms for invariants (observable) |

`[H]`: 3 domains, 60 concepts, 120 requirements, 40 invariants, 10 changes a week (6
rewordings, 4 changes of meaning) — the second review's assumption, not a measurement. At any rate of change it
holds that each form edits k dependents per rewording; the difference is whether the edit can be
checked by a person or only by a tool.

---

## 4. Common to all three: what can be accepted first

From reversible to irreversible. Steps 0–3 fix not a single path and not a single identifier.

| Step | What | Reversible? |
|---|---|---|
| 0 | Fixes that are not a choice: `SK/config` and `SK/tla-plus` move to the D-065 anchor form (`config` still has a three-part anchor `[C: line 85]`), drop `anchored_by` and the non-existent `bdd-spec-writer`; `domain_expert` and `domain_modeller` stop naming the `agent-communication` skill, which is excluded from lean | yes |
| 1 | Minute-long checks and answers: a trial Obsidian vault (suggestion by a word in the file name; a link with dots; links from properties in backlinks; what a link into `graveyard/` looks like); one commit and one merge with the hook on the work machine; your answers V1–V6 | yes |
| 2 | Adoptions any option needs: the decision on repointing links (takes precedence over item 3 of D-062 and item 3 of D-064) with successors of two standards; the writing standard; the division into kinds "kept current" and "records"; the mechanics skill; the reading functions of the script and the `health` report; commands pass `VAULT`. These are landed decisions, but they are revoked by a successor, like any decision | yes, by a successor |
| 3 | Trials that land nothing: the specification of one real project is migrated into a vault branch per K0 and per one or two chosen options — rewordings against changes of meaning, the number of dependents and anchors are counted (this will replace the `[H]` assumption); one S1 under A1 against one under today's agent | yes |
| 4 | The first door, where the grounds are strongest: concept — the name of the kind and the identifier form (number with slug or key with edition, and the spelling) | **no** |
| 5 | Doors waiting for a named observation: identifiers of requirements and invariants — after V2 and the Lynkeus landing contract; goal as a kind; the home of verdict records | **no** |
| 6 | Subsequent: mirrors of relations in frontmatter (if Lynkeus checks target types and a reader appears); Codex and Antigravity | — |

Steps 2 and 3 are preparation, not adoption of an option: the `kadmos_note.py` script is a temporary second
implementation of part of Lynkeus's work (kadmos hands vault automation to an external tool), with a
retirement rule for each function. It is the largest unit of new work in any option,
and it is the same in all three, except for `resolve` in the first. The agent arrangement does not stand in any step:
it can be changed at any moment.

---

## 5. Questions to the owner

Only those that separate the options or lift an acceptance condition.

| # | Question | What depends on the answer |
|---|---|---|
| **V1** | For a concept: is `TERM-007-account` enough (a number, the word in the slug), or is the identifier a key with an edition? If a key: the spelling `billing_account_2` or `billing.account.2`, and must it be the first alias (then you open D-006: the format of the first alias, and for the dot — also the character set)? | "Number" → option 1. "Key" → options 2, 3; the spelling is fixed by the first landed note |
| **V2** | daidalos already holds invariants of the `INV-00017` kind and scenarios `SC-…`. Must the project vault have the same identifier form for these kinds, may one kind admit two forms, or may new vaults differ? | "The same" → options 1, 2 (or a narrowed 3: requirements only). "Two forms" / "differ" → option 3 |
| **V3** | Who asks you product questions on the full profile: the `product_manager` agent, whose questions the main session retells (A2); the main session itself under a skill, without a manager agent (A1); one merged analyst, who must then also be deployed on the work machine (A3)? | The arrangement in any option; under A1 your «агент product manager будет нужен» ("a product manager agent will be needed") reads as "a capability", not "an agent" |
| **V4** | The undecided state of the third note: are an open question with `blocks`, the `health` report and the verdict record note enough — or must the mark stand in the frontmatter of the note itself (then after landing not only the lifecycle and links are written, but also service marks)? | What the reader sees on opening the note itself; where the reason for a verdict lives in option 1 |
| **V5** | After a change that the author declared a simple rewording, may the dependents be repointed without a judgement on each (with the right of the dependent's author to reject the label later) — or is a judgement always needed? | "Always" → every rewording costs as much as a change of meaning in all three options: 44 judgements a week instead of 14 `[H]` |
| **V6** | Work profile: is the external vault a Git repository with a main branch into which a hook can be installed? Who commits to it? | Whether S9 enforcement exists outside the personal profile; whether "landed" is defined there |

Answers that bring back the rejected candidates (ask only if you want to): a link should
follow the element, not the wording that was read → IS′; a text per capability of up to
seven requirements is admissible instead of "one requirement — one note" → CP′; D-043 is opened → DF′.

Formal confirmations without a fork: the refinement of the `term` fields against D-005 (all options); the name of the
kind that states a concept — `term` or `concept` (frozen by the first note).

---

## 6. What is unverified and what the assessments rest on

- **Lynkeus was not read or run.** Everything said about it comes from the kadmos specifications: which
  primitives are used there. Not checked: a template separator other than `-`; a word with a hyphen;
  a kind without a descriptor for a new kind; a non-number identifier in `aliases`; any diff check;
  issuing at landing. Your «счётчики будут выдаваться автоматикой» ("counters will be issued by automation") is taken as an intention, not
  as an existing capability.
- **Obsidian was not run.** Not checked: suggestion by a word inside a file name; resolution of a
  link with dots in the name; links from properties in backlinks; how a link into `graveyard/` looks.
- **The hooks were not run.** The global hooks directory exists and contains one
  `prepare-commit-msg` `[C]`; `pre-commit` and `pre-merge-commit` are new work; behaviour on the
  external vault, on fast-forward and in Git clients that do not call hooks is not checked.
- **The descendant vaults were not read.** The only observation is the paragraph of request CAD-FR-32 about daidalos.
  The kadmos vectors are illustrations (in them nomos has `D-00017`); nothing is known about nomos and apme.
- **The rates of change are an assumption** of the second review; not a single real `spec.md` or
  `domain_model.md` was studied. All numbers marked `[H]` follow from it.
- **Not measured:** whether requirements are worse from the main session under a skill than from a separate agent;
  whether the merged analyst loses what the independent expert finds; whether a session answers better
  from several short notes than from one long one.
- **Taken from the candidates without re-checking:** the counts of migration size and of the number of obligations per
  holder; the example notes were checked by me against the basic mandatory fields of the root specification
  of kadmos `[C]`, but not against future directory specifications, which do not exist yet.
- **Combinations that were not reviewed as a whole:** option 1 with a verdict record note
  instead of a trailer; the narrowed option 3 (composite identifiers only on requirements); spelling B
  (dot) combined with the `spec_id` field. All parts were considered by the reviews separately.

---

## 7. Acceptance check against A.7 and STR.18

**A.7** (the checklist and the one-page overview read in the vendored FPF, lines 26728 and 26850). For
each accepted candidate it was checked that the following are distinguished: note / statement / element; concept /
term / identifier / file name / path / link target / visible text; kind / note of a kind; role /
agent description / session / skill / run; a rule checked by a tool / a rule asked of
a role; recommendation / permission / execution. The example notes were reread against the candidates' own
rules. What this changed:
- the identifier and its carrier were merged in the argument "`_`, so as to stay within D-006" — separated,
  hence the three spellings in section 2.0 and the conclusion that the dot does not require D-006;
- the verdict record in KN was tied to a commit that in the work profile is made by a different
  actor (the vault's owner, not the session) — hence the condition on option 1;
- the "record note" and the "note kept current" are distinguished in the permissions, but not in the
  status rule — hence one sentence in the standard;
- an illustration in the vectors was taken for an observation about a descendant — corrected;
- "the product manager capability" and "a product manager agent" are different things; your words
  name the agent, so A1 is accepted only with your answer;
- in IS′ the root is a carrier without a statement, and this contradicts «заметка — единица смысла» ("a note is a unit of meaning").

**STR.18** (decision, checklist and anti-patterns, line 354). Each option is linked by a chain: contribution
for a named user (the reader and the writing session get a key that shows what
is meant; the reason for K8 is your statement, K6 and K7 are recorded defects) → an explained
method → means that exist or are named as missing. What this changed:
- the options are compared at the same scope, including the work being displaced (the Lynkeus stand-in script,
  agent migration) — it is the same, so it is not presented as an advantage of any of them;
- preparation is separated from adoption: steps 0–3 of section 4 fix nothing; a trial in a branch does not
  pass through any door;
- one-way doors are named per option; option 3 is reachable from 2, the reverse is not;
- a changed premise reopens only what depends on it: Obsidian rejecting the dot removes
  spelling B, but not options 2 and 3; the V2 answer "the same form" narrows option 3, but does not touch
  option 2; the impossibility of a hook on the external vault hits all three equally;
- the top 3 is honestly named as one axis, not three strategies.

---

**My preference (separate from the verdicts; the choice is yours).** Option 2. Grounds: it is the only one that
literally carries out your distinction "a number where it is justified, and not where it is superfluous"; it opens
the first irreversible door where there are neither landed notes nor observations against; it matches
daidalos on invariants; it leaves option 3 reachable later. The preference changes to option 1
if the check shows that Obsidian does not suggest a note by a word in the file name, or you
answer V1 with "a number is enough"; to option 3 — if you answer V2 with "two forms are admissible" and
the trial on a real specification shows that requirements are reworded often.

---

## 8. Corrections to the part already read and the mapping of questions

Added when the corpus was trimmed. The file was translated line for line into English in this commit; the Russian text as the owner read it is `git show 7ffc64e:"research_notes/Kadmos spec design/06_acceptance.md"`, and the original run output is in `6800482` (lines 1–137 of the Russian text match it byte for byte); below them
the trim changed one line: the mark `[H]` was added to line 537. Finding identifiers (`R1-…`, `R2-…`)
resolve in `05_revised_candidates.md § 11`.

**8.1 Corrections to lines 1–137.** Status: findings of the corpus check, not decisions.

| Place | What is wrong | What is right | Source |
|---|---|---|---|
| line 3, "Reads without the other research files" | lines 60–62 and 68 name Q-D, Q-E, Q-F, Q-G, Q-I, and the `[05 §n]` marks lead to another file | the Q identifiers are expanded in 8.2 and in `05_revised_candidates.md § 9.3`; `[05 §n]` is section n of that same file | the lines themselves |
| line 115, "the body does not assert the status of another note" | the rule is given for all kinds | it applies to kinds kept current; a record note is dated and says what happened | lines 97–99 |
| lines 56–59 and 68–70, "accepted"; line 117, "The default arrangement is A2" | read as a decision; A2 has no condition | these are acceptance recommendations to the owner; A2 is the default while V3 is open | lines 5–7; line 619 |
| line 57, condition (1) on KN | the one condition has three wordings: "at least in the work profile" (line 57); an unconditional "Acceptance condition" (lines 252–254); an open question about where the reason for a verdict lives in option 1 (line 620, V4). The combination is named unreviewed (line 655) | not resolved and not chosen here either; the answer to V4 decides | the lines named |
| lines 57, 258, 567: "you ruled this", "this is your ruling", "ruled by you" | the revocation of item 3 of D-062 and item 3 of D-064 is called the owner's ruling | the owner ruled that links in an accepted note may be changed; the precedence over D-062 item 3 and D-064 item 3 is the revision's reading | `00_owner_brief.md § 7`, `05_revised_candidates.md § 2.2` |

**8.2 Mapping of questions.** O — rows of `01_goals.md § 8` (with the outcome of each there); Q1–Q9 — questions
of the synthesis: `git show 6800482:"research_notes/Kadmos spec design/03_consolidated_candidates.md"`,
its section 10; Q-A…Q-J — `05_revised_candidates.md § 9.3`; F — `05_revised_candidates.md § 9.2`.

| `01 § 8` | Synthesis | `05 § 9.3` | In this file |
|---|---|---|---|
| O1 | Q3 | Q-A | V4 asks level (b); level (c) is asked only in `05` |
| O2 | Q1, Q8 | Q-D, Q-I | section 5, "bring back" (IS′); Q-I — only in 1.1 |
| O3 | Q6 | — | — |
| O4 | — | Q-B, in part | V2; section 6 |
| O5, O6, O9, O10 | — | — | — |
| O7 | Q5 | Q-G | V3 |
| O8 | — | F1, F2 | section 6 |
| O11 | — | — | V6, for the work profile |
| O12 | — | — | section 4, step 6 |
| — | Q2 | Q-C, Q-B | V1, V2 |
| — | Q4 | Q-H | V5 |
| — | Q7 | Q-E | section 5, "bring back" (CP′) |
| — | Q9 | Q-J | V4, the second consequence; condition (1) on KN in 1.1 |
| — | — | Q-F | section 5, "bring back" (DF′) |
| — | — | — | V6 — new here, from F5 and F14 |
| — | — | — | section 5, formal confirmations — from R1-F20 |

**8.3 Not recounted.** Row C6 of section 3 names "4 kinds" and "6 kinds" under the revocation of the D-015 item;
the revision wrote "five to seven kinds" (line 1373 in
`git show 6800482:"research_notes/Kadmos spec design/05_revised_candidates.md"`; that line is no longer
in the tree). Which count is right has not been established.

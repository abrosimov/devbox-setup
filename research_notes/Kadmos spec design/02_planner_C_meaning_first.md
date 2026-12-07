# Planner C — meaning first: domains, glossary, ontology and their change over time (stage 2 of 4)

Stands on `00_owner_brief.md` (including section 7, the owner ruling received during this stage) and
`01_goals.md`. Three whole candidates are returned. They are not ranked.

**Marks.** `[F path]` fact read in this session (paths without prefix are in `/home/user/kadmos`;
`AG/`, `SK/`, `CMD/` are `roles/devbox/files/dot_ai/{agents,skills,commands}/` in devbox-setup) ·
`[R note tag]` finding of the research notes with its own tag (V = page read, R = recalled, read =
file read by the researcher) · `[O]` owner statement · `[I]` my inference · `[U]` unverified premise
that something in the design rests on.

**Effect of the owner ruling (brief §7).** My draft held a third candidate built on a bounded
`mutable` grant for `vocabulary/` (the D-040 mechanism, which D-054 clause 1 leaves standing
`[F decisions/2026/10/D-040-…md, D-054-…md]`). It is withdrawn; what it would have bought and cost is
kept in section 8 as a record only. No candidate below edits a landed statement, appends to one or
bumps a version in place. All three use the one admitted change — repointing a link to a successor —
and each designs the judgement that goes with it as scenario **S9**. The three now differ in the
carrier of a domain, in what is a note and what is a field, in how formal the ontology is, in where
counters remain, in how the S9 judgement is recorded, and in the agents.

---

## 1. Problem formulations (PSDA.1)

The receiving inquiry is fixed: *how is the meaning of a project's words kept in a kadmos vault so
that statements using those words stay readable, checkable and current through change?*

| # | Formulation | What it makes central | Evidence it needs | What it makes plausible | Carried? |
|---|---|---|---|---|---|
| P1 | **Kinds are missing.** Writers have nowhere to put a concept or a demand (K5). | the list of kinds | cases in descendants (U3) | add kinds | as a part of every candidate, not as a root |
| P2 | **Item identity is missing.** Nothing says what "the same requirement" is across successors (K6, goals §1.5). | the id grammar and a resolver | CAD-FR-32, the daidalos tests on superseded notes | an item key shared by revisions | yes — answered first in every candidate |
| P3 | **Word, meaning, note and identifier are fused.** A term's word sits in the slug, the H1 and the body of one frozen file, so every lexical event (a rename) is forced to be an identity event (a successor), and every meaning event looks like a lexical one. | which of the four parts of an entry is allowed to move, and where each lives | `[F standards/landed-note-lifecycle.md]`: frontmatter may change, body may not; terminology practice `[R glossary §1, §6]`: the meaning of an id never changes, labels do | put designations where change is cheap and meaning where change is loud | **yes — root of candidate A** |
| P4 | **The glossary exists to make statements checkable.** A definition nobody's rule uses is dead weight; a rule that uses an undefined word is the defect. Start from the statement (SBVR: rules only over defined noun and verb concepts `[R glossary §3 V]`). | the sentence form of a rule and what its words must link to | whether writers and Lynkeus can sustain a controlled form | formal statements; concepts and fact types appear only as rules need them | **yes — root of candidate B** |
| P5 | **Definitions, invariants, demands and mappings are one sort of thing — statements with different jobs** (A.6.B: one claim, one job). Four kinds with four lifecycles is the over-design; D-007 has no cases for four. | one lifecycle, one id grammar, one S9 mechanism | implications by field value exist in `vault.v0` `[F .vault-spec.txtpb]` | one kind with a `job` field; the domain becomes a directory | **yes — root of candidate C** |
| P6 | **Immutability is charged to the wrong content.** Fast-moving lexical content pays the price of a decision. | the mutation rule | — | a mutable glossary | **closed by the owner ruling**; its legitimate remainder (designations in frontmatter) lives in P3 |
| P7 | **The vocabulary is written last by a skippable role** (K3). The form is fine; order and ownership are wrong. | who writes a term and when | U7 | vocabulary before requirements; one maintainer | yes — it shapes the agent side of all three |
| P8 | **It is a tool problem.** A resolver walking `supersedes` plus Lynkeus checks would repair today's form (rival account of K6). | Lynkeus | U2 | no change of form | kept as the rival each candidate is tested against (rows C7, C11), not as a candidate: designing Lynkeus is out of scope |

P3, P4 and P5 are materially different: they disagree on what is a note (an entry per concept; a
concept, a fact type and a rule; one statement), on the domain carrier, and on how much is formal.
P2 and P7 are answered inside each.

## 2. Facts and choices shared by all three candidates

These are stated once. Each candidate section says what it adds or does differently; nothing here
is a fourth candidate.

### 2.1 Facts the designs lean on

1. **Frontmatter of a landed note may change; the body may not.** "Three things, and nothing else:
   1. Frontmatter, under the specification of the note's directory. 2. Location … 3. Link targets
   that follow a moved note" `[F standards/landed-note-lifecycle.md]`; "Frontmatter remains editable
   under schema validation" `[F standards/note-editing-rules.md]`. The owner ruling adds a fourth:
   a link target may be repointed to the successor of a buried note `[O brief §7]`.
2. **A flat, undated home with a bare-name file and no counter already exists**: `standards/kadmos-links.md`,
   kind `standard`, no descriptor `[F standards/.vault-spec.txtpb]`. Dated directories are a
   convention of decisions and open questions (D-034) and of retention (D-041), not of every kind.
3. **Subdirectories per bounded context under `vocabulary/` are already accepted**: "При наличии
   bounded contexts — подкаталоги `vocabulary/<context>/`" ("Where there are bounded
   contexts — subdirectories `vocabulary/<context>/`" in English) `[F decisions/2026/06/D-005-…md]`. A
   subdirectory inherits its parent's DirectorySpec ("The directory is dated … and inherits this
   contract" `[F decisions/.vault-spec.txtpb]`).
4. **What `vault.v0` is seen to express in kadmos's own specs** `[F .vault-spec.txtpb and directory
   specs]`: presence, non-empty, membership, a word/separator pattern, uniqueness with vault scope,
   edges with shape, `must_resolve`, `acyclic`, cardinality and `inverse` (every `target_kinds {}`
   seen is empty), implications keyed on a property value (`requires`, `forbids`,
   `retention_state`), a per-kind descriptor (prefix, width), closed ordered `sections` (used once,
   `katoptron/`), mutation mode, retention. Anything else is marked as a demand.
5. **`term` is declared with one required untyped field, `bounded_context`, a `TERM` descriptor of
   width 3, and no notes** `[F vocabulary/.vault-spec.txtpb]`. The first note sets the precedent.
6. **`.` `~` `(` `)` and space are admitted in entry names** `[F .vault-spec.txtpb entry_names:
   0x20–0x21, 0x24–0x29, 0x2B–0x2E, 0x7D–0x7E]`; the set "has not been checked against the Obsidian
   application" `[F same file]`.
7. **Terminology practice agrees with D-064 at the level of meaning**: ids are permanent, the
   meaning of an id never changes, a meaning change is retire-plus-new with a typed pointer, and a
   rename is a new preferred label on the same id `[R glossary §6: OBO V, SNOMED V/R, KGCL R]`.
   FPF F.13 says the same in other words: "Keep the named value, its meaning and its expression
   distinct … A rename cannot supply that decision" and "Leave past texts as written and add
   read-paths" `[F FPF-Spec.md F.13:4, F.13:7]`.

### 2.2 Choices common to the three (each is `[I]` unless marked)

**(a) Meaning in the body, words in the frontmatter.** The body of a concept entry states the
meaning and never contains its own term (ISO 704: a definition must be substitutable for the term
and not repeat it `[R glossary §1 R]`). The designations — preferred term, admitted synonyms,
forbidden synonyms, former terms — are frontmatter fields. Consequence under the accepted rules,
with no extension: a **rename** is a frontmatter edit of one file; a **change of meaning** is a
successor. The two events G5 wants "visibly different" differ at the level of the file system.
`[U]` This uses the frontmatter rule for content a reader cares about; if the owner regards a
preferred term as part of the statement, renames become successors and row C4 worsens for all
three candidates equally.

**(b) Name-keyed identifiers that are the file name.** For kinds whose natural key is a name, the
identifier is `<domain>.<slug>` in lower-case Latin, optionally followed by `~<n>` for the n-th
landed edition (first edition bare). The identifier *is* the file basename and the single entry of
`aliases`, so the identifier is the wikilink target and expands to a path by rule, without a date
and without a counter. This extends D-015's identifier clause; it does not touch `note_id`
(D-014, D-042) or any landed `D-NNN`, `OQ-NNN`, `CAD-FR-NN`.
- The **stem** (identifier without `~n`) names the *item*; the full identifier names one *landed
  edition*. The rule to get one from the other is a string operation. This is the answer to the
  first unsupported dependency in all three candidates; they differ in what else carries item
  continuity.
- The domain is in the identifier because, for a statement, the vocabulary it is read under is part
  of what it is (C.2.1: identity by claim, subject and scheme `[R fpf Q5 inference]`; D-065 item 7:
  "a word reused by two vaults is two terms in two bounded contexts" `[F]`). Moving a statement to
  another domain is therefore restating it: a successor with a new stem, never a rename. This is
  T1 resolved by position, and the cost is stated in each candidate.
- Two branches minting the same identifier produce the same path and therefore a Git add/add
  conflict — loud, before Lynkeus runs. Today's `D-066-slug-a.md` and `D-066-slug-b.md` merge
  silently (K7). `[I]`
- `[U]` Obsidian's handling of a basename containing `.` and `~` in a wikilink was not tested (U6
  family). Fallback separators, in order: `_` for `.` and `-r` for `~`. The grammar stays regular.

**(c) Links are woven by display text.** Every link in a statement body has the form
`[[<identifier>|<the words of the sentence>]]`; the display text is the phrase the sentence needs,
inflected as needed. The basename no longer has to serve as a noun phrase (K9, second mechanism),
and the standard says where the link stands: on the words that name the thing (K9, first
mechanism). A repoint changes the target and never the display text.

**(d) Five change classes, recorded on the successor.** Field `change` (required, closed list):
`new` · `reword` (same meaning, different words; E.15 Δ0–Δ2 `[R fpf Q5]`) · `change` (meaning,
scope, criterion or modality differs) · `split` · `merge`. Retirement is a status. A rename of a
term is not in the list because it is not a successor. Because every edition carries `change`
(first edition `new`), the rule is a membership check that `vault.v0` shows today.

**(e) Statement notes are kept current; record notes are kept as written.** Definitions,
requirements, invariants, rules and mappings are *statements*: a link from a live one to a buried
note is an unsettled dependency (S9). Decisions, open questions, deliberations, changelog entries
and S9 records are *records* of a moment: their links into the graveyard are citations and are
never repointed. This is the line between the owner's new rule and D-064 clause 3 ("References to
the buried predecessor stay valid and are expected" `[F D-064]`), which stays true for records.

**(f) Base repoint rule** (extends D-062; every candidate adds its own way of recording the
judgement):
1. Only the target of a wikilink (or of a frontmatter edge) changes; display text and every other
   byte stay.
2. The new target is reachable from the old one through `superseded_by`.
3. If any edition on that path has `change: reword` only, the judgement was made by whoever
   declared the reword — "no reader is affected" — and the same change set repoints all dependents.
   `[I]` If the owner wants a judgement even for rewords, this clause is dropped and the cost rows
   grow; nothing else depends on it.
4. If any edition on the path has `change`, `split` or `merge`, each live statement that depends on
   the buried note is judged by the role that authors that statement's kind: **holds** (repoint),
   **does not hold** (successor of the dependent), or **undecided** (it stays linked to the buried
   note and is visibly in doubt). After a split the judge chooses which successor the sentence
   means; if the sentence needs both, that is "does not hold".
5. A dependent whose sentence would use a word that is now in the target's `avoid` list does not
   hold, even if its meaning survives: the repoint would leave a forbidden word under a current
   link.

**(g) Requirement, decision, standard (U8).** A *decision* records that someone chose among options
at a time, and why. A *requirement* or *invariant* is a standing statement the product can be
checked against. A *standard* binds the writers of notes. Tests: "would a test of the product check
it?" → requirement or invariant; "does it record a choice?" → decision; "does it bind how notes are
written?" → standard. A definition's change is recorded by a decision only when a choice between
meanings was made (change, split, merge) — not for an added entry or a reword.
`external-feature-requirement` stays exactly as declared in all three candidates: it is a request
one repository files against another, with requester, receiver and an answer
`[F requests/.vault-spec.txtpb]`; a project's own demand is a different thing, and the landed
requests are untouched (O9 default satisfied by not using the permission).

**(h) Ontology budget per feature.** Per new concept: one definition sentence that starts with its
genus, one example, one counter-example, and a `meta_kind` (kind · role · phase · relator · event ·
value — the OntoClean/UFO question "can an instance stop being this and still exist?"
`[R glossary §4 R; inference]`). Per feature: three to seven competency questions. Not affordable,
in any candidate: upper-ontology alignment, reasoning, numeric congruence levels, a term sheet with
nineteen positions (F.17's own gate: "a desire for a tidy table does not by itself meet the gate"
`[R fpf Q1]`).

**(i) Lynkeus marks.** *today* = a primitive seen in kadmos's own specs (2.1 item 4); *barely* =
in the language but hardly used there (typed edge targets, `sections`); *new* = not seen. None of
the three was verified against Lynkeus itself (U2).

**(j) Migration skeleton** (each candidate fills in names). M0 correct `SK/config` and
`SK/tla-plus` to D-065 — independent of everything `[R goals G9]`. M1 kadmos: decisions, spec
edits, standards, templates; no devbox-setup file changes; no consumer affected. M2 devbox-setup:
the note-writing skill and a `tests/deploy` test that pins the skill's kind names, homes and id
grammar to the kadmos distribution (repairs K1); nothing reads the skill yet. M3 commands pass
`VAULT` to the writing roles (K13). M4 **dual write**: the role that owns vocabulary writes notes
*and* still emits `domain_model.md` from them. M5 consumers switch one at a time to "notes first,
`domain_model.md` as fallback" — `AG/code_reviewer.md:248-252` is already written that way
`[R agents §3 read]`. M6 when the last consumer has switched, the legacy file and the `PLANS_DIR`
text are removed; Codex TOML adapters and the Antigravity `resolve_context.py` follow (O12). Every
step can be stopped after; after each, every consumer of 1.3 has its glossary, invariants and ids.

---

## 3. Candidate A — Entry cards

*One note per concept, requirement, invariant and mapping; the domain is a level under each home;
dependencies are declared frontmatter edges, and the S9 judgement is recorded on the dependent
itself.*

### 3.1 The three first answers

- **What a reference refers to.** One landed edition. The stem names the item. A reference is
  *current* when its target is live; *changed since referenced* when its target is buried and the
  referring note does not list it in `keeps`; *deliberately pinned* when it is buried and listed in
  `keeps`. All three states are derived from files; no field holds "current".
- **Carrier of a domain (U4).** A subdirectory under each specification home, with a DirectorySpec
  that pins `bounded_context` to that one value by membership (*today*). The closed list of
  domains is the set of those directories. Opening a domain is a decision note plus three
  directories.
- **U8.** As 2.2(g).

### 3.2 Vault form

| Kind | Home and path | Identifier | Frontmatter beyond the baseline | Body (single-word headings so that `#Heading` works in a `kadmos://` link) |
|---|---|---|---|---|
| `term` (extended, D-005 kept) | `vocabulary/<domain>/<id>.md` | `billing.account`, `billing.account~2` | `bounded_context` · `status` candidate/accepted/superseded/retired · `term` (one string) · `also` · `avoid` · `formerly` · `meta_kind` · `broader` (edge, acyclic) · `part_of` (edge, acyclic) · `change` · `supersedes` / `superseded_by` · `revalidated` · `keeps` · `authorship` | H1 = identifier · `## Meaning` one sentence starting at the genus · `## Limits` one example, one counter-example |
| `requirement` (new) | `requirements/<domain>/<id>.md` | `billing.req.refund-window` | `bounded_context` · `status` proposed/accepted/superseded/retired · `modality` must/must_not/should/should_not (A.2.8: "may" is not a requirement `[R fpf Q4]`) · `uses` (edges to terms, min 1) · `rests_on` (edges to decisions) · `blocked_by` (edges to open questions) · `serves` (optional edge) · `change`, succession, `revalidated`, `keeps` | `## Demand` one sentence, one job · `## Check` how it would be known to be met · `## Grounds` why, and what is open |
| `invariant` (new) | `invariants/<domain>/<id>.md` | `billing.inv.refund-not-above-charge` | as requirement without `modality`, `blocked_by`, `serves`; plus `formerly` for a legacy `INV-n` | `## Statement` prose · `## Predicate` the logical form · `## Grounds` |
| `term-mapping` (new) | `mappings/<id>.md` (flat: it belongs to two domains) | `map.billing.account--identity.account` | `from`, `to` (edges to terms) · `relation` same/narrower/broader/overlaps/disjoint · `status` · `change`, succession, `revalidated`, `keeps` | `## Relation` · `## Loss` · `## Use` good for / not for |

- **Grammar** (one regular rule per kind): term `^[a-z][a-z0-9-]*\.[a-z][a-z0-9-]*(~[1-9][0-9]*)?$`;
  requirement and invariant insert `req.` / `inv.` after the domain; mapping is `map.` + two term
  stems joined by `--`. A domain may not be named `map`. The middle segment exists only to keep
  basenames unique across homes; it is the kind, which never changes.
- **Path expansion (S7).** No middle segment → `vocabulary/`; `req` → `requirements/`; `inv` →
  `invariants/`; `map.` → `mappings/`. `billing.req.refund-window~2` →
  `requirements/billing/billing.req.refund-window~2.md`. If absent there, the note is retained:
  one glob `graveyard/*/*/billing.req.refund-window~2.md` (the file name is kept on burial
  `[F landed-note-lifecycle]`).
- **Counters.** None on the four kinds. Decisions, open questions and the deliberation family keep
  theirs: they are cited by number and have no natural name. Lynkeus mints `note_id` only.
- **Relation vocabulary and where each relation lives.**
  - Concept to concept, closed: `broader` (is-a) and `part_of`, both frontmatter edges, both
    acyclic. A.14 distinguishes component, portion, aspect and phase `[R fpf Q3]`; a software
    glossary affords one `part_of` and marks phases by `meta_kind: phase`. Every other relation
    between concepts is a sentence in `## Meaning` with a woven link — associative, untyped,
    unchecked, on purpose.
  - Cross-domain, closed: the five mapping relations (F.9's same-family kinds `[R fpf Q1]`), as a
    field of the mapping note; loss and bounded use as prose.
  - Statement to its neighbours: `uses`, `rests_on`, `blocked_by`, `serves` as frontmatter edges.
  - Through time: `supersedes` / `superseded_by` with `change`.
  - **Prose and frontmatter (T3).** Each edge target also appears as a woven link in the body.
    The body link is the reading path; the edge is the declared dependency that Lynkeus tracks and
    that S9 is run on. They are repointed together. A body link with no edge is a mention, not a
    dependency, and raises no S9 finding.
- **kadmos files that change.** `.vault-spec.txtpb` and `distribution/vault_spec.txtpb` (admits;
  implications for the new kinds), `vocabulary/.vault-spec.txtpb` (fields; descriptor `TERM`
  dropped), new directory specs for `requirements/`, `invariants/`, `mappings/`; new standards
  `specification-notes.md`, `identifiers.md`, `links-in-prose.md`; a successor of
  `landed-note-lifecycle.md` (the repoint rule); four templates; decisions — one extending D-015's
  identifier clause, one extending D-062 with the owner's repoint rule, one adopting the kinds
  ahead of the D-007 cases by owner instruction (O4).

### 3.3 Concrete notes

`vocabulary/billing/billing.account.md`
```markdown
---
note_id: "20270112094500"
created: 2027-01-12
type: note
subtype: term
gov_self_evolvement: false
language: en
retention: active
aliases: ["billing.account"]
bounded_context: billing
status: accepted
term: account
also: [billing account]
avoid: [wallet, customer]
formerly: []
meta_kind: relator
broader: []
part_of: []
change: new
supersedes: []
superseded_by: []
authorship: agent
---
# billing.account

## Meaning
The running record of what one [[billing.payer|payer]] has been charged and has paid under one
[[billing.contract|contract]].

## Limits
A company with two contracts has two of them, one per contract. The sign-in a person uses to open
the billing pages is not one: that is the [[identity.account|account of the identity domain]].
```

`vocabulary/identity/identity.account.md` (frontmatter differs in: `aliases: ["identity.account"]`,
`bounded_context: identity`, `term: account`, `also: [user account, login]`, `avoid: [user, profile]`,
`meta_kind: kind`)
```markdown
# identity.account

## Meaning
The set of credentials and attributes by which one [[identity.person|person]] is recognised when
signing in.

## Limits
A person who signs in with a password and with a company single sign-on still has one. A service
that calls the API with a key has none: it has a [[identity.service-credential|service credential]].
```
The two entries have the same `term`, different files, different directories, different stems;
nothing can merge them.

`requirements/billing/billing.req.refund-window.md` (S1)
```markdown
---
note_id: "20270112101000"
created: 2027-01-12
type: note
subtype: requirement
gov_self_evolvement: false
language: en
retention: active
aliases: ["billing.req.refund-window"]
bounded_context: billing
status: proposed
modality: must
uses: ["[[billing.refund]]", "[[billing.account]]"]
rests_on: ["[[D-012-refunds-return-to-the-charged-account]]"]
blocked_by: ["[[OQ-007-refund-to-a-closed-account]]"]
change: new
supersedes: []
superseded_by: []
authorship: agent
---
# billing.req.refund-window

## Demand
The system must return every approved [[billing.refund|refund]] to the
[[billing.account|account]] that was charged, within 14 calendar days of the approval.

## Check
For an account charged by card, a refund approved on day 0 shows on that account's statement by
day 14. For an account charged by invoice, it shows as a credit line on the next invoice. Any
approved refund still unpaid on day 15 fails this demand.

## Grounds
The money goes to the charged account and not to a destination the payer picks, because
[[D-012-refunds-return-to-the-charged-account|refunds go back to where the charge was made]]. It is
not settled [[OQ-007-refund-to-a-closed-account|what happens when that account has been closed]];
until it is, this demand is proposed and covers open accounts only.
```
G1 checks: with the brackets stripped every sentence reads the same; there is no parenthesis; no
section is a list of links; one hop answers what, what "account" means here, why, and what is open.
`status: accepted` forbids `blocked_by` (an implication with `forbids`, *today*; an empty list is
an absent key by D-058).

`mappings/map.billing.account--identity.account.md` (fields: `from: "[[billing.account]]"`,
`to: "[[identity.account]]"`, `relation: overlaps`, `status: accepted`, `authorship: agent`)
```markdown
# map.billing.account--identity.account

## Relation
A [[billing.account|billing account]] and an [[identity.account|identity account]] overlap: a
billing account is always opened by a person who holds an identity account, yet one identity
account may open several billing accounts, and a billing account outlives the identity account
that opened it.

## Loss
Read from billing into identity, the balance, the contract and the closed-but-owing state are
lost. Read from identity into billing, the credentials and the sign-in history are lost. Neither
identifier is a key for the other.

## Use
Good for showing a signed-in person the billing accounts they opened. Not for authorisation:
holding the identity account does not make that person the payer.
```

### 3.4 Evolution, step by step

| Event | What is done | Files created / moved / edited | Ids minted | Trace |
|---|---|---|---|---|
| **Reword** of a requirement | successor `billing.req.refund-window~2`, `change: reword`; predecessor `status: superseded`, `superseded_by`, buried; by 2.2(f)3 the same change set repoints dependents and the test's anchor | 1 / 1 / 1 + one target per dependent | 1 `note_id` | `change: reword` on the successor |
| **Change of meaning** of a requirement (14 → 30 days) | successor `~3`, `change: change`, new decision in `rests_on`; predecessor buried; S9 on dependents | 1 (+1 decision) / 1 / 1 | 1 (+1 `D`) | `change: change` + the decision |
| **Rename** of a term | edit `term: billing account`, move `account` to `formerly` or to `avoid` | 0 / 0 / 1 | 0 | `formerly`; Git. The stem keeps the old word; if the old word becomes *forbidden*, re-key by a `reword` successor with a new stem |
| **Change of meaning** of a term | successor `billing.account~2`, `change: change`, a decision if a choice was made; predecessor buried; S9 | 1 / 1 / 1 | 1 | `change: change` |
| **Split** | successors `billing.payer-account` and `billing.ledger-account`, each `change: split`, `supersedes: [billing.account]`; predecessor buried with two entries in `superseded_by` (the edge is a sequence `[F decisions spec]`); S9, never automatic | 2 / 1 / 1 | 2 | `split`; the old stem is not reused |
| **Merge** | one successor `change: merge`, `supersedes` both; both buried; their words go to `also` or `formerly` | 1 / 2 / 2 | 1 | `merge` |
| **Retire** | `status: retired`, buried, no successor; if the word must not return, it is added to `avoid` of the nearest live concept | 0 / 1 / 1–2 | 0 | status |
| **A mapping becomes wrong** | because an end was superseded: S9 on the mapping (its `from` or `to` edge points at a buried note); because the relation was misjudged: successor mapping `…~2`, `change: change` | 1 / 1 / 1 | 1 | as above |

**Split, worked.** `billing.account` is found to cover two things. Landed:
`vocabulary/billing/billing.payer-account.md` ("the standing of one payer under one contract: what
is owed and what is paid") and `vocabulary/billing/billing.ledger-account.md` ("a named line of the
general ledger to which charges are posted"); `billing.account` goes to
`graveyard/2027/02/billing.account.md` with `superseded_by` naming both. What happens to the notes
that linked to it:
- `billing.req.refund-window` has `uses: [[billing.account]]` → finding "unsettled dependency".
  The product holder judges: the sentence means the payer's standing → holds → body link and edge
  repointed to `billing.payer-account`, and `revalidated: ["[[billing.payer-account]]"]` added. The
  sentence still reads "the account that was charged"; `account` is in `also` of the new entry, so
  2.2(f)5 is satisfied.
- `map.billing.account--identity.account`: the modeller judges it does not hold as written (the
  loss paragraph speaks of a balance, which only one half has) → successor
  `map.billing.payer-account--identity.account`, old mapping buried.
- `D-012-…`, a record, cited `billing.account` in its rationale → untouched, by 2.2(e).
- A test with `// ariadne-kadmou[kadmos://oikos/vocabulary/billing/billing.account.md#Meaning]`
  resolves `stale` `[F D-065 clause 3]`; the code's author re-points it.

### 3.5 S9 — is the third note still current?

The owner's case: `billing.req.refund-window` (N3) uses `billing.refund` (N1) and `billing.account`
(N2). N1 and N2 are both revised with `change: change`; the old ones are buried.

1. **Finding the dependents.** Derived, not kept: every live statement note with a frontmatter
   edge whose target is buried and is not in `keeps`. Lynkeus reports it (*new*: edge-to-retained
   target from a live note); until Lynkeus runs, Obsidian's backlinks panel on the buried note
   lists the same notes, and the skill tells the superseding role to read that panel.
2. **Who decides.** The role that authors the dependent's kind (table 3.6): the product-judgement
   holder for a requirement, the vocabulary maintainer for a term, invariant or mapping. The
   superseding role does not decide for another kind; it hands over the list.
3. **Outcomes.**
   - *Holds.* In one commit: both edges and both body links repointed to `billing.refund~2` and
     `billing.account~2`; both successors appended to N3's `revalidated`. The trace is that list
     (a reader sees "carried over by judgement, not originally written against") plus the commit.
   - *Does not hold.* Successor `billing.req.refund-window~2` written against the new entries; N3
     buried.
   - *Undecided.* Nothing is edited. N3 keeps pointing at two buried notes; that *is* the state.
     A reader in Obsidian follows the link into `graveyard/…` and sees `status: superseded` and
     `superseded_by`; a session is told by the skill to treat a statement with an unsettled
     dependency as in doubt; Lynkeus keeps the finding open.
   - *Pinned on purpose.* The buried targets are listed in `keeps` — for instance an invariant kept
     as the description of legacy behaviour still under test.
4. **How the decision is recorded without editing the statement.** By the frontmatter lists
   `revalidated` and `keeps` on the dependent. The *reason* has no place but the commit message —
   a weakness: the joint judgement "N3 holds under the new N1 and N2 together" is recorded as two
   list entries.
5. **Prose link and frontmatter relation.** The edge declares the dependency and is what detection
   runs on; the body link is how a reader gets there. Rule: both are repointed in the same commit;
   a body link without an edge is a mention and is repointed mechanically together with the rest or
   left, at the judge's choice.
6. **What Lynkeus must detect and enforce.** (i) a landed body diff that touches anything but the
   target part of a wikilink — *new* (today's rule admits only moved-target rewrites); (ii) the new
   target is in the `superseded_by` closure of the old — *new*; (iii) after a repoint across a
   `change`, `split` or `merge`, the new target is listed in `revalidated` — *new*; (iv) edge
   targets and body-link targets agree — *new*; (v) a live statement with an edge to a buried note
   not in `keeps` — *new*, reported as a finding, not a failure.
7. **Code.** An anchor stays on the edition it was written against and resolves `stale`; clearing
   it is an edit of the code. An anchor left on purpose cannot say so itself (D-065: no relation in
   an anchor). Proposal, tentative: the buried note carries `anchors_kept: <reason>` in its
   frontmatter, so the choice is made once per retired statement, not per anchor. This is my
   answer to O2 for this candidate, not an owner decision.

### 3.6 Agents

| Kind | Author role (full profile) | Author role (lean) |
|---|---|---|
| `requirement` | product-judgement role, held by the **main session** through skill `product-judgement` | the same |
| `term`, `invariant`, `term-mapping` | `domain_modeller`, the **accountable vocabulary maintainer** | the same (deployed on lean `[F roles/devbox/defaults/main/core.yml:153-174]`) |
| `decision`, `open-question` | any role, per kadmos's own skills (as `SK/config` says today `[R agents read]`) | the same |

- **Product judgement** is a skill the main session adopts; it talks to the owner directly: zero
  relays (O7; T11 resolved toward directness). `technical_product_manager` is cut down to a
  research subagent that returns findings and options and writes no note; on lean it is absent and
  nothing is lost that a note depends on.
- **`domain_expert`** keeps what only it does: challenge. It reads the proposed requirements and
  entries against the domain, returns meaning claims (word, sense, basis, example,
  counter-example), invalidated assumptions and open questions. It writes open questions and
  nothing else. This is where independence lives.
- **`domain_modeller`** lands every vocabulary note from those claims, owns `broader` / `part_of` /
  `meta_kind`, the predicates of invariants, the mappings, the continuity operations (rename,
  split, merge, retire) and the vocabulary side of S9. No duplication: the expert says what is
  true in the domain, the modeller says how the vocabulary hangs together and is the one writer.
- **Note-writing mechanics** live once, in skill `spec-notes` (kinds, homes, id grammar, the
  woven-link rule, the change classes, the repoint rule), listed in the `skills:` of every writing
  role and loaded by the main session; it survives lean.
- **Consistency over time**: `consistency_checker` (kept on lean) gains a second scope — the
  specification notes — and may only raise findings and open questions (T12).
- **Order (P7).** Command `/techne-spec`: the product holder drafts the demand on the branch; a
  word it needs that has no entry is a blocker handed to the modeller before the requirement lands.
  The glossary is written first where it is needed, not last.

### 3.7 Demands on Lynkeus

| Rule | Mark |
|---|---|
| required fields; `status`, `modality`, `relation`, `change`, `meta_kind` from closed lists | today |
| one preferred term per entry (`term` is a scalar, required) | today |
| `bounded_context` equals the directory's domain | today (membership in the subdirectory's spec) |
| `superseded` ⇒ `superseded_by` and burial; `accepted` forbids `blocked_by` | today |
| `broader`, `part_of` acyclic; edges resolve — **circular definition** through the genus; **dangling mapping** | today |
| `uses` has at least one target — the structural floor under **undefined term used** | today (cardinality) |
| edge targets are of the right kind (`uses` → `term`, `from`/`to` → `term`) | barely |
| identifier grammar with `.`, `-`, `~`; file name equals the `aliases` entry | new (a multi-separator pattern was not seen) |
| the same `term` twice in one domain; a word both in `also` of one entry and `term` of another; `avoid` equal to a live `term` — **two preferred terms** | new (scoped uniqueness across fields) |
| **orphan concept**: an accepted entry with no inbound edge | new |
| mapping whose two ends are in one domain | new |
| the six S9 checks of 3.5 | new |
| minting `note_id` | asked by the owner `[O]` |

Without Lynkeus: the path grammar, the directory layout and Git conflicts on equal identifiers
still hold; Obsidian shows broken links, backlinks to buried notes and unlinked mentions of a word.
Left to judgement and said so: whether a definition is circular in its wording, whether a word in a
sentence is undefined (the reviewer's C-10 and the maintainer), whether a mapping's grade is right.

### 3.8 Migration (fills 2.2(j))

M1 as 3.2. M2 `SK/spec-notes/SKILL.md`, `SK/product-judgement/SKILL.md`, `tests/deploy` pin.
M3 `CMD/techne-domain-analysis.md`, `CMD/techne-plan.md`, `CMD/techne-think.md`, new
`CMD/techne-spec.md`. M4 `AG/domain_modeller.md` (writes notes, still emits `domain_model.md`),
`AG/domain_expert.md` (returns claims), `AG/technical_product_manager.md` (research only),
`SK/config`, `SK/agent-communication`, `SK/workflow`. M5 consumers: `AG/code_reviewer.md`, the
three `software_engineer_*`, `unit_tests_writer`, `implementation_planner`, `api_designer`,
`database_designer`, `formal_model_writer`, `observability_engineer`, `SK/tla-plus`.
`se_output.schema.json` needs no change at first — `terms_mapped[].domain_term` and
`invariants_implemented[].id` are free strings `[R agents read]` and accept the new identifiers; a
pattern is added last. M6 as 2.2(j); `defaults/main/core.yml` lean lists; `make validate-claude`.

### 3.9 Scenarios

- **S1** — 3.3. Two sessions (main; modeller if `billing.account` is missing). Notes created: 1–2.
- **S2** — reword: `~2`, dependents and the anchor repointed in the same change set. Change of
  meaning: `~3`; the test's anchor is `stale` and is a finding for its author; an invariant with an
  edge to the requirement goes through S9.
- **S3** — two entries (3.3); mapping (3.3); rename = one frontmatter edit; redefinition = successor
  and S9. A forbidden synonym is a string in `avoid`: the reviewer's C-10 reads the entries of the
  domain that owns the changed path and flags `wallet` in an identifier; the list is also what a
  devbox-setup hook could grep for (not designed here).
- **S4** — the requirement is split into `billing.req.refund-window-card` and `…-invoice`; the
  original is buried; the test's anchor resolves `stale`, its target shows two successors with
  `change: split`; nothing repoints it automatically; the test's author picks one or splits the test.
- **S5** — different names, different files: clean merge. Equal names: add/add conflict. Nothing
  landed is rewritten.
- **S6** — the main session with the two skills writes the requirement; `domain_modeller` is
  deployed on lean and writes the term.
- **S7** — 3.2, path expansion.
- **S8** — the modeller converts one `domain_model.md`: each glossary row → an entry (Context
  column → domain; Aliases → `also`); each `INV-n` → an invariant with `formerly: ["INV-n"]` so
  that joins on the old id still work; the state machine → one invariant note whose `## Predicate`
  is the transition table. During M4–M5 the file is still emitted.
- **S9** — 3.5.

### 3.10 Against the characteristics and goals

| # | Observation |
|---|---|
| C1 | In the four example notes: 0 parenthesised links, 0 list-only links; every link carries display text. A buried target costs one extra hop until S9 is done. |
| C2 | Prose link, edge and anchor each show current / unsettled / pinned from files alone (3.1, 3.5). The reason for a "holds" is only in Git. |
| C3 | One regular rule per kind; no counter on new kinds; id = basename = path by rule; rename leaves the id; re-domain = successor; burial keeps the file name. Landed ids untouched. `.` and `~` in Obsidian `[U]`. |
| C4 | S2: 1 created, 1 buried, 1 minted per step. S3 rename: 1 edit, 0 minted. S3 redefinition and S4: table 3.4. The sort of change is a field. |
| C5 | One meaning per word per domain by file; homonyms are two files; mapping with relation, loss, use; `avoid` catchable; rename ≠ redefinition by construction. |
| C6 | Revises D-015 (identifier clause: per-kind grammar, name keys, `~n`, `aliases` holds the identifier) and D-062 (repoint to a successor, per the owner ruling). Extends D-005. Keeps D-064, D-042, D-043, D-065, D-020, D-061, D-003. D-007: goes ahead of the cases by instruction (O4); expected cases: apme's glossary and invariants, daidalos's scenarios `[R goals 1.3, inference]`. |
| C7 | 7 rules *today*, 1 *barely*, about 10 *new*; the load-bearing new ones are the S9 checks. |
| C8 | 3 new kinds, 1 extended; about 12 new fields; 0 new agents; 2 new skills; 1 new command. |
| C9 | No empty or doubled cell; 0 relays; maintainer = `domain_modeller`; consistency = `consistency_checker`. |
| C10 | 7 stoppable steps; dual write keeps every consumer fed. |
| C11 | Unverified: Obsidian with `.`/`~`; Lynkeus's multi-separator pattern and every *new* check; that subdirectory specs may narrow a field; the descendants' cases. |
| C12 | The agent side needs exactly the properties the vault side gives: the modeller is the one writer because `term` has one home per domain; S9's judge is the kind's author; lean works because the form is in a skill. |
| C13 | S1: 2 sessions. G1(d): 4 notes (requirement, term, decision, open question). |

G1 reached · G2 reached, with reasons only in Git · G3 reached (path derivation included) · G4
reached · G5 reached · G6 reached; a reword after landing still costs a successor (T4 resolved
toward immutability) · G7 reached · G8 partly: many rules are *new* · G9 reached · G10 partly:
`serves` is an optional edge to any note, metrics live in `## Check`; no goal kind (O6 default).
Tensions: T1 toward a sayable id, domain treated as identity; T2 by undated homes; T3 by stating
the dependency twice and checking agreement; T5 by the folder; T7 kept loud; T8 a level under each
home.

**Strongest advantages.** Works on today's rules plus the owner's repoint rule; the cheapest S9
record; closest to what `vault.v0` is seen to check; one writer for the vocabulary.
**Real drawbacks.** Every dependency is written twice (edge and prose link); the reason for a
revalidation has no home; three directories and three specs per domain; the stem keeps a renamed
word.
**What would make it fail.** Lynkeus unable to compare edge and body-link targets — then the two
drift (K10 returns); or the owner counting designations as statement content.

---

## 4. Candidate B — Controlled language

*Rules are written only over defined concepts and fact types; a link's relation is given by the
section it stands in; a domain is a note; the S9 judgement is a note of its own.*

### 4.1 The three first answers

- **What a reference refers to.** One landed edition; the stem names the item — as in A. What
  differs: there are **no dependency edges in frontmatter**. A statement's body links are its
  dependencies, each stated once, and the record of whether it still holds after a change is a
  separate **review note** that covers the whole change set.
- **Carrier of a domain.** A `domain` note; every statement has `bounded_context: "[[billing]]"`,
  an edge that must resolve to a note of kind `domain` (*barely*: typed target). Homes are flat.
  The existing required field is reused; it is untyped today `[F vocabulary/.vault-spec.txtpb]`,
  so a wikilink string already validates. In Obsidian, the backlinks of `billing` are the derived
  list of everything in the domain (T5 without an index).
- **U8.** As 2.2(g), with one addition: requirement and invariant are the same kind, `rule`,
  told apart by `job`.

### 4.2 Vault form

| Kind | Home | Identifier | Frontmatter beyond the baseline | Body (closed, ordered `sections`) |
|---|---|---|---|---|
| `domain` (new) | `domains/billing.md` | `billing` | `status` | `## Scope` two sentences: what is in, what is out. Nothing else, so that it almost never needs a successor |
| `term` (extended) | `vocabulary/` | `billing.account[~n]` | `bounded_context` (edge) · `status` · `term`, `also`, `avoid`, `formerly` · `meta_kind` · `broader`, `part_of` · `change`, succession | `## Meaning` · `## Limits` |
| `fact-type` (new) | `fact_types/` | `billing.account-is-charged-for-payment[~n]` | `bounded_context` · `status` · `subject`, `object` (edges to terms) · `each_subject`, `each_object` any/some/at_most_one/exactly_one · `change`, succession | `## Reading` both directions · `## Population` one true sample, one excluded sample (ORM's population check `[R glossary §3 R]`) |
| `rule` (new) | `rules/` | `billing.R.12[~n]` | `bounded_context` · `job` necessity/obligation/prohibition/admission · `status` · `change`, succession | `## Rule` · `## Check` · `## Grounds` · `## Open` |
| `term-mapping` (new) | `mappings/` | `map.billing.account--identity.account[~n]` | `from`, `to`, `relation`, `status`, `change`, succession | `## Relation` · `## Loss` · `## Use` |
| `review` (new) | `reviews/<yyyy>/<mm>/` | `2027-02-03-billing-account-split` (date and slug, the changelog's file-name pattern `[R identifiers read]`) | `of` (edges to the buried notes) · `covers` (edges to the dependents) · `authorship` | `## Change` · `## Verdicts` prose, one sentence per dependent |
| `goal` (new, G10) | `goals/` | `billing.goal.fewer-refund-tickets[~n]` | `bounded_context` · `status` · `change`, succession | `## Outcome` · `## Measure` one metric with its owner |

- **Where a counter stays.** On `rule` only: `<domain>.R.<n>`, minted by Lynkeus per domain.
  Reason: rules are cited by number in tests, TLA+ properties and review comments (`INV-n`,
  `FR-001` today `[R agents read]`), a rule has no natural name, and a slug would freeze a claim
  that later changes. A rule's file name carries no slug, so a link must carry the claim as its
  display text — which is the woven form. `job` is not in the identifier: an obligation
  re-classified as a necessity keeps its number (T1). Counter and domain give a deterministic
  path, so a double mint on two branches is a Git conflict (2.2(b)). T10 remains: `billing.R.13`
  guessed by a session resolves to a real, wrong rule; the display text is the only human check.
- **Path expansion.** By shape: bare word → `domains/`; `<d>.<slug>` → `vocabulary/`; `<d>.R.<n>` →
  `rules/`; `<d>.goal.<slug>` → `goals/`; `map.…` → `mappings/`; a stem with a verb form cannot be
  told from a term by shape, so `fact_types/` is the second place to look — one lookup, admitted.
- **Relation vocabulary.** Concept to concept: `broader`, `part_of` (edges on the term), and any
  *named* relation as a `fact-type` note with typed ends — the lightest faithful stand-in for an
  object property `[R glossary §3 inference]`. A fact type earns a note only when a second rule
  uses it (F.17's gate of durable reuse `[R fpf Q1]`); before that it is a verb phrase in the rule.
  Cross-domain: the five mapping relations. **Rule to its neighbours: by position.** A link in
  `## Rule` to a term or fact type *is* "uses"; a link in `## Grounds` to a decision or goal *is*
  "rests on / serves", to another rule "refines"; a link in `## Open` to an open question *is*
  "blocked by". Each relation is stated once, in the sentence that needs it (T3 resolved toward
  prose; K10 cannot arise because there is no second statement to disagree with).
- **Competency questions are open questions.** Before modelling a feature, three to seven
  questions the vocabulary must answer are filed as ordinary `open-question` notes; each is
  resolved with `resolved_by` naming the term, fact type or rule that answers it, and is archived
  by the existing implication `[F .vault-spec.txtpb]`. No new kind, and "is the model done?" is
  the count of open ones. `[I]`
- **kadmos files that change.** As A, plus specs and templates for `domains/`, `fact_types/`,
  `rules/`, `reviews/`, `goals/`; the standard for the rule sentence form.

### 4.3 Concrete notes

`vocabulary/billing.account.md` — body as in 3.3; frontmatter differs in
`bounded_context: "[[billing]]"`. `vocabulary/identity.account.md` likewise with
`bounded_context: "[[identity]]"`. Same word, two files, two domain edges.

`fact_types/billing.account-is-charged-for-payment.md` (fields: `subject: "[[billing.account]]"`,
`object: "[[billing.payment]]"`, `each_object: exactly_one`, `each_subject: any`)
```markdown
# billing.account-is-charged-for-payment

## Reading
An [[billing.account|account]] is charged for a [[billing.payment|payment]]; read the other way, a
payment is charged to exactly one account.

## Population
Account A-17 is charged for payments P-1 and P-2. No payment is charged to two accounts: a bill
shared by two payers is two payments.
```

`rules/billing.R.12.md` (S1)
```markdown
---
note_id: "20270112101000"
created: 2027-01-12
type: note
subtype: rule
gov_self_evolvement: false
language: en
retention: active
aliases: ["billing.R.12"]
bounded_context: "[[billing]]"
job: obligation
status: proposed
change: new
supersedes: []
superseded_by: []
authorship: agent
---
# billing.R.12

## Rule
It is obligatory that the system returns each approved [[billing.refund|refund]] to the
[[billing.account|account]] that
[[billing.account-is-charged-for-payment|was charged for]] the refunded
[[billing.payment|payment]], within 14 calendar days of the approval.

## Check
A refund approved on day 0 for a payment charged by card shows on the charged account's statement
by day 14; for a payment charged by invoice it shows as a credit line on the next invoice. An
approved refund unpaid on day 15 violates the rule.

## Grounds
The destination is fixed because
[[D-012-refunds-return-to-the-charged-account|refunds go back to where the charge was made]], and
the limit of 14 days serves [[billing.goal.fewer-refund-tickets|fewer support tickets about refunds]].

## Open
It is not settled [[OQ-007-refund-to-a-closed-account|what happens when the charged account has
been closed]]; until then the rule is proposed and covers open accounts.
```
Another note cites it as `[[billing.R.12|refunds reach the charged account within 14 days]]`.

The mapping note is as in 3.3 (kind, relation, loss, use).

### 4.4 Evolution

Counts are those of table 3.4, with these differences: a rule's reword or change mints no counter
(`billing.R.12~2` keeps the number); a split mints two new counters and retires the old number; a
new verb used by a second rule adds a fact-type note; **every `change`, `split` or `merge` adds one
review note** (S9). Rename of a term is a frontmatter edit as in A.

**Split, worked.** `billing.account` → `billing.payer-account` and `billing.ledger-account`; the old
entry is buried. Notes that linked to it: `billing.R.12` (in `## Rule`),
`billing.account-is-charged-for-payment` (`subject` edge and `## Reading`),
`map.billing.account--identity.account`. One review note is written for the change set:

`reviews/2027/02/2027-02-03-billing-account-split.md` (fields: `of: ["[[billing.account]]"]`,
`covers: ["[[billing.R.12]]", "[[billing.account-is-charged-for-payment]]",
"[[map.billing.account--identity.account]]"]`)
```markdown
# 2027-02-03-billing-account-split

## Change
The entry for [[billing.account|account]] covered both a payer's standing under a contract and a
line of the general ledger; it is replaced by
[[billing.payer-account|payer account]] and [[billing.ledger-account|ledger account]].

## Verdicts
[[billing.account-is-charged-for-payment|Being charged for a payment]] holds for the payer account
and is repointed to it: a ledger line is posted to, never charged.
[[billing.R.12|The refund rule]] holds under that reading and is repointed to the payer account.
[[map.billing.account--identity.account|The mapping to identity]] does not hold as written, because
its loss paragraph speaks of a balance that only the payer account has; it is replaced by
[[map.billing.payer-account--identity.account|a mapping from the payer account]].
```
The verdict on the rule is made *given* the verdict on the fact type — the joint judgement the
owner's case asks about has a sentence of its own.

### 4.5 S9

1. **Finding.** Every live statement whose body (or `subject`/`object`/`from`/`to` edge) links to a
   buried statement. There is no `uses` field to query, so detection needs Lynkeus to read body
   links (*new*), or the backlinks panel of the buried note.
2. **Who decides.** The author role of each dependent's kind. **Who records:** the role that made
   the change opens the review note on its branch and lists `covers`; each judging role adds its
   sentence before the branch lands (the note is free to change until then). A dependent nobody
   has judged by landing time is simply not in `## Verdicts`.
3. **Outcomes.** *Holds* → its links are repointed; the review note says why. *Does not hold* →
   successor; the review note names it. *Undecided* → listed in `covers` with no verdict sentence,
   or not covered at all: it keeps its link to the buried note; a later judgement is a second
   review note (a review is a record and is not edited). *Pinned on purpose* → a verdict sentence
   saying it is kept and why.
4. **Record without editing the statement.** The review note. The dependent changes in link
   targets only and carries no mark.
5. **Prose link and frontmatter.** The prose link is the dependency. Frontmatter holds only
   identity, classification, lifecycle and the typed ends of fact types and mappings.
6. **Lynkeus.** (i) and (ii) as in 3.5; (iii) every repoint across a `change`, `split` or `merge`
   is covered by a review note whose `of` names the old target and whose `covers` names the
   repointed note — *new*; (iv) a live statement with a body link to a buried statement and no
   covering review — *new*, a finding; (v) `## Rule` holds at least one link to a `term`,
   `## Check` is not empty — *new* (section-scoped link checks; `sections` itself is *barely*).
7. **Code.** As 3.5 item 7.

### 4.6 Agents

| Kind | Author role (full) | Author role (lean) |
|---|---|---|
| `rule` with job obligation or prohibition; `goal` | `product_manager` — the TPM agent generalised: goals, metrics, demands | the main session holding the same role through skill `product-judgement` |
| `term` | `domain_expert`, the **accountable vocabulary maintainer** | the same |
| `domain`, `fact-type`, `rule` with job necessity or admission, `term-mapping` | `domain_modeller` | the same |
| `review` | opened by the role that made the change; one sentence per judging role | the same |
| `decision`, `open-question` | any role | the same |

- **Product judgement** stays with an agent in the full profile, for an independent challenger
  (T11 toward independence): one relay — the subagent returns questions, the main session asks the
  owner. On lean the main session holds the role: zero relays. The cell is the same *role* in both
  profiles and a different holder, which is what G7 asks.
- **`domain_expert`** owns meaning: definitions, designations, `avoid` lists, renames — it is the
  glossary maintainer because a rename and a redefinition are judgements about the domain.
  **`domain_modeller`** owns structure: domains, fact types, necessity rules with predicates,
  mappings, `broader`/`part_of`. They touch different kinds, so no cell is doubled. The cost: a
  new term needs the expert for the body and, if it has a genus, agreement with the modeller.
- **Mechanics** in skill `spec-notes` plus `SK/controlled-rules` for the sentence form.
- **Consistency**: `consistency_checker`, findings only.

### 4.7 Demands on Lynkeus

*Today*: required fields, closed lists, one `term`, supersession implications, acyclic and
resolving edges. *Barely*: `bounded_context` and `subject`/`object`/`from`/`to` typed by kind;
closed sections per kind. *New*: the identifier grammars; **minting `<domain>.R.<n>` per domain**
(the owner said counters will be minted `[O]`; per-domain scope is an added demand); the scoped
uniqueness checks on words; orphan concept and orphan fact type; body-link extraction with the
section a link stands in; all S9 checks. Without Lynkeus: paths, Git conflicts, Obsidian
backlinks — and nothing checks that a rule's sections hold the links they should. The proportion
of *new* is the highest of the three.

### 4.8 Migration

As 2.2(j), with: M2 two skills; M4 both domain agents and the TPM change; `INV-n` rows become
`rule` notes with `job: necessity` and `formerly: ["INV-n"]`; `FR-001` items become `rule` notes
with `job: obligation`; glossary rows become terms; the Context column becomes `domain` notes. M5
consumers that read "invariants" filter `rules/` by `job` — a query, where A gives a directory.

### 4.9 Scenarios

- **S1** — 4.3; three sessions at most (product manager, expert for `billing.account`, modeller for
  the fact type if a second rule uses it).
- **S2** — reword → `billing.R.12~2`, repointed in the change set. Change → `~3` plus a review note
  covering whatever linked to it; the test's anchor is `stale`.
- **S3** — two term files, two domain notes, the mapping note; rename = frontmatter edit by the
  expert; redefinition = successor + review note.
- **S4** — split into `billing.R.31` and `billing.R.32`; `billing.R.12` buried; the anchor on
  `rules/billing.R.12.md` resolves `stale` and names two successors; the review note says which
  half the existing test exercises, as a hint to the code's author.
- **S5** — two branches both take `billing.R.13`: the same path, a Git conflict; the later branch
  renumbers its own unlanded note and its own links. Nothing landed is rewritten. Terms as in A.
- **S6** — the main session with the skills writes the rule; expert and modeller are deployed on
  lean.
- **S7** — 4.2; `billing.R.12~2` → `rules/billing.R.12~2.md`, else the graveyard glob.
- **S8** — 4.8.
- **S9** — 4.5, with the worked review note in 4.4.

### 4.10 Against the characteristics and goals

| # | Observation |
|---|---|
| C1 | 0 parenthesised and 0 list-only links in the examples; the rule sentence is denser (four links in one sentence) and "It is obligatory that" reads stiffly. |
| C2 | States are derived from the link target plus the existence of a covering review; the reason is prose in a note. |
| C3 | Names for vocabulary, a per-domain counter for rules with the reason given; rule ids survive reword and reclassification of job; dense counter (T10); fact types need one lookup. |
| C4 | As A plus one review note per meaning change; fewer mints for rules (the number is kept). |
| C5 | As A, plus named relations with typed ends and a population check. |
| C6 | As A (D-015, D-062 revised; D-005 extended). `review` is a new record kind in the spirit of "a review is a note of its own" `[F landed-note-lifecycle]`. D-007: six kinds ahead of cases. |
| C7 | The heaviest: body-link extraction by section and review coverage are new and load-bearing. |
| C8 | 6 new kinds, 1 extended; 0 new agents (one renamed and widened); 3 skills. |
| C9 | No empty or doubled cell; 1 relay in full, 0 on lean; maintainer = `domain_expert`. |
| C10 | Same steps; consumers of invariants must filter by `job`. |
| C11 | Adds to A's list: typed edge targets, sections per kind, per-domain minting, and that writers sustain the sentence form. |
| C12 | The split of the two domain agents follows the split of kinds; the review note needs both roles on one branch — a coordination demand the commands must carry. |
| C13 | S1: up to 3 sessions. G1(d): 5–6 notes (rule, term, fact type, decision, open question, goal). |

G1 reached, denser · G2 reached, with the reason recorded · G3 reached; rule path by rule, fact
type by lookup · G4 reached; acceptance in `## Check`, written once by the rule's author · G5
reached and exceeded · G6 reached at a higher note count · G7 reached · G8 partly — the largest
share of *new* · G9 reached · G10 reached with one kind.
Tensions: T3 toward prose; T8 a field that is an edge; T10 accepted for rules; T11 toward an
independent agent; T9 strained hardest.

**Strongest advantages.** Each relation is stated once, where it is read; the S9 judgement is
recorded with its reasons and across the whole change set; undefined vocabulary is visible by
construction in a rule sentence; rule numbers survive rewording.
**Real drawbacks.** Six kinds before a single case was read; the most Lynkeus work, and until it
exists nothing ties a rule's links to its sections; a review note per meaning change; rule ids are
mute and dense.
**What would make it fail.** Lynkeus not reading links by section; writers (models) drifting from
the sentence form — no study covers agents maintaining such a form over time `[R glossary §7 gap]`.

---

## 5. Candidate C — One statement kind

*Definitions, invariants, demands and mappings are one kind with a `job` field and one lifecycle;
a domain is a directory that holds all of them; the S9 judgement is an ordinary open question.*

### 5.1 The three first answers

- **What a reference refers to.** One landed edition; the stem is the item — as in A and B.
  Continuity and doubt are carried entirely by kinds kadmos already has: `supersedes` for the
  chain, `open-question` for "does this still hold?".
- **Carrier of a domain.** A directory `spec/<domain>/` holding every statement of the domain.
  With one kind there is one home, so a domain can be a folder of *everything* without breaking
  D-043 — which no multi-kind design can do (T8). A reader opens one folder and has the domain.
- **U8.** As 2.2(g); a definition, an invariant and a demand differ by `job`, not by kind.

### 5.2 Vault form

One new kind, `statement`, home `spec/<domain>/<id>.md`. The declared `term` kind stays as it is,
unused by this candidate (a descendant "may add, never redefine"; it is not obliged to use).

| `job` | Identifier (examples) | Fields required by implication on `job` (*today*: implications keyed on a property value) | Body |
|---|---|---|---|
| `definition` | `billing.account` | `term`; optional `also`, `avoid`, `formerly`, `meta_kind`, `broader`, `part_of` | `## Statement` the meaning · `## Limits` |
| `invariant` | `billing.refund-not-above-charge` | — ; optional `formerly` | `## Statement` · `## Check` the predicate |
| `demand` | `billing.refund-window` | `modality` | `## Statement` · `## Check` · `## Grounds` |
| `mapping` | `billing.account-vs-identity-account` | `from`, `to`, `relation` | `## Statement` · `## Loss` · `## Use` |

Common fields: `bounded_context` (pinned by the directory's spec, *today*), `job`, `status`
proposed/accepted/superseded/retired, `uses` (edges to statements), `rests_on` (edges to
decisions), `in_question` (edges to open questions — one field for "blocked before acceptance" and
"in doubt after a change"), `change`, `supersedes`, `superseded_by`, `keeps`, `authorship`.

- **Identifier.** `<domain>.<slug>[~n]`, nothing else; `job` is not in it, so re-classifying an
  invariant as a demand is a successor with the same stem (`change: change`). One namespace per
  domain, kept unique by the file system. No counter anywhere on new notes. A mapping lives in the
  directory of the domain that does the translating (the downstream side), and its `to` edge
  crosses into the other directory.
- **Path expansion.** `billing.refund-window~2` → `spec/billing/billing.refund-window~2.md`; one
  rule for every statement, no lookup, no kind table.
- **Relation vocabulary.** The same closed lists as A (`broader`, `part_of`; five mapping
  relations; `uses`, `rests_on`; succession with `change`), each as a frontmatter edge mirrored by
  a woven link, as in A.
- **The glossary** is the statements of a domain with `job: definition`: a filter over one folder,
  derived, never written (D-020).
- **kadmos files that change.** `.vault-spec.txtpb` and the distribution (admit `statement`; the
  implications by `job`), one directory spec `spec/.vault-spec.txtpb`, per-domain subdirectory
  specs, one standard, one template with four body variants, the two decisions on D-015 and D-062,
  one decision adopting the kind. `roadmaps/note-kinds/specification-subtype.md` and
  `requirement-and-adr-subtypes.md` exist `[F ls roadmaps/note-kinds]` and were **not read**; this
  candidate may collide with or fulfil them.

### 5.3 Concrete notes

`spec/billing/billing.account.md`
```markdown
---
note_id: "20270112094500"
created: 2027-01-12
type: note
subtype: statement
gov_self_evolvement: false
language: en
retention: active
aliases: ["billing.account"]
bounded_context: billing
job: definition
status: accepted
term: account
also: [billing account]
avoid: [wallet, customer]
meta_kind: relator
uses: ["[[billing.payer]]", "[[billing.contract]]"]
change: new
supersedes: []
superseded_by: []
authorship: agent
---
# billing.account

## Statement
The running record of what one [[billing.payer|payer]] has been charged and has paid under one
[[billing.contract|contract]].

## Limits
A company with two contracts has two of them. The sign-in a person uses to open the billing pages
is not one: that is the [[identity.account|account of the identity domain]].
```
`spec/identity/identity.account.md` — `job: definition`, `bounded_context: identity`,
`term: account`, body as in 3.3. Two folders, two files.

`spec/billing/billing.refund-window.md` (S1; fields: `job: demand`, `modality: must`,
`status: proposed`, `uses: ["[[billing.refund]]", "[[billing.account]]"]`,
`rests_on: ["[[D-012-refunds-return-to-the-charged-account]]"]`,
`in_question: ["[[OQ-007-refund-to-a-closed-account]]"]`)
```markdown
# billing.refund-window

## Statement
The system must return every approved [[billing.refund|refund]] to the
[[billing.account|account]] that was charged, within 14 calendar days of the approval.

## Check
A refund approved on day 0 shows on the charged account's statement by day 14, or as a credit line
on the next invoice when the account is charged by invoice. An approved refund unpaid on day 15
fails this.

## Grounds
The money goes to the charged account because
[[D-012-refunds-return-to-the-charged-account|refunds go back to where the charge was made]].
[[OQ-007-refund-to-a-closed-account|What happens when that account has been closed]] is open, so
the demand is proposed and covers open accounts only.
```

`spec/billing/billing.account-vs-identity-account.md` — `job: mapping`,
`from: "[[billing.account]]"`, `to: "[[identity.account]]"`, `relation: overlaps`; body sections
`## Statement`, `## Loss`, `## Use` with the text of 3.3.

### 5.4 Evolution

Table 3.4 applies unchanged (same edition grammar, same change classes, rename as a frontmatter
edit). One difference: every `change`, `split` or `merge` that has dependents adds **one open
question** (a counter, `OQ-NNN`, minted) and, when answered, one answer note or decision.

**Split, worked.** `billing.account` → `billing.payer-account`, `billing.ledger-account`; the old
one is buried. In the same change the modelling role files
`open_questions/2027/02/OQ-019-do-the-statements-on-billing-account-hold-after-its-split.md`,
whose body names, woven into its sentences, the three dependents
(`billing.refund-window`, `billing.refund-not-above-charge`,
`billing.account-vs-identity-account`), and adds `[[OQ-019-…]]` to the `in_question` of each — a
frontmatter edit. From then on each of the three shows a non-empty `in_question`: that is the
visible state. When the judging roles have answered, the answer note (from
`templates/open_question_answer_template.md` `[F templates/]`) says for each dependent: holds and
is repointed to which successor; or does not hold and is replaced by which note. The dependents'
links are repointed, `in_question` is emptied, OQ-019 gets `status: resolved`, `resolved_by` and is
archived by the existing implication `[F .vault-spec.txtpb]`.

### 5.5 S9

1. **Finding.** A live statement with a `uses`, `from` or `to` edge to a buried statement not in
   `keeps` (as A). The role that makes the change must, in the same change, file the open question
   and mark the dependents; Lynkeus enforces that pairing (below).
2. **Who decides.** The author role of the dependent. With one kind this would be one role; the
   table in 5.6 splits it by `job`.
3. **Outcomes.** *Holds* → repoint; trace = the answer note that `resolved_by` names, reachable
   from the archived question, which the dependent no longer links to — so the trace is found
   through the buried target's backlinks, not from the dependent (a weakness). *Does not hold* →
   successor, named in the answer. *Undecided* → `in_question` non-empty: visible in Obsidian's
   properties, queryable, and the same field a reader already knows from S1's "blocked". *Pinned*
   → `keeps`.
4. **Record without editing the statement.** The open question and its answer — kinds, templates
   and lifecycle that exist today. No new kind and no new field beyond `in_question` and `keeps`.
5. **Prose link and frontmatter.** As A: the edge is the dependency, the prose link the reading
   path; repointed together.
6. **Lynkeus.** (i), (ii), (iv) as 3.5; (iii) a live statement with an edge to a buried statement
   must either list it in `keeps` or have a non-empty `in_question` — *new*; (v) `accepted`
   forbids `in_question` — *today* — which means a statement in doubt must also be moved back to
   `proposed`, a second frontmatter edit, or the implication is limited to first acceptance.
   `[I]` Unresolved: which of the two; I take "moved back to `proposed`" so that one rule stays
   checkable today, and flag it — a demand that was accepted and is merely being re-read then
   *looks* unaccepted.
7. **Code.** As 3.5 item 7.

### 5.6 Agents

| `job` | Author role (full and lean alike) |
|---|---|
| `demand` | product-judgement role, held by the main session through skill `product-judgement` |
| `definition`, `invariant`, `mapping` | `domain_steward` — **`domain_expert` and `domain_modeller` merged into one agent**, the accountable vocabulary maintainer |
| `decision`, `open-question` and answers | any role |

- One kind has two author roles, divided by a field. G7 asks for one author role per kind; this
  candidate meets it per `job` and **not per kind** — stated as a partial miss, since Lynkeus
  cannot tell a job's author.
- **Why merge.** The two agents overlap today: both produce entities, relationships, invariants,
  state transitions, events and commands `[R agents §7 read]`; the modeller is skippable and so is
  the glossary (K3). One steward that challenges and then writes removes the skip and the overlap.
  What is lost is the separation between the one who doubts and the one who writes; the challenge
  moves to `/techne-options` advocate rounds, which the command already runs `[R agents §3 read]`,
  and to the product holder.
- **Product judgement** in the main session, zero relays; `technical_product_manager` is removed
  (its research step becomes a plain research subagent call). On lean nothing changes, because
  nothing depended on the excluded agent.
- **Mechanics** in one skill `spec-notes`; with one kind it is the shortest of the three.
- **Consistency**: `consistency_checker`, findings and open questions only.

### 5.7 Demands on Lynkeus

*Today*: fields required by `job` (implications), closed lists, `bounded_context` pinned by
directory, supersession, acyclic `broader`/`part_of`, resolving edges, `uses` minimum.
*Barely*: nothing — typed targets are of no use here, because every target is a `statement`.
*New*: **an edge whose target must have a given `job`** (`uses` of a demand → definitions;
`from`/`to` → definitions) — without it "uses must point at a definition" and "a mapping joins two
definitions" are unchecked; the identifier grammar; scoped uniqueness of words among the
`job: definition` notes of a directory; orphan definition; the S9 checks. Minting: `note_id`, and
the `OQ` counter that S9 consumes. Without Lynkeus: one folder per domain, Git conflicts on equal
names, Obsidian properties showing `in_question`.

### 5.8 Migration

As 2.2(j) with the fewest files: M1 one kind; M2 one skill; M4 one merged agent file
(`AG/domain_steward.md`; `AG/domain_expert.md` and `AG/domain_modeller.md` removed, their Codex
TOML adapters with them, `CMD/techne-domain-analysis.md` rerouted, lean lists in
`defaults/main/core.yml`, `related:` lists in other agents, `make validate-claude`); M5 consumers
filter `spec/<domain>/` by `job`. S8: glossary rows → `definition`; `INV-n` → `invariant` with
`formerly`; the state machine → one `invariant`. Removing two agents is the riskiest single step
of the three candidates' migrations and comes last, after M5.

### 5.9 Scenarios

- **S1** — 5.3; two sessions (main; steward if the word is missing).
- **S2** — reword → `~2`, repointed in the change set, no open question. Change → `~3`; if anything
  depends on it, an open question; the test's anchor is `stale`.
- **S3** — two files in two folders; mapping statement; rename = frontmatter edit; redefinition =
  successor + open question.
- **S4** — split into `billing.refund-window-card` and `billing.refund-window-invoice`; anchor
  `stale`, two successors; the open question's answer says which half the test exercises.
- **S5** — different names merge cleanly; equal names conflict. If both branches file an open
  question, both take the same `OQ` number: that counter's double mint is today's K7, handed to
  Lynkeus `[O]` — this candidate *adds traffic* to a dense counter.
- **S6** — identical to the full profile.
- **S7** — 5.2: one rule.
- **S8** — 5.8.
- **S9** — 5.5, worked in 5.4.

### 5.10 Against the characteristics and goals

| # | Observation |
|---|---|
| C1 | Example notes as clean as A's. A reader cannot tell a definition from a demand by where the file is, only by `job`. |
| C2 | Current / in question / pinned are visible on the dependent (`in_question`, `keeps`); the reason is in an answer note that the dependent does not link to. |
| C3 | One grammar, one path rule, no counter, no lookup; a definition and a demand could want the same slug in one domain. |
| C4 | As A, plus an `OQ` mint and an answer note per meaning change with dependents. |
| C5 | Same vocabulary power as A. |
| C6 | D-015 and D-062 revised as in A. D-005 neither changed nor used. D-007: one kind — but a kind "specification statement" is itself a general abstraction over four sorts, which is what D-007 warns about; two roadmap items on the subject were not read. |
| C7 | Most rules *today*; the one load-bearing *new* capability is an edge constrained by the target's field value. |
| C8 | 1 new kind, about 14 fields; one agent fewer; 2 skills. |
| C9 | One author per `job`, not per kind; 0 relays; maintainer = `domain_steward`; lean and full identical. |
| C10 | Fewest kadmos files; the agent merge touches many devbox-setup files. |
| C11 | Unverified: the implication-by-`job` reading of `vault.v0`; the edge-by-field demand; that losing the separate challenger costs little (K14-type inference, unmeasured). |
| C12 | The single home is what lets the domain be a folder; the single lifecycle is what lets S9 reuse open questions; the merged steward is what lets one role write a folder. |
| C13 | S1: 2 sessions. G1(d): 4 notes. A domain's whole specification is one directory listing. |

G1 reached · G2 reached, trace indirect · G3 reached, the simplest · G4 reached · G5 reached · G6
reached · G7 partly (author per `job`) · G8 partly · G9 reached, with a risky last step · G10
partly: a goal would be a fifth `job`; not added (O6 default).
Tensions: T8 dissolved by having one kind; T9 by one kind — or worsened, depending on how D-007
reads a single general kind; T11 toward directness; T12 by open questions.

**Strongest advantages.** The fewest new things; a domain is one folder; one path rule; S9 runs on
kinds, templates and a lifecycle that already exist; lean and full profiles are the same.
**Real drawbacks.** Kind-level checks become field-level checks, which Lynkeus is not seen to do;
homes no longer tell sorts apart; the independent domain challenger is gone; accepted-but-in-doubt
has to be shown as `proposed`; more traffic on the `OQ` counter.
**What would make it fail.** Lynkeus unable to constrain an edge by the target's `job`; descendants
already keeping invariants and glossaries as distinct kinds (U3) — then this candidate redefines
by merging, which the extension rule forbids in spirit.

---

## 6. Synergies

**Inside every candidate**
- *Designations in frontmatter* pays G5 (rename ≠ redefinition), G6 (a rename costs one edit),
  G2 (no link goes stale on a rename) and D-064 (untouched) with one choice; its drawback — the
  stem keeps the old word — is closed by display text (2.2(c)), which is itself the answer to K9.
- *Identifier = basename = path by rule* pays G3 (no lookup), K7 (a double mint is a Git
  conflict), S7, and removes the dated directory from new kinds; its drawback — nothing mute to
  hide behind on a rename — is closed by the same frontmatter move.
- *`change` on every edition* pays G6's trace, lets a reword be repointed without ceremony
  (2.2(f)3), and tells Lynkeus and a code author how serious a `stale` anchor is.
- *Statement notes current, record notes as written* reconciles the owner's repoint rule with
  D-064 clause 3 without touching decisions.

**Specific**
- A: the edge that S9 detection needs is the same edge that G4 wants a checker to verify; the
  maintainer role is the same role that has the only write access to `vocabulary/<domain>/`.
- B: typing by section removes the double statement *and* gives the reader the relation in the
  sentence; competency questions as open questions give "is the model finished?" a derived answer;
  a counter with a deterministic path makes the counter's known failure loud.
- C: one kind makes the domain a folder, the path rule a single line and the lean profile equal
  to the full one; the field that says "blocked" before acceptance is the field that says "in
  doubt" after a change.

**Worth combining with other planners' candidates** (elements, not a ranking)
1. Meaning in the body, words in frontmatter (2.2(a)) — independent of any identifier scheme.
2. `~n` editions with the stem as item key — fits a counter scheme (B shows it) as well as names.
3. The statement/record line for repointing (2.2(e)) and the reword shortcut (2.2(f)3).
4. B's review note as the S9 record, on top of A's vault form: A's cheap detection by edges with
   B's recorded joint reasoning. I name the pairing; whether it is better is the reviewers' call.
5. Competency questions as ordinary open questions with `resolved_by`.
6. C's `in_question` as the single visible "in doubt" state.
7. Mirroring `term` and `also` into Obsidian `aliases`, so that Obsidian's link completion and
   unlinked-mentions panel find a concept by its word — **not** used above, because `aliases` has
   the typed-id role in the root spec `[F .vault-spec.txtpb]`, Lynkeus's reading of extra entries
   is unknown, and D-006 bans Cyrillic there.
8. A domain graduating to its own vault: `billing.account` in-vault corresponds to
   `kadmos://billing/vocabulary/…` across vaults, and the mapping note is the "note of its own"
   that D-065 item 7 sanctions.

## 7. Where the three differ, in one table

| | A — Entry cards | B — Controlled language | C — One statement kind |
|---|---|---|---|
| Domain carrier | level under each home | `domain` note, edge field | one directory per domain |
| A concept is | a `term` note | a `term` note | a `statement` with `job: definition` |
| A relation between concepts | 2 edges, the rest prose | 2 edges + `fact-type` notes | 2 edges, the rest prose |
| Requirement / invariant | two kinds | one kind `rule`, by `job` | `statement`, by `job` |
| Mapping | note | note | statement in the translating domain |
| Dependency stated | edge + prose link | prose link in a typed section | edge + prose link |
| Counter | none on new kinds | on rules, per domain | none (but S9 uses `OQ`) |
| S9 record | `revalidated` / `keeps` on the dependent | `review` note per change set | open question + answer |
| Product judgement | main session, skill | `product_manager` agent (full), skill (lean) | main session, skill |
| Vocabulary maintainer | `domain_modeller`; expert challenges | `domain_expert`; modeller structures | merged `domain_steward` |
| New kinds | 3 (+1 extended) | 6 (+1 extended) | 1 |

## 8. Stepping stones kept as record (C.40), not offered

- **A mutable grant for `vocabulary/`** (in-place reword with an `edition` counter and a pin on
  each referrer). Would have bought: one edit and no mint per reword or clarification, links that
  never go stale from vocabulary churn, a mapping kept as a section of the entry. Would have cost:
  the validator can no longer compare landed bytes for that subtree; "what changed" moves to Git;
  "reword or meaning change?" becomes a trusted label — the exact objection in D-064's rationale
  `[F D-064]`. **Closed by the owner ruling.** What survives legitimately is 2.2(a).
- **A head note per item** with a mutable `current` pointer: true item identity under D-064, but
  the head is an empty note (against G1) and a hand-kept pointer (against D-020).
- **A vault per domain**: homonyms separate by construction and S9 falls on a dependency update,
  but an upstream vault cannot find its dependents, Obsidian has no backlinks across vaults, and
  O3's default requires several domains in one vault. Kept as combinable element 8.
- **Designation notes apart from concept notes** (SKOS-XL, SNOMED descriptions): nearly empty
  notes and a double hop; frontmatter designations give the same events more cheaply.
- **Opaque sparse ids for concepts** (OBO): stable under everything and safe against guessed ids
  (T10), but mute — the property the owner called insufficient `[O]`.

## 9. FPF patterns applied, and what each changed

- **PSDA.1** — produced P1–P8; kept three roots that differ materially instead of three variants
  of "add a term kind". PSDA.5, PSDA.8 and PSDA.9, to which it routes, were **not read**; the
  flip conditions below are my own, not the product of PSDA.9.
- **B.5.2 / B.5.2.1** — kept B (formal) and C (lean) alive after A looked sufficient; kept the
  withdrawn mutable candidate and four more as recorded rivals. Only the heading and checklist
  location of B.5.2.1 were consulted, not its full Solution.
- **C.40** — reuse before invention: the frontmatter rule, `standards/` as the precedent for an
  uncounted flat home, D-005's subdirectories, `open-question` with `resolved_by` for competency
  questions and for S9 (C), the answer template, SKOS/F.9's five mapping relations, SSSOM's
  justification idea reduced to `authorship` and prose, OBO/SNOMED retire-plus-new.
- **C.38 / C.39** — the three candidates are worked at one scope, against the same nine scenarios
  and the same thirteen characteristics, with shared parts factored into section 2 so that
  differences are not artefacts of wording. Headings located only; applied from the brief's
  description of them.
- **C.32** — each candidate is given as parts and what carries which responsibility (kinds, homes,
  edges or sections, the S9 record, roles), not as a list of features. C.32.PAD/ADR not opened.
- **F.2 / F.3** (through the research notes) — one entry per sense per domain; a homonym is a
  signal, not a relation.
- **F.9** — a mapping has a kind, a direction, a stated loss and, separately, what it may be used
  for; no numeric congruence level.
- **F.13** (read: 4, 6.1, 7, 8) — name, meaning and expression kept apart; rename and alias never
  hide a meaning change; past texts are not rewritten — which is why display text is never
  repointed and record notes are never touched.
- **F.17 / F.18** — "lightest sufficient result": no term sheet; a fact type earns a note at its
  second use.
- **C.3.1 / C.3.2, A.14** (through the notes) — a definition gives a membership criterion and the
  nearest excluded case (`## Limits`); `part_of` kept apart from `broader`.
- **A.6.B** (read: conventions, problem) — one statement, one job; it is the whole of candidate C
  and the `job` field of B. **A.2.8** — `modality` without "may". **A.2.6, F.10, C.2.1** — through
  the notes only: scope is the domain plus the sentence; a status is not written into the body;
  identity by content is why a domain move is a successor.
- **A.7** — the review below.

**Flip conditions** `[I]`. A loses its main advantage if Lynkeus cannot check edge/body agreement.
B becomes the cheapest S9 if Lynkeus reads body links by section early. C becomes unsafe if the
descendants already separate these kinds. The reword shortcut flips cost rows for all three if the
owner wants a judgement on every repoint.

## 10. A.7 one-page review of this file

1. **Acting subject.** Actions are given to the owner, a session holding a named role, Lynkeus,
   Obsidian or Git. Repaired: "the candidate repoints" → the judging role repoints; "the vault
   shows" → Obsidian shows; "kadmos enforces" → a demand on Lynkeus.
2. **Distinctions used.** Note / edition / item: the stem is the item, the identifier with `~n` an
   edition, the file a note. Concept / term: the body states the concept, `term`, `also`, `avoid`,
   `formerly` are designations; the kadmos kind named `term` is called "entry" in prose where
   confusion was possible. Identifier / path: "expands to" is a rule from one to the other and is
   written out per candidate. Role / holder: used for the product-judgement role (agent in one
   profile, main session in another) and nowhere else forced.
3. **Description boundary.** The vault form, the agent set and a project's specification are kept
   apart; example notes are instances of the third used to show the first.
4. **Method and work.** Migration steps and S9 are described procedures; no run was performed and
   no count is a measurement.
5. **Episteme and carrier.** A statement does not act: "the requirement blocks" was rewritten as
   a field naming an open question. A repoint changes a carrier's bytes (a link target); the
   judgement is a separate act by a role, recorded elsewhere.
6. **Grouping.** "The agents" never acts; each table names roles.

## 11. Tentative, unverified, not done

**Tentative (my inference, load-bearing).** That designations may live in editable frontmatter
without the owner seeing it as editing the statement. That domain belongs in the identifier. The
reword shortcut. `anchors_kept` as an answer to O2. That a subdirectory spec may narrow
`bounded_context`. C's treatment of "accepted but in doubt".
**Unverified.** Every Lynkeus capability marked *barely* or *new* (U2). Obsidian's resolution of
basenames with `.` and `~`, of duplicate basenames, and its behaviour on links into `graveyard/`
(U6). Whether the Russian-word case (T13) is served: the designs keep identifiers Latin and put a
non-English preferred term in the `term` field, which D-006 does not forbid by its title — the
decision's text was not read. The descendants' real cases (U3): no new kind here is justified by a
read case; all go ahead by O4's default.
**Not done.** PSDA.5/8/9, C.32, C.38, C.39, C.40, B.5.2.1, C.3.1/2, A.14, A.2.6, A.2.8, F.9, F.10,
F.17, F.18, C.2.1 were applied from the research notes or from their headings, not from a full
reading of each Solution and checklist in the vendored file; F.13, PSDA.1, A.6.B (opening) and the
A.7 review were read. `roadmaps/note-kinds/*` and CAD-FR-19/21/32 were not opened. No candidate
was tried in a vault. I did not grade the candidates against each other.
**On the goals.** I report against them unchanged. One remark, separately as asked: G6's check
counts a post-landing *reword* as a small change that should be cheap; under the owner ruling it
costs a successor in every admissible design, so that check now measures the ruling, not the
candidates.

# Design space behind the candidates

Answers: which decision axes, combinations, forms and flip conditions the planners and the
synthesiser worked through that no later file carries (use: reopening a choice, or checking whether
an idea was already tried and why it was dropped).

Kind: synthesis and planner material that no later file carries, not re-reviewed after the
revision; present tense means "proposed". `05_revised_candidates.md` wins on every conflict.
Identifier spellings (`~n`, `.n`, `REQ.12`, `billing.R.12`) and names are the planners' and the
synthesiser's; what stands is in `05_revised_candidates.md § 2.3` and `06_acceptance.md § 2.0`.
The words edition, stem and holder are defined in the header of `05_revised_candidates.md`. Marks
as in the header of `01_goals.md`; also `[P x]` claim or design element of planner candidate x,
`[O]` owner statement in `00_owner_brief.md`, `[U]` unverified premise, `[M]` measured by the
planner, `[G]` the goals file. The planner files and the consolidated file are superseded by
`02_planner_detail.md` and this file and stay in the tree until the owner approves their removal;
each section names its source lines, which are the same in the tree and in
`git show 6800482:"research_notes/Kadmos spec design/<file>"`, with
A = `02_planner_A_identity_first.md`, B = `02_planner_B_prose_first.md`,
C = `02_planner_C_meaning_first.md`, D = `02_planner_D_agents_first.md`,
S = `03_consolidated_candidates.md`.

**Tags of the twelve planner candidates.** A1 Named revisions · A2 Item roots and statement
revisions · A3 Numbered statements · BW Woven prose on today's rails · BA The address is the name ·
BP Passages with anchored statements · CA Entry cards · CB Controlled language · CC One statement
kind · D1 Posture and skill · D2 Product manager and desk · D3 Analyst and ontologist.

**Tags of the five consolidated candidates** (two letters, to collide with nothing in the goals
file): **KN** Kept numbers · **NE** Named editions · **IS** Items and statements · **DF** Domain
folders · **CP** Capability passages.

Planner B's own letters W, A, P are BW, BA, BP; planner C's A, B, C are CA, CB, CC; planner A's
candidates 1, 2, 3 are A1, A2, A3.

## 1. Decision axes X1–X15

Source: S 48–72. Each row is one independent axis; cells group the candidates by their choice.

| # | Decision point | Choices and who takes them |
|---|---|---|
| X1 | **What a reference refers to** | *One landed note, no item key*: A3, D3. *One landed note, item is a field*: BW (`lineage` = first handle), D2 (`origin` = first `note_id`). *One landed edition, item is the stem of its name*: A1, BA, CA, CB, CC, D1. *A paragraph of an edition; the kept anchor is the item*: BP. *The item itself, through a root note that outlives its statements*: A2. |
| X2 | **Is the identifier the basename and the path** | *Yes, path by rule*: A1, A2, BA, BP, CA, CB (fact types need one lookup), CC, D1, D3. *No, glob or search*: A3, BW, D2. |
| X3 | **Which kinds keep a counter** (decisions and open questions keep theirs everywhere) | *Every new kind*: A3, BW, D2. *Requirement and invariant*: A2, BA (per domain), D1 (+goal), D3 (per domain, +goal). *Rules only, per domain*: CB. *None*: A1, BP, CA, CC. Nobody keeps a counter on terms except A3, BW, D2. |
| X4 | **Where a domain lives** | *Directory level under each home and a segment of every id*: A1, BA, BP, CA, D3. *One directory holding everything (one kind)*: CC. *A domain note and a field, nothing in id or path*: A3, BW, CB (flat homes, id still starts with the domain word), D2. *Per kind — in the id for concepts, a field for requirements*: A2, D1. |
| X5 | **Unit carried by one note** | *One statement*: A1, A3, BW, BA, CA, CB, CC, D1, D2, D3. *One capability with anchored demands; invariants inside the term note*: BP. *Root plus statement pair per item*: A2. |
| X6 | **Where a typed relation lives** | *Authored frontmatter edge; body must also link the target*: A1, A2, A3, CA, CC, D2. *Both, checked equal in both directions*: BW. *Prose only, typed by target kind and section*: BA, BP, CB. *Prose authored, frontmatter derived by script from the kinds of both ends*: D1, D3. Same-kind relations (refines, broader, part-of, mappings) are stated fields in all. |
| X7 | **Kinds** | *1*: CC (`statement` with `job`). *2 + term*: BP. *3 + term*: A3, CA. *4 + term*: BW, BA, D1, D2, D3. *5*: A1. *6 + term*: CB (adds `fact-type`, `review`). *9*: A2. A goal kind: A1, A2, BW, BA, CB, D1–D3; none: A3 (a decision), CA, CC, BP (a paragraph). A mapping note: A2, CA, CB, CC; mapping fields on the term: A1, A3, B, D. |
| X8 | **Designations (preferred, admitted, forbidden)** | *Editable frontmatter — a rename is one edit, no successor*: CA, CB, CC, and A2 (marked tentative). *Part of the statement — a rename is a successor*: A1, A3, BW, BA, BP, D1, D2, D3. B refuses the first reading explicitly on the ground of brief §7. On rename the id: keeps its word (A1, CA, D1), is mute (A2 req, A3, BW, D2), or changes (BA, BP, D3). |
| X9 | **S9: record, "undecided", shortcut** | *Record on the dependent*: `status: in-question` + `revalidated` date (A1, A3); the repointed relation itself (BW); `confirmed_under` (BA, BP); `revalidated` list (CA); `as_of` repointed (A2). *Record as a note per change set*: `review` (CB); open question + answer (CC); a revalidation working record (D1–D3). *Undecided is stored*: A1, A3 (status), CC (`in_question`). *Undecided is derived from the stale link*: A2, B, CA, CB, D. *Landing gate — settle or cover by an open question in the same change set*: D only. *Pin on purpose*: `pinned_to` (B), `keeps` (CA, CC), linking a statement (A2), under an open question (D). *Reword shortcut — batch repoint without per-note judgement*: all twelve, all flag it as the owner's call. Statement kinds against record kinds: stated by B and C, implied by D's exemptions, absent in A. Since withdrawn: the outcome "pin on purpose", `04_review_1_distinctions_and_facts.md § 1` E15. |
| X10 | **Holder of product judgement, and the path to the owner** | *Main session under a skill, 0 relays, both profiles*: A1, BA, CA, CC, D1. *Agent on full, main session on lean*: A2 and CB and BP (`product_manager`), A3 and BW (TPM kept). *Agent in both profiles*: D2 (+steward), D3 (merged analyst). A2 alone turns the relay into durable open-question notes. |
| X11 | **`domain_expert` and `domain_modeller`** | *Expert = independent challenger, writes no specification kind; modeller owns vocabulary and invariants*: A1, A2, A3, BA, CA, D1, D2. *Expert writes terms*: BW (modeller: invariants), CB (modeller: structure). *Expert merged away*: BP (into manager and modeller), CC (into one steward), D3 (into the analyst). |
| X12 | **Where note-writing mechanics live** | One skill in all twelve. Tie to kadmos: skill text shipped in kadmos `distribution/` and pinned by a deploy test (A); rules copied into a hook script pinned by a deploy test (B); a deploy test on names and grammar (C); the skill restates nothing and the script reads the vault's own templates and directory specs (D). Write-time guard before Lynkeus: a hook script (B, D1, D3); a landing agent (D2); none (A, C). |
| X13 | **Who curates** | `consistency_checker` with a vault scope, findings only: A1, A3, BW, CA, CB, CC. A new read-only `spec_auditor`: D1. A steward that also lands: D2. The kind's author roles only: A2, BA, BP, D3. |
| X14 | **A code anchor left on a buried note** | Declared on the buried note: `code_follows` (B), `anchors_kept` (CA–CC). Expressed by the target: anchor on a root follows, on a statement pins (A2). Not expressible; waits for kadmos's answer to CAD-FR-32: A1, A3, D. |
| X15 | **Bridge for readers of `domain_model.md`** | A generated file or view (A: projection script; D: `vocab --legacy`). Dual write by the modeller (B, C). |

Choices of this table withdrawn since: X6 the derived frontmatter mirror (`05_revised_candidates.md § 2.4`); X13
`consistency_checker` with a vault scope (`05_revised_candidates.md § 2.7`); X14 `code_follows` and `anchors_kept`,
replaced by `anchors: carry | move` (`05_revised_candidates.md § 2.5`). What each form asks of Lynkeus:
`05_revised_candidates.md § 2.8`.

### 1.1 Ontology formality

Source: C 1144–1159: planner C's three candidates, which differ in how formal the ontology is.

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

## 2. The five forms: lineage from the twelve

Source: S 247–261, 510–529, 826–844, 1109–1126, 1369–1382, 1672–1697. "Base" is the shared base, now
`05_revised_candidates.md § 2`; Y and N numbers are §§ 3 and 4; the arrangements (posture, manager) are
`05_revised_candidates.md § 3`. The forms as they stand: `05_revised_candidates.md § 5.1`–`§ 5.5`; verdicts:
`06_acceptance.md § 1.1`. Fields named below and dropped since (`lineage`, `pinned_to`,
`code_follows`, derived relations, label aliases): `05_revised_candidates.md § 11`.

**KN — Kept numbers.** *Identity stays where kadmos has it: one landed note, a counter handle per kind, `HANDLE-slug`
file names in today's homes. What is added is a field that names the item, the owner's repoint
rule carried through, and tooling that hides the mute handle from whoever writes.*
Lineage: A3 (the baseline carried to completion), BW (`lineage`, the writing rules, `pinned_to`,
`code_follows`), D2 (handles hidden from authors — but by script, not by a steward), base, Y3, Y4,
Y7–Y10, Y12.

**Holds together because** the handle is mute and changes with every successor, so (a) the item
needs its own carrier — the `lineage` field; (b) nobody may be asked to type or look up a handle —
the script mints, resolves `[[?word|word]]` and prints `show`; (c) uniqueness cannot come from Git
(N10), so the mint is the one load-bearing demand on Lynkeus. The agents are today's three,
re-pointed. Coherent swaps: the *posture* arrangement fits unchanged.

**NE — Named editions.** *Every landed note is one numbered edition of a named item, and the identifier is the file name,
the link target and the path. Concepts are keyed by domain and word; requirements and invariants
by a number that survives rewording. The S9 verdicts of one change set are one record note.*
Lineage: A1 (item = shared name, edition suffix, Git conflict in place of a mint), BA (one string
as id, target and path; the kind readable in a raw link; `pinned_to`, `code_follows`), CA (D-005
subdirectories pinning the domain; mapping with Relation / Loss / Use), CB (the review note as S9
record), D1 (posture and skill; per-kind keys; flat homes; derived relations; script and hooks;
`Spec:` briefs), base, Y1–Y6, Y8–Y10, Y12, Y13. Four planners each reached a member of this family
independently `[F the four files]`.

**Holds together because** several holders write in parallel under one skill, so an identifier
must need no lookup and no central hand: basename = identifier gives the path by rule, makes a
double mint a Git conflict, lets the script classify a link by its target string (which is what
derived relations need), and lets a reader see "changed since referenced" in the reference itself
(`~1` while `~3` is live). The main session can hold product judgement because form sits in the
vault and procedure in a skill. Coherent swap: the *manager* arrangement (Y7) fits without touching
the vault side.

**IS — Items and statements.** *The item has a note of its own that outlives its statements. Prose and code point at the item;
what an item says today is a second note; frontmatter records which statements a note was written
against, and repointing that record is the S9 judgement.*
Lineage: A2 (roots, statements, `as_of`, questions as open-question notes, `product_manager` as a
thin wrapper), with NE's identifier strings and per-kind keys (Y1), D's script, hooks, vocabulary
view and gate, B's writing rules and statement/record split, base, Y3, Y4, Y7–Y9, Y12–Y14. It
exists as a separate candidate because of finding N1.

**Holds together because** a link that follows the item needs a carrier for the item; once that
carrier exists, naming (body link → root) and reliance (`as_of` → statement) separate, so a small
change touches no dependent's body and no whole-requirement code anchor, and the owner's "is the
third note still valid" is one repointed frontmatter link (Y14). The vault split mirrors the role:
the root states the *need* (product framing), the statement the *demand and its acceptance*, and
one role holds both, so there is no writer without authority over content `[P A2]`. Coherent swap:
the *posture* arrangement; NE's `revalidation` note can be added unchanged if reasons must be kept
outside Git.

**DF — Domain folders.** *A domain is one folder that holds everything said about it. Definitions, invariants, demands and
mappings are one kind with one lifecycle, keyed by names only; the question "does this still
hold?" is an ordinary open question; two agents, each the author of some statements and the
challenger of the other's.*
Lineage: CC (one `statement` kind, `spec/<domain>/`, S9 on open questions, the fewest new things),
D3 (domain first; analyst and ontologist; identifiers that show the current word; domain sweep),
CA (the kind word as middle segment, Y15), BP (the modeller as challenger, Y11), base, Y2–Y4,
Y8–Y12.

**Holds together because** one kind means one home, which is the only way a domain can be a
folder of *everything* without breaking D-043 (T8); one lifecycle lets S9 reuse a kind, a template
and a state machine that already exist; the folder is the unit the ontologist sweeps and the
analyst reads before writing; names in the folder listing must be current words, so a rename takes
a new stem. With no curator between, the landing gate carries continuity. Coherent swap: the
*posture* arrangement with a merged steward, as CC had it.

**CP — Capability passages.** *The unit of meaning is one capability of one domain, told as connected prose; each demand is an
addressed paragraph in it. The same block anchor in the successor means the same statement.*
Lineage: BP, with NE's edition suffix and term stems, base, Y2–Y4, Y7–Y10, Y12. It is kept because
it is the only candidate that resolves atomic-note-against-readable-whole (T5) in the other
direction; the owner's "short notes" `[O]` is the statement it strains.

**Holds together because** anchor continuity is at once the identity of a statement, the computed
trace of a change, and what limits S9 judgements to statements that actually changed; the passage
gives the reader the whole and makes batching several changes cost one successor. Its cost — every
edition makes every link into the passage stale — is tolerable only with a tool that repoints in
bulk and compares paragraphs. Coherent swap: the *posture* arrangement.

**The synthesiser's own composition choices.**
- The five are my composition. Where parents disagreed I chose one spelling so that candidates can
  be compared (`~n` for every edition suffix; `product-judgement` for the skill; `change` values);
  a parent's author might not recognise every detail. DF's kind segment (`.req.`, `.inv.`,
  `.map.`) and its open-question-with-`blocks` record are my combination of CC, CA and D3. CP's
  `~N` replaces BP's `.rN`.
- The agent arrangement attached to each candidate is the parents' choice, not a necessity.

What the synthesis left unverified and not done: `06_acceptance.md § 6`.

## 3. Synergies

Source: S 162–185.

For each: the admitted drawback, the element from another planner that closes it, and which
consolidated candidates use it. All are `[I]` as combinations; the parts are planner elements.

| # | Combination | Closes | Used in |
|---|---|---|---|
| Y1 | **Keys per kind**: a name for kinds whose natural key is a word (concept, goal, domain), a counter only for kinds cited by number from code, plans and talk (requirement, invariant) `[P A §7.1, BA, D1, A2]`. | A3, BW, D2: mute term handles the owner called insufficient `[O]`. A1, CA: a slug-named requirement freezes a topic word and has no number to cite. | NE, IS |
| Y2 | **An edition suffix on every edition, the bare stem never a file** (A's `~1` from the first edition, against C's bare first edition). The stem then names the item unambiguously in a commit message, and its path stays unoccupied. The spelling `~n` is superseded: `05_revised_candidates.md § 2.3`, `06_acceptance.md § 2.0`. | Ambiguity "item or first edition" in C. And a hedge `[I]`: a vault that starts with editions can later add a root note at the bare stem for a kind whose rewords prove frequent, without renaming a landed note (D-042 safe). | NE, DF, CP; IS uses the stem for the root |
| Y5 | **Derived "in doubt" + a record per change set + a landing gate**: undecided is the stale link itself `[P B, CA, CB, D]`; the verdicts and their reasons are sentences in one record note per change set `[P CB review, D revalidation record]`; a supersession lands only with its dependents settled or covered by an open question whose existing `blocks` field names them `[P D 2.7(5), CC]`. | A1, A3: a stored `in-question` status someone must set and can forget. CA: the reason for "holds" only in Git; the joint judgement stored as two list entries. CC: accepted-but-in-doubt must be shown as `proposed`. D3: no trace at the note. | NE in full; KN, DF, CP in part (they differ on the record) |
| Y6 | **The main session holds product judgement; the challenge is a separate holder's run and a condition of acceptance; every question to the owner and his answer are an open-question note and its answer note** `[P A1, BA, CA, D1 + A2's durable channel]`. Withdrawn since: the answer-note kind — an answer note is a `decision`, `04_review_1_distinctions_and_facts.md § 1` E10. | D1, BA: "the main session judges its own framing; independence rests on the expert being started". Relay loss (K14) and "asked twice". | NE |
| Y7 | **The role's method is one skill; an agent file is a thin wrapper that adds isolation** `[P A2, BP, D §8.8]`. The same text serves a subagent holder and the main session. | A3, BW: "two descriptions of the judgement to keep in step" between profiles. Lean (K12): the requirement kind always has an author. | KN, IS, CP |
| Y9 | **One generated vocabulary view does three jobs**: the reader's input (25–35 tokens per concept against a 3–8k-token model file `[P D 2.1, an estimate]`), the reviewer's list of forbidden and former words, and — with `--legacy` — the migration bridge. Old `INV-n` numbers are kept in the new id where the grammar allows `[P BA]`, in `former_ids` otherwise `[P A, C]`. | B, C: dual write keeps the modeller writing a monolith by hand through migration. | all five |
| Y10 | **The buried note says what its code anchors mean**: `code_follows: [[successor]]` while the implementation has not moved (the anchor is work to do), or `anchors_kept: <reason>` when the anchor is true as it stands (the three daidalos tests of CAD-FR-32) `[P B 2.3(6) + CA 3.5(7)]`. An anchor on a buried note with neither is a defect. Decided in kadmos directly, as the owner asked for kadmos changes `[O]`. Replaced by `anchors: carry \| move`: `05_revised_candidates.md § 2.5`. | A1, A3, D: "left on purpose" not expressible; D-065 keeps the anchor free of relation words, so the declaration sits on the note side. | KN, NE, DF, CP; IS expresses it by the target |
| Y11 | **Two authoring roles challenge each other's kind**: the modeller must read every demand to define its words and returns each sentence it cannot formalise as an objection `[P BP 5.6]`; the analyst validates the modeller's definitions against the domain `[P D3]`. | D3: the independent challenger is gone. CC: the one who doubts and the one who writes are merged. | DF |
| Y12 | **Two ties instead of one**: kadmos's `distribution/` ships templates and specs and a deploy test pins the skill to it `[P A, B, C]`; at run time the script reads the vault's *own* directory specs `[P D 2.6]`. | A: a descendant vault whose templates lag kadmos. D: nothing fails in devbox-setup when kadmos changes. | all five |
| Y13 | **Homonym guard as a field, positive correspondence as a note**: `distinct_from` plus the "it is not …" sentence in the entry `[P A1, B, D]`; a mapping note with Relation / Loss / Use only for `same_as`, `narrower_than`, `broader_than`, `overlaps`, the relations that have a loss to state `[P CA, A2]`. One relation is never stated in two carriers. | A1: "mappings are fields, with no body to state what is lost". CA: a note for every disjointness. | NE, IS; DF uses the mapping statement; KN and CP fields only |
| Y14 | **In the root form, the two frontmatter links that move — the root's pointer to its live statement and a statement's `as_of` — are exactly the owner's admitted change** (a link repointed to a successor), and the `as_of` repoint is the judgement `[P A2; the reading against brief §7 is mine]`. The reading against D-020: `04_review_1_distinctions_and_facts.md § 1` E16; IS is outside the three options, `06_acceptance.md § 1.1`. | The worry that item roots sidestep the ruling. | IS |
| Y15 | **Kind word inside a one-folder domain**: C-A's middle segment (`billing.req.…`, `billing.inv.…`) inside C-C's single directory. | CC: a definition and a demand wanting the same slug; a link target that does not say what it points at, so "uses must point at a definition" needed a new Lynkeus capability. Now the script checks it by name. | DF |
| Y16 | **Competency questions as ordinary open questions** resolved by the entry that answers them `[P CB]` — a derived "is the model done?" with no new kind. | Optional in any candidate; not load-bearing anywhere. | offered, not counted |

Y3 (relation fields derived from body links), Y4 (labels in `aliases`) and Y8 (`consistency_checker`
with a vault scope): withdrawn, `05_revised_candidates.md § 11`.

Named by one planner and not worked as a whole:
- Planner A (A 1145–1174, item 6): roots only for kinds whose items are long-lived and often reworded (requirements), single
  notes for the rest — a mixed form I did not work as a whole candidate.
- Planner C (C 1104–1143, item 8): a domain graduating to its own vault: `billing.account` in-vault corresponds to
  `kadmos://billing/vocabulary/…` across vaults, and the mapping note is the "note of its own"
  that D-065 item 7 sanctions.

## 4. Combinations that do not work N1–N12

Source: S 186–204.

| # | Combination tried | Why it fails |
|---|---|---|
| N1 | **An item-level link target without a root note** — the live edition always sits at the bare stem path and the buried one is renamed. | Burial keeps the file name `[P B, C quoting landed-note-lifecycle]`, and D-042 forbids a vacated path being reused by another `note_id`. A link that follows the item needs a note that *is* the item's carrier. This is why IS exists as a separate candidate and cannot be folded into NE. |
| N2 | **Designations in editable frontmatter as the default** (a rename costs one edit) `[P CA, CB, CC, A2]`. | Brief §7 admits link changes only; a preferred term is part of what a glossary entry states `[P B §9]`. Formally frontmatter is editable today, so it is the owner's reading that decides. No consolidated candidate relies on it; each says what it would save. Basis changed since — frontmatter is editable today and the finding is withdrawn: `04_review_1_distinctions_and_facts.md § 1` E1, `05_revised_candidates.md § 2.1`. |
| N3 | **Item roots × acceptance cited by block from code.** | A test that exercises one acceptance case must anchor `…~2.md#^a2`, i.e. a statement, which goes stale on every reword. "Code follows the item" holds only for an anchor on the whole requirement. IS keeps both and says so. |
| N4 | **Section-typed relations with no frontmatter mirror** (BA, BP, CB as written). | Their one check is a capability nobody has seen in Lynkeus; with the mirror of Y3 the pure form buys nothing more. Dropped as a standalone choice. |
| N5 | **A landing steward together with script and hooks** (D2 + D1). | Redundant: the steward's uniformity is what the script gives deterministically; D2 itself notes its advantage then "shrinks to bookkeeping". It adds a run, a hand-off and two agents to the lean set. Kept only as the fallback of flip condition F5 (hooks cannot guard an external vault): `05_revised_candidates.md § 9.2`, `02_planner_detail.md § 14`. |
| N6 | **Passages × per-demand lifecycle or item roots.** | A demand inside a passage cannot have a status, a successor or a root of its own; one unsettled demand keeps the passage `proposed`. CP carries this as its defining cost. |
| N7 | **A stored "in question" status on the dependent** (A1, A3, CC). | It is a second thing to keep in step with the links, and CC found it collides with "`accepted` forbids …". Replaced by the derived state of Y5 everywhere. |
| N8 | **Domain in the identifier of a requirement** merged into NE. | A requirement may span two domains and domains are re-cut `[P A1, D3 drawbacks; R on classification inside ids]`; a concept, by contrast, *is* identified by its domain (D-065 item 7). NE and IS resolve T1 per kind; DF and CP keep the domain in every id as their own trade. |
| N9 | **Per-domain counters** (BA, CB, D3). | An extra demand on Lynkeus beyond "counters" `[O]`; with the domain out of requirement ids (N8) one vault-wide series is enough. DF and CP avoid counters altogether. |
| N10 | **Number plus slug in one basename with editions** (`REQ-42-refund-window~2`). | The slug freezes a topic word, and two branches minting the same number with different slugs merge silently — the recorded `TASK-00080` case `[R]`. The Git-conflict property needs basename = identifier exactly. KN keeps `HANDLE-slug` and therefore keeps the silent double mint until something checks handles. |
| N11 | **One statement kind × typed edge targets.** | Every target is a `statement`; kind-level checks become field-level `[P CC]`. Y15 moves the check to the name, by script; from Lynkeus it still needs "an edge constrained by a property of its target". |
| N12 | **Embedding the live statement in the root's body** (`![[REQ-12~2]]`, target repointed on each edition) to give the human zero hops in IS. | Untested in Obsidian here; it is a line that is only a link (against rule 1 of `05_revised_candidates.md § 2.4`) and a second pointer beside `stated_by`. Recorded as an untested option, not used. |

## 5. Forms and parts never consolidated

### 5.1 Controlled-language form (planner C, candidate B)

Source: C 567–690, 809–844 (CB). Of its seven kinds the two below are in no later file; the kind list
that stands is `05_revised_candidates.md § 2.5`.

*Rules are written only over defined concepts and fact types; a link's relation is given by the
section it stands in; a domain is a note; the S9 judgement is a note of its own.*

- **What a reference refers to.** One landed edition; the stem names the item — as in CA. What
  differs: there are **no dependency edges in frontmatter**. A statement's body links are its
  dependencies, each stated once, and the record of whether it still holds after a change is a
  separate **review note** that covers the whole change set.
- **Carrier of a domain.** A `domain` note; every statement has `bounded_context: "[[billing]]"`,
  an edge that must resolve to a note of kind `domain` (*barely*: typed target). Homes are flat.
  The existing required field is reused; it is untyped today `[F vocabulary/.vault-spec.txtpb]`,
  so a wikilink string already validates. In Obsidian, the backlinks of `billing` are the derived
  list of everything in the domain (T5 without an index).
- **Where a specification note ends and a decision begins (U8).** Requirement and invariant are
  the same kind, `rule`, told apart by `job`.

| Kind | Home | Identifier | Frontmatter beyond the baseline | Body (closed, ordered `sections`) |
|---|---|---|---|---|
| `fact-type` (new) | `fact_types/` | `billing.account-is-charged-for-payment[~n]` | `bounded_context` · `status` · `subject`, `object` (edges to terms) · `each_subject`, `each_object` any/some/at_most_one/exactly_one · `change`, succession | `## Reading` both directions · `## Population` one true sample, one excluded sample (ORM's population check `[R glossary §3 R]`) |
| `rule` (new) | `rules/` | `billing.R.12[~n]` | `bounded_context` · `job` necessity/obligation/prohibition/admission · `status` · `change`, succession | `## Rule` · `## Check` · `## Grounds` · `## Open` |

- **Relation vocabulary.** Concept to concept: `broader`, `part_of` (edges on the term), and any
  *named* relation as a `fact-type` note with typed ends — the lightest faithful stand-in for an
  object property `[R glossary §3 inference]`. A fact type earns a note only when a second rule
  uses it (F.17's gate of durable reuse `[R fpf Q1]`); before that it is a verb phrase in the rule.
  Cross-domain: the five mapping relations. **Rule to its neighbours: by position.** A link in
  `## Rule` to a term or fact type *is* "uses"; a link in `## Grounds` to a decision or goal *is*
  "rests on / serves", to another rule "refines"; a link in `## Open` to an open question *is*
  "blocked by". Each relation is stated once, in the sentence that needs it (T3 resolved toward
  prose; K10 cannot arise because there is no second statement to disagree with).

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

**Strongest advantages.** Each relation is stated once, where it is read; the S9 judgement is
recorded with its reasons and across the whole change set; undefined vocabulary is visible by
construction in a rule sentence; rule numbers survive rewording.
**Real drawbacks.** Six kinds before a single case was read; the most Lynkeus work, and until it
exists nothing ties a rule's links to its sections; a review note per meaning change; rule ids are
mute and dense.
**What would make it fail.** Lynkeus not reading links by section; writers (models) drifting from
the sentence form — no study covers agents maintaining such a form over time `[R glossary §7 gap]`.

### 5.2 Provisional handle and two-phase mint

Source: A 551–577 (A2, the parent of IS; its requirement ids are `REQ.12` for the root and
`REQ.12~2` for a statement).

**Minting (S5).** On a branch a new requirement root carries a provisional handle
`REQ.x<four base-32 characters>`; at landing Lynkeus assigns the next number and rewrites, within
the branch's own diff, the file names, the `handle` values, the links and the code anchors that
mention the provisional handle. Nothing already landed is rewritten. This is kadmos's own planned
two-phase mint `[R identifier_schemes A1]`.

**Revision of D-015 (larger than candidate 1's).** The typed handle moves from `aliases` to a new
field `handle` for the new kinds (the role `typed_id` gets a second admitted property); `aliases`
holds human titles there. Landed notes keep their handle in `aliases` and stay valid. D-014's ban
on a bare `id` key is kept. D-064, D-065, D-043 kept.

### 5.3 Generated projection as the bridge

Source: A 147–164; the rest of planner A's agent-side base is in `05_revised_candidates.md § 2.7` and `§ 3`.
The bridge that stands is the `vocab --legacy` view (`05_revised_candidates.md § 2.7`).

- **Compatibility projection**: while consumers still read `domain_model.md`, that file is
  *generated* from the notes (glossary table, invariant list with ids) by a script in devbox-setup
  `bin/`, never written by hand (D-020 forbids a hand-kept index, not a derived view). Consumers
  are moved to ids one at a time; the projection is deleted last.

### 5.4 Meaning in the body, words in frontmatter

Source: C 80–90, item (a). An alternative not taken as the default: it is level (c) of question Q-A,
`05_revised_candidates.md § 2.1`.

**(a) Meaning in the body, words in the frontmatter.** The body of a concept entry states the
meaning and never contains its own term (ISO 704: a definition must be substitutable for the term
and not repeat it `[R glossary §1 R]`). The designations — preferred term, admitted synonyms,
forbidden synonyms, former terms — are frontmatter fields. Consequence under the accepted rules,
with no extension: a **rename** is a frontmatter edit of one file; a **change of meaning** is a
successor. The two events G5 wants "visibly different" differ at the level of the file system.
`[U]` This uses the frontmatter rule for content a reader cares about; if the owner regards a
preferred term as part of the statement, renames become successors and row C4 worsens for all
three candidates equally.

### 5.5 Statement checker, domain sweep, per-domain counters

Source: D 1127, 1156–1190, 1353–1355 (D3, a parent of DF); the rest of its agent side is in
`05_revised_candidates.md § 3`. The landing gate named below is the one of `05_revised_candidates.md § 2.6`.

| Role | Holder | Decides | Writes | Reads | Reaches the owner | Tools | Lean |
|---|---|---|---|---|---|---|---|
| `domain_modeller` | subagent | words, definitions, boundaries, invariants; in a *domain sweep*, which terms duplicate or contradict each other | `term`, `invariant`, `bounded-context`; modelling `decision`s; a sweep record | the domain's folder, which is small enough to read whole | stop-list items through the main session | as today | deployed |
| independent check (no new role) | `statement_checker`, started by `/techne-spec` on the drafted notes when the analyst's record lists unvalidated assumptions; the advocate round the commands already run for competing interpretations `[F CMD/techne-domain-analysis.md:34-62 via the note on agents]` | nothing | returns findings | the drafted notes and the analysis record | — | as today | `statement_checker` is deployed `[F CLAUDE_DELEGATION_LEAN.md:17-19]` |

**Curation.** No curating agent. The modeller sweeps a domain's vocabulary when asked and at each
vocabulary pass (the folder is its unit). The analyst reads the titles of the domain's live
requirements before writing a new one. The landing gate keeps supersessions from leaving
stale dependents. What nobody does: look for a contradiction between two requirements of
*different* domains — that is left to review at each change, and is this candidate's gap on K11.

**Per-domain counters.**

| Kind | Grammar | Example → path | Who mints | Counter | On rename / re-domain / burial |
|---|---|---|---|---|---|
| `requirement` | `<ctx>\.R[1-9][0-9]*` | `billing.R12` → `requirements/billing/billing.R12.md` | number: Lynkeus at landing, per domain and kind (interim: the script) | yes, per domain — numbers stay small and two teams in two domains never collide | title not in the id; **a move to another domain is a new identity** (successor, `change: move`); burial moves the file, id unchanged |

- **S5.** Counters are per domain; two branches adding to `billing` both mint `billing.R13` and
  meet as an add/add conflict on one path; `renumber` on the later branch. Branches in different
  domains never meet. The same new term key twice is a path conflict for the modeller.

## 6. Ideas set aside before the candidates

Source: C 1160–1177, planner C's stepping stones kept as record, not offered.

- **A mutable grant for `vocabulary/`** (in-place reword with an `edition` counter and a pin on
  each referrer). Would have bought: one edit and no mint per reword or clarification, links that
  never go stale from vocabulary churn, a mapping kept as a section of the entry. Would have cost:
  the validator can no longer compare landed bytes for that subtree; "what changed" moves to Git;
  "reword or meaning change?" becomes a trusted label — the exact objection in D-064's rationale
  `[F D-064]`. **Closed by the owner ruling.** What survives legitimately is § 5.4.
- **A head note per item** with a mutable `current` pointer: true item identity under D-064, but
  the head is an empty note (against G1) and a hand-kept pointer (against D-020).
- **A vault per domain**: homonyms separate by construction and S9 falls on a dependency update,
  but an upstream vault cannot find its dependents, Obsidian has no backlinks across vaults, and
  O3's default requires several domains in one vault. Kept as the last line of § 3.
- **Designation notes apart from concept notes** (SKOS-XL, SNOMED descriptions): nearly empty
  notes and a double hop; frontmatter designations give the same events more cheaply.
- **Opaque sparse ids for concepts** (OBO): stable under everything and safe against guessed ids
  (T10), but mute — the property the owner called insufficient `[O]`.

## 7. Problem formulations stated by one planner

Source: B 128–145; D 42–85. The causes all planners share: `01_goals.md § 2.1`.

Planner B (W, A, P are BW, BA, BP):

| # | Formulation | What it makes central | Evidence | What it would change | Carried? |
|---|---|---|---|---|---|
| F3 | **Two readers.** The human reads display text, the session reads the raw target and must load a file from it | what the target string tells an agent: kind, domain, revision, path | `[I]`; K8 `[G]` | the identifier grammar; whether an id expands to a path | yes — drives candidate A |
| F6 | **Double statement.** The relation is "really" in frontmatter, so the body link is felt as a citation and placed like one | where the typed relation lives | K10 `[G]`; `## Sources` lists account for most list-only links `[M, I]` | relation carried once | yes — W keeps two carriers and checks them; A and P keep one |

Planner D:

| # | Formulation | What is central | What it suppresses | Evidence it needs | What it would change downstream |
|---|---|---|---|---|---|
| P4 | Readers load a 5–8k-token file to use three paragraphs | what a consumer is handed and loads | writers | token counts on a real `domain_model.md` (none examined, U7) | briefs carry note locations; a derived vocabulary view replaces the glossary table |
| P7 | The lean profile is already the arrangement the tools of 2025–26 converged on; the full profile is the outlier | profile parity | the value of role independence | owner's experience on the work machine | full and lean share the specification step; they differ only downstream |
| P8 | Specification work has no run-level protocol: no `step` value, no commit rule, no record of what a run decided | the run and its commit | note form | none beyond `[F SK/commit-and-pr-text/SKILL.md:88]` | new `step` values; notes carry `run`; verdicts are working records |

**Incompatible pairs.** P2 against the reason `domain_expert` exists ("challenges PM assumptions"
`[F AG/domain_expert.md:3]`): a judgement held in the main session cannot also be the independent
challenger — the challenger must stay a separate holder. P3's "one landing hand" against P7's
"fewest sessions". These are tensions T11 and T6 of the goals and are resolved differently per
candidate.

## 8. Flip conditions not carried into `05_revised_candidates.md § 9.2`

Source: B 1289–1301 (rows 1, 2, 5, 6; W, A, P are BW, BA, BP); D 1414–1460 (item 7); S 1615–1638
(row F12).

| If this turns out true | Effect |
|---|---|
| Lynkeus cannot read body links at all and will not learn to | A and P lose their only relation check; W's frontmatter fields become the one checkable carrier |
| Lynkeus can read body links by section | W's double statement buys nothing |
| No tool repoints links in bulk | P's reword cost falls on people; A and W degrade less |
| The owner cites requirements by number in talk and commits | favours W and A over P's `invoicing#^req-3` |

- *The main thread can be started under an agent definition.* Then D2 can drop its relay and
  moves toward D1 on directness while keeping the agent file as the role's carrier.
  The premise is unverified; D2 is the fallback of `02_planner_detail.md § 14`.

| # | Condition or unknown | Candidates affected | Cheapest test |
|---|---|---|---|
| F12 | Paragraphs under one key cannot be compared better than by bytes | CP (a reword and a meaning change look alike to the tool) | none cheap; the author's `change` declaration is the only signal |

## 9. Observations and readings

### 9.1 Link positions, measured

Source: B 70–91.

The goal-setter named two candidate mechanisms (K9): no rule on where a link goes, or a
`HANDLE-slug` basename that cannot serve as a phrase. kadmos lets the two be told apart, because it
holds both sorts of target. I classified every body wikilink outside `templates/` by whether its
target basename starts with a handle (`D-064-…`, `CAD-FR-32-…`) or is a plain slug
(`landed-note-lifecycle`) `[M]`:

| Target basename | Links | Inside parentheses | Opening a list item | A list item that is only the link |
|---|---|---|---|---|
| handle + slug | 732 | 52 (7.1 %) | 190 | 161 |
| plain slug | 774 | 67 (8.7 %) | 129 | 65 |

(My pattern finds 1506 links against the goal-setter's 1716; the proportions are what matters.)
Links to phrase-capable basenames are parenthesised at least as often as links to handle
basenames. CAD-FR-21 shows the same in apme with claim-shaped basenames. **Reading `[I]`:** a
readable basename does not by itself stop the trailing habit — this is the refuting observation
K9 itself listed. A rule about where the link sits is necessary in every candidate. The basename
still matters, for a different reader: a human in Obsidian sees the display text, a session reads
the raw `[[target|text]]`, so the target is what an agent reads and what it must turn into a file
to load. The candidates therefore share one writing rule and differ in what the target string is.

### 9.2 What FPF's own identifiers show

Source: A 67–77.

**What FPF's own identifiers show (worked example).** `[F FPF-Spec.md headings]` The ids are
`<part letter>.<number>[.<number>][.<MNEMONIC>]`, plus `:<section>` for a place inside a pattern
(`A.1.STM:4.4`), and each pattern closes with `<id>:End`. Three lessons I use: (1) the id and the
title are separate, so a title is reworded without touching any reference (`B.5.WN` survives any
retitling); (2) a mnemonic suffix (`STM`, `ADR`, `WN`) is a memory aid that makes no claim, so it
may lag behind the title without lying; (3) where a *meaning-bearing name* was the identity
(`U.BoundedContext`), retiring it left every older text citing a dead name `[R fpf_patterns edition
warning]`. So: meaning goes in the title and the body, a mnemonic may go in the id, and a claim
must not. `:` cannot be used in a kadmos file name and `~` and `.` can
`[F .vault-spec.txtpb entry_names: 0x3A excluded, 0x2E and 0x7E admitted]`.

### 9.3 What C8 does not count

Source: A 1141–1143; candidate 2 is A2, the parent of IS; C8 and C13 are characteristics of
`01_goals.md § 6`.

**A remark on the characteristics (I still reported against them).** C8 counts kinds, fields,
agents and skills; it does not count notes per item, which is where candidate 2 pays most. C13
catches part of it. I state it so reviewers do not read candidate 2's cost off C8 alone.

### 9.4 Terminology practice read

Source: C 43–79, item 7.

**Terminology practice agrees with D-064 at the level of meaning**: ids are permanent, the
meaning of an id never changes, a meaning change is retire-plus-new with a typed pointer, and a
rename is a new preferred label on the same id `[R glossary §6: OBO V, SNOMED V/R, KGCL R]`.
FPF F.13 says the same in other words: "Keep the named value, its meaning and its expression
distinct … A rename cannot supply that decision" and "Leave past texts as written and add
read-paths" `[F FPF-Spec.md F.13:4, F.13:7]`.

### 9.5 Why `part_of`

Source: C 205–246 (CA). The relation list that stands: `05_revised_candidates.md § 2.5`; `meta_kind`:
`02_planner_detail.md § 4`.

- Concept to concept, closed: `broader` (is-a) and `part_of`, both frontmatter edges, both
  acyclic. A.14 distinguishes component, portion, aspect and phase `[R fpf Q3]`; a software
  glossary affords one `part_of` and marks phases by `meta_kind: phase`. Every other relation
  between concepts is a sentence in `## Meaning` with a woven link — associative, untyped,
  unchecked, on purpose.
- Cross-domain, closed: the five mapping relations (F.9's same-family kinds `[R fpf Q1]`), as a
  field of the mapping note; loss and bounded use as prose.

### 9.6 Which FPF pattern produced which construct

Source: C 1178–1217, planner C on its own candidates (A, B, C are CA, CB, CC). Why each run applied
the patterns again: `00_owner_brief.md § 9`.

- **PSDA.1** — produced planner C's eight problem formulations;
  kept three roots that differ materially instead of three variants
  of "add a term kind". PSDA.5, PSDA.8 and PSDA.9, to which it routes, were **not read**; the
  flip conditions are my own, not the product of PSDA.9.
- **B.5.2 / B.5.2.1** — kept B (formal) and C (lean) alive after A looked sufficient; kept the
  withdrawn mutable candidate and four more as recorded rivals. Only the heading and checklist
  location of B.5.2.1 were consulted, not its full Solution.
- **C.40** — reuse before invention: the frontmatter rule, `standards/` as the precedent for an
  uncounted flat home, D-005's subdirectories, `open-question` with `resolved_by` for competency
  questions and for S9 (C), the answer template, SKOS/F.9's five mapping relations, SSSOM's
  justification idea reduced to `authorship` and prose, OBO/SNOMED retire-plus-new.
- **C.38 / C.39** — the three candidates are worked at one scope, against the same nine scenarios
  and the same thirteen characteristics, with shared parts factored into one section so that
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

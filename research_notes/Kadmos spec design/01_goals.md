# Goals of the design, with justification (stage 1 of 4)

Handoff carrier for the planning agents, the reviewers and the acceptance agent. It stands on
`00_owner_brief.md` (the question, the owner's statements, the rules) and on the research report
`/home/user/devbox-setup/reports/Спецификация и онтология в Kadmos.md`. Nothing here is a design.

**Marks.** `[F path]` fact read in a file in this session · `[R §n tag]` finding of the research
report, with its section and its own tag (read / search / recall / inference) · `[O]` owner
statement in the brief · `[I]` my inference. Paths without a prefix are in `/home/user/kadmos`;
`AG/`, `SK/`, `CMD/` are `roles/devbox/files/dot_ai/{agents,skills,commands}/` in devbox-setup.

**FPF patterns applied, and what each changed.**
- A.1.STM — separated two things to be designed from the thing they serve, moved upward to the
  whole in which they work (a project repository with its vault, code, Git, Lynkeus, Obsidian and
  agent sessions), and located the first unsupported dependency (section 1.5).
- C.28.CM — turned the list of symptoms into mechanisms with an evidence class each; showed that
  several "failures" are structural possibilities nobody observed, and that one persistence
  mechanism (nothing checks a note when it is written) would outlive every other repair.
- GOALS.7 — shaped section 7: result and receiving use, authority, means actually available,
  completion judged by someone other than the author, what to return.
- A.7 — produced the vocabulary below and the review in section 9.

## 0. Words used in this file (A.7; keep them apart downstream)

| Word | What it selects here | Not the same as |
|---|---|---|
| **note** | one Markdown file in a vault: a carrier with frontmatter and a body | the statement it carries |
| **statement** | one claim a note makes (a demand, a definition, an invariant, a decision) | the note; a note may be replaced while the claim's subject stays |
| **item** | what a reader means by "that requirement" or "that concept" across all notes that have stated it over time | any one landed note (a *revision* of the item) |
| **concept** | a unit of meaning inside one domain | the word used for it |
| **term** | a word or phrase that designates a concept in a domain (one preferred, others admitted or forbidden) | the concept; the kadmos kind named `term` |
| **identifier** | a string minted once to refer to a note or an item (`note_id`, handle such as `D-064`) | the file name, the path, the title |
| **path** | where the file is (`decisions/2026/11/D-064-….md`); today the link target | the identifier |
| **kind** | a declared note kind in `.vault-spec.txtpb` | a directory (its home), a template |
| **agent role** | a description: an agent file or skill in devbox-setup | the model session that holds the role for one run; a session can hold a role its machine did not deploy as an agent |
| **skill** | a description of a method | the work a session does when it follows it |
| **goal** (§3) | an outcome for a named user | a *requirement on the design* (§4), a *check* (per goal), a *comparison characteristic* (§6) |

"Specification" below always means a project's own specification: the set of statements about one
product. It is a use of descriptions, not a kind of object `[R §3 read, FPF E.10.D2]`.

## 1. Systems, uses, participants (A.1.STM)

### 1.1 Three things, not one

| | What it is | Where it lives | Who changes it | Status |
|---|---|---|---|---|
| **P — a project's specification** | statements about one product: demands, definitions, invariants, scenarios, their reasons and open points | notes in a *descendant* vault inside the product's repository | the product's owner and the sessions working on that product | **the use both designs serve**; not designed here |
| **A — the kadmos vault form** | declarations: kinds, fields, relations, identifier rules, lifecycle, link rules, templates, standards | `/home/user/kadmos` (`.vault-spec.txtpb`, folder deltas, `standards/`, `templates/`, `distribution/`) | the owner, by decision notes in kadmos | **to be designed (options)** |
| **B — the agent set** | descriptions of roles and methods: `technical_product_manager`, `domain_expert`, `domain_modeller`, the skills and commands around them, their consumers | `/home/user/devbox-setup/roles/devbox/files/dot_ai/` | the owner, by edits deployed through the playbook | **to be designed (options)** |

Both A and B are descriptions; neither acts `[I, A.7]`. A takes effect only when Lynkeus runs
against a vault, when Obsidian resolves a link, and when a writer follows it. B takes effect only
when a model session holds a role. kadmos ships declarations only — no validator, generator or CI
check of notes `[R §1 read; F README.md:5]`. A design that "puts a rule in kadmos" has therefore
changed a text; whether anything enforces it is a separate claim about Lynkeus or about a session.

A is not the container of P and B is not its maker in the part–whole sense: P lives in a
descendant vault that *extends* A ("may add, never redefine" `[F decisions/2026/07/D-015-cadmus-iwe-split.md]`),
and B's sessions *write and read* P. kadmos's own vault (decisions, standards about kadmos) is a
fourth thing — an instance of A describing A — and is where the design's own decision notes would
land; it must not be confused with P.

### 1.2 The whole in which they work

A project repository at one moment: code with `ariadne-kadmou[<kadmos-link>]` anchors; a descendant
vault of notes; Git branches worked in parallel and merged; Lynkeus run by hook or CI (assumed,
see 1.5); Obsidian open on the vault for the human; one of two agent deployments — full (pipeline
of role-holding subagents) or lean (main session with Superpowers skills, the TPM, planner and
engineers not deployed `[F roles/devbox/defaults/main/core.yml:153-174]`).

### 1.3 Participants and what each needs from P

| Participant | Uses P to | Needs from A | Needs from B |
|---|---|---|---|
| **Owner** | decide what the product must do; answer open questions; see what changed and why | a form short enough to read and review per change | to be asked the questions only he can answer, once |
| **Human reader in Obsidian** | read one note as a unit of meaning, follow links, see backlinks | links that resolve by Obsidian's own rule; prose that reads without the frontmatter | — |
| **Writing sessions** (today TPM, domain_expert, domain_modeller; also planner, architect, designer write spec-like content in five decision forms `[R §7 read]`) | record demands, definitions, invariants, decisions, open points | a declared kind and home for each thing they write; ids they do not have to invent | one method for writing a note, wherever the session runs |
| **Reading sessions** — planner, API and DB designers, engineers, test writers, reviewer (vocabulary check C-10), `formal_model_writer`, `observability_engineer`, skill `tla-plus`, schema block `domain_compliance` in `se_output.schema.json` `[R §2 read]` | get the current demand, the meaning of each word in its domain, the invariants, the reasons | to load few short notes and know they are current; to tell a changed item from an unchanged one | to be handed vault locations and ids, not to recompute them |
| **Lynkeus** | — (it reads form, not truth) | declarations it can evaluate; rules for what it mints | — |
| **Descendant vaults** (daidalos, apme, nomos; not readable here) | already keep invariants, scenarios, glossaries on their own schemes `[R §1 inference from CAD-FR-32 and link vectors]` | additions they can adopt by extension without rewriting landed notes | — |
| **Code** (anchors, tests) | point at the statement a piece of code implements or exercises | a target that tells "changed since you pointed" from "gone" | — |

### 1.4 The chain from use to what must exist

1. **Use.** At any moment someone building or reviewing the product must be able to answer: what
   must it do, in which words with which meaning, why, what is unsettled — and, after a change,
   what changed and what relied on the old statement.
2. **What P must therefore do in the whole.** From any entry point (a note, a code anchor, an id in
   a commit message, a word in a review comment) reach the current statement, the meaning of its
   words in that domain, its reasons and its open points in few hops; stay correct across parallel
   branches; keep earlier statements as record.
3. **What A must provide for that.** A declared kind and home for each sort of statement; an
   identity rule that says what "the same item" is; identifier and path rules; relation fields and a
   prose-link rule; a lifecycle that makes change cheap enough to be done; a carrier for "domain".
4. **What B must provide.** A holder of product judgement who can reach the owner; one description
   of note-writing mechanics usable by every writer in both profiles; an owner of consistency over
   time; one author per kind per profile; the vault location passed to whoever writes.
5. **Methods and performers outside A and B.** Minting ids and checking declarations (Lynkeus);
   resolving wikilinks (Obsidian); transporting vault bytes (Pinax); navigation from code
   (ariadne-kadmou). None is in either repository `[R §1 read]`.
6. **Cooperation.** The handoffs: owner → judgement holder → writer → landed note → reader; and
   kadmos decision → distribution → descendant vault → devbox-setup skill text. The second handoff
   has no mechanism today (cause K1 below).
7. **Receiving use of this study.** The owner chooses among three whole options; so each option
   must be a combination whose A-side, B-side, Lynkeus demands and migration can work together.

### 1.5 First unsupported dependency, and the others that block design

**First (logically, not in time): what a reference refers to — the item or one landed note.**
Every later answer hangs on it: the identifier grammar, whether an id can expand to a path, what a
prose link, a frontmatter relation and a code anchor point at, how a glossary evolves, what Lynkeus
mints. Today identity is per landed note: `note_id`, handle, slug and dated path are all frozen at
landing, and a change of any kind is a new note with a new everything
`[R §5, §6 read; F decisions/2026/11/D-064-…md]`. Nothing identifies "the same requirement"
across its successors except walking `supersedes` `[R §5 inference]`, and the research notes
disagree on whether that is a gap `[R §5]`. No accepted kadmos decision, no owner statement and no
observed case settles it. A planner who picks an id scheme first has silently answered it.

**Others, each blocking a part of the design:**

| # | Unsupported answer | What it blocks | Who can supply it |
|---|---|---|---|
| U2 | What Lynkeus's `vault.v0` language can express and check (typed edge targets, `sections`, id grammar, uniqueness, minting) — its repository was not read `[R §1, §8]` | every "validated by Lynkeus" claim; ids minted by automation `[O]` | owner / a later read of Lynkeus; meanwhile each option lists its demands |
| U3 | The 3–5 concrete cases D-007 asks for exist only in daidalos, apme, nomos, which are unreadable here `[R §8]` | justification of each new kind | owner (direct instruction ahead of cases, as with D-035) or a later read |
| U4 | What carries a "domain": a field value, a subdirectory under each kind's home, or a separate vault — three incompatible carriers, never chosen `[R §4 inference]` | glossary, cross-domain mapping, whether a domain may appear in an id or path | the design (a choice per option) |
| U5 | Which accepted rule the owner opened besides D-015: D-033 (mutation) or D-003 (numeric directory prefixes) `[brief §3.3]` | whether an option may add a mutation mode | owner |
| U6 | How Obsidian resolves two files with the same basename in different dated directories `[R §8 not verified]` | any id or file-name rule that could repeat a basename | a test in Obsidian; not possible here |
| U7 | No real `spec.md`, `domain_analysis.md` or `domain_model.md` instance was examined, nor how often the modeller is skipped `[R §8]` | the *observed* size of the failures in section 2 | owner / project repositories |
| U8 | Where a specification note ends and a `decision` begins — a decision already "records a change of rule, vocabulary, boundary, name or schema" `[R §4 inference]` | the requirement and term kinds, and their links to decisions | the design |

## 2. Causal model and its challenge (C.28.CM)

**Question.** Why can the present arrangement not give the participants of 1.3 what 1.4(1) asks —
and what would still be wrong after the obvious repair ("make the agents write notes")?
**Contrast.** Today's arrangement against one where P is kept as notes in a vault. **Time.** The
state of both repositories at the research HEADs.

**Registration warning.** Most effects below are read off the *descriptions* (agent files, skills,
vault spec). Only three are recorded occurrences: the `TASK-00080` double mint, the invented
`note_id` values, and tests in daidalos still exercising superseded notes (all `[R §5–6 read]`,
the last through a request file, not the vault). "Terms drift" and "changes leave no trace" are
what the structure permits; no artifact showing them was examined (U7). The model therefore
supports *recognising* where the arrangement cannot work; it does not measure how often it fails.

### 2.1 Mechanisms

| # | Cause → effect | Evidence | Rival account | What would refute the link |
|---|---|---|---|---|
| K1 | Nothing ties devbox-setup texts to the kadmos form (no test, hook or pinned version) → `SK/config` and `SK/tla-plus` still show the buried three-field anchor and `anchored_by`; `config` describes homes and ids (`requirements/`, `REQ-NNNNN`) that kadmos never accepted; the three agents write to `{PLANS_DIR}/{JIRA_ISSUE}/{BRANCH_NAME}`, which `config` no longer defines | `[R §1, §2 read]`; `PLANS_DIR` still named in 23 files under `dot_ai/` `[F grep -rl]` | Deliberate staging: the change that moved agent working records into the vault left the three agents for later | a devbox-setup note stating the deferral and its plan; a test pinning skill text to a kadmos standard |
| K2 | P's carrier is one monolithic file per agent per branch, with no lifecycle → a changed demand is an edit inside a large file; nothing records that it changed or why; the file's fate follows the branch | structure `[R §2 read]`; "lost with the branch" `[I]` — where `PLANS_DIR` physically lives was not established | The plans directory is long-lived and Git history is trace enough | a plans directory shared across branches with usable history per requirement |
| K3 | The only glossary is a table inside `domain_model.md`, written third in the pipeline by an agent the skip rule lets a run omit, after two agents have already written in their own words; only the reviewer (C-10) is told to check against it → words for one concept can differ between spec, analysis, model and code | structure `[R §2 read]`; drift itself `[I]`, not observed | Models paraphrase regardless of a glossary; a glossary removes only lexical ambiguity `[R §8]`, so drift would remain | two real artifacts using one word consistently without a glossary; or drift persisting where every writer was given the glossary |
| K4 | Each agent file carries its own format and nothing checks it → three id styles per thing (`FR-001` / `FR-1` / `REQ-NNNNN`; prose / `INV-1` / `INV-NNNNN`), five forms of decision, acceptance criteria written twice (TPM table, planner `AC-n`) with a third author named who does not exist | `[R §2, §7 read]` | Harmless: consumers never join across files | a consumer that joins on these ids and works — in fact `se_output.schema.json` carries `invariants_implemented[].id`, so at least one join exists `[R §2 read]` |
| K5 | A has no kind for a requirement, invariant, scenario, concept or specification; `term` is declared with one untyped required field (`bounded_context`), no status, no succession fields, and zero notes `[F vocabulary/.vault-spec.txtpb]` → a session that wanted to write P into a vault has nowhere to put it | `[R §1 read]` | The lack is correct for kadmos-core: descendants already carry such kinds, and the right home for them is the descendant | reading the descendants (U3) |
| K6 | Identity is per landed note and landed bodies are not retargeted (D-062) → after a successor lands, every prose link, relation field and code anchor that pointed at the predecessor points at a buried note; "kept on purpose" and "forgotten" look the same | `[R §5 read; CAD-FR-32]` | The key is not missing, a resolver is: walking `supersedes` by tool gives the current note | a tool that reports, per reference, current / changed / deliberately pinned, using only today's fields |
| K7 | Handles are dense per-prefix counters minted by the writer as "largest + 1" on its own branch; `note_id` is produced by pattern → silent double mint on parallel branches; invented ids that resolve to someone else's note | `[R §6 read]` | — | — (recorded) |
| K8 | A counter handle says the kind and nothing else; the meaning sits in a slug frozen at landing; there is one counter per prefix for all domains → `TERM-007` is mute in prose and code; two homonyms differ only by number and slug; for kinds whose natural key is a name the counter adds a lookup and no information, while for kinds cited by number (decisions) it is how people refer to them | owner `[O]` for the asymmetry; mechanism `[R §6 inference]` | Muteness is the property that keeps an id stable: OBO, SNOMED, SysML v2 keep meaning and context out of the id `[R §6 read/search]` | not refutable as fact — it is a trade-off, carried to section 5 |
| K9 | A link's target text is the file basename `HANDLE-slug`; display text is almost never used (10 piped links in all of kadmos `[F count]`; a request to carry the claim as display text, CAD-FR-21, is only proposed `[F requests/…/CAD-FR-21-…md]`); no standard says where in a sentence a link goes → the basename cannot stand as a noun phrase, so the writer explains first and cites after, in parentheses or as a bare list item | owner `[O]` for the observation; in kadmos's own notes 114 of 1716 body wikilinks sit inside parentheses and 310 open a list item `[F count by script over *.md outside templates/]`; the mechanism `[I]` | Citation habit of the writing model, independent of the basename; or a wish to keep prose free of link noise | notes with readable basenames that still cite in parentheses; or a writer told to weave links who does so with today's basenames |
| K10 | Typed relations exist only as frontmatter fields with untyped targets; body links carry no relation → a reader of the prose does not see the relation, a checker of the frontmatter does not see the prose, and the two can disagree | `[R §3, §4 read]`; disagreement `[I]` | Intended division: D-065 buried relation words on links because they "said nothing the link did not" `[R §1 read]` | — (a tension, section 5) |
| K11 | Nobody owns consistency of P over time: `consistency_checker` checks the agent library, `doc_updater` follows code → contradictions between notes accumulate unseen | `[R §7 read]`; accumulation `[I]` | Review at each change is enough | — |
| K12 | The note format is carried by agent files; the lean profile does not deploy TPM, planner or engineers → on a lean machine the kind `config` assigns to the TPM has no deployed author, and `invariants/` has two | `[R §7 read; F core.yml:153-174]` | Lean is meant to have no spec pipeline | owner statement that lean machines never write P |
| K13 | The commands resolve `VAULT` and then pass `{PLANS_DIR}` to the agent `[R §2 read]` → a role-holding session cannot write into the vault even if its file told it to | read | — | — |
| K14 | The TPM role is held by a subagent that cannot speak to the owner; it returns up to seven questions per pause → the owner's intent reaches the note through relays | structure `[R §7 read]`; loss of quality `[I]`, never measured | Independence of a subagent is worth the relay | measurement, none exists |
| K15 | `bounded_context` is a free string; there is no context entity, closed list or map; the one sanctioned cross-vault term relation (a linking note, D-065 item 7) has no schema → a per-domain meaning cannot be checked and a cross-domain mapping has no declared form | `[R §4 read]` | — | — |
| K16 | Every change of a landed body costs a new id, a new file, a frontmatter edit and a move to `graveyard/` → writers keep fast-moving content out of notes, or batch changes; burial cost per round already lost a deliberation (OBJECTION-002) `[R §5 read]` | cost read; avoidance `[I]` | Small notes make the cost small enough | counting operations on a realistic change (characteristic C4) |
| **KP** | **Persistence.** Nothing evaluates a note at the moment it is written: kadmos holds declarations, devbox-setup has no hook bound to these artifacts, Lynkeus adoption is future `[O]` → any rule the design states in prose decays the way `config` did (K1) | `[R §1, §2 read]`; decay `[I]`, with K1 as the one worked instance | Discipline in agent files is enough | a prose-only rule that stayed true across a kadmos change |

### 2.2 What the challenge changes

- **One upstream cause explains several symptoms.** K1 (no tie between the two repositories)
  accounts for the stale `config`, the stale `tla-plus`, the missing directory and the monoliths.
  They are not four problems. But removing K1 leaves K5, K6 and KP in place: agents rewritten to
  "write notes" would have no kind to write, no item identity, and nothing checking them.
- **Three links are inference standing on structure** (K3 drift, K2 loss, K14 relay loss). Goals
  attached to them are justified by what the structure permits, not by counted failures.
- **K7 is real and recorded, and the owner has assigned its repair elsewhere** (Lynkeus mints
  counters `[O]`). It is a cause to hand to Lynkeus as a stated demand, not one to design around.
- **K8 and K10 are not defects with a single cause but trade-offs** whose two sides are both
  supported; they appear as tensions, and no goal claims to remove them.
- **K9 has two candidate mechanisms that call for different repairs** — a rule about link
  placement (agents), or link text that can serve as a phrase (vault form). The count shows the
  parenthesised form is a minority in kadmos's own notes; the owner's "often" may refer to other
  vaults or to agent output. A design should not assume one mechanism.
- **Still unknown:** U2–U7 of section 1.5; whether readers (agents) answer better from many short
  notes than from one long file — no study was found for agents maintaining a requirement graph or
  glossary over time `[R §5]`.

## 3. Goals

Reference scenarios used in the checks (reused in section 6; the names are placeholders, not a
proposed form):

- **S1** A new demand in domain *billing* that uses the word "account", rests on one decision and
  is blocked by one open question.
- **S2** That demand is reworded without change of meaning; later its meaning changes.
- **S3** "Account" is also a concept in domain *identity* with a different meaning; the billing
  term is later renamed; later the billing concept's definition changes.
- **S4** The demand is split in two while a test in code still points at the original.
- **S5** Two branches each add a demand and a term on the same day and are merged.
- **S6** S1 on a lean machine (no TPM, planner or engineer agents deployed).
- **S7** A reader holds only an identifier copied from a commit message and must open the file.
- **S8** One existing `domain_model.md` (glossary table, `INV-n`, state machine) is carried over
  while `tla-plus`, the reviewer's C-10 and `se_output.schema.json` keep working.

| # | Goal (outcome, for whom) | Removes | Priority |
|---|---|---|---|
| G1 | A human in Obsidian or a session that loads one specification note gets one unit of meaning as coherent prose, short, with every other note it depends on linked at the words that name it | K2, K9 | must |
| G2 | Whoever refers to a requirement, concept or invariant — in prose, in a relation field, from code — can tell which item is meant, reach its current statement, and learn whether it changed since the reference was made | K6 | must |
| G3 | Every identifier a session or a human writes belongs to a declared grammar fitted to its kind, is minted rather than invented, carries a counter only where the kind is cited by number, and leads to the file | K4, K7, K8 | must (path derivation: should) |
| G4 | A reader of one requirement note sees one checkable demand, how it would be known to be met, and — by links he can follow and a checker can verify — the decision behind it, the open questions on it, and the terms it uses; acceptance criteria are authored once | K4, K5, K10, U8 | must |
| G5 | Any writer or reviewer can resolve a word to exactly one meaning for a named domain, see its admitted and forbidden synonyms, and see how it relates to the same word or the same concept in another domain; the glossary outlives every branch and has one accountable role | K3, K5, K15, K2 | must |
| G6 | After any change to a specification, the current state is readable as the set of live notes, the change has left a trace that says what sort of change it was, and the cost of a small change is small enough that it gets made | K2, K6, K16 | must |
| G7 | Product judgement has one named holder who reaches the owner; note-writing mechanics are described once and reach every writer in both profiles; each kind has exactly one author role per profile; consistency over time has an owner | K1, K4, K11, K12, K13, K14 | must |
| G8 | Each structural rule the design relies on is either stated as a declaration Lynkeus is asked to evaluate, with the capability named, or explicitly left to a named role's judgement — none rests on prose discipline alone | KP, K1, K7 | must |
| G9 | The move from today's monoliths and from the stale `config` / `tla-plus` conventions has an order in which no consumer of `domain_model.md` loses its input at any step | K1, K13 | must |
| G10 | What requirements serve — goals, metrics, personas, assumptions, strategy — has a place to be stated and linked, no larger than cases justify | K5 (the `serves` gap), `[O]` on the PM role | should |

### G1 — Short notes that read as prose, with woven links
*Why now.* It is the owner's explicit correction to the research (B.5.WN with the Obsidian nuance)
`[O]`, and it constrains every kind: a rule about what a link's visible text is cannot be added
after ids and file names are fixed (K9).
*Recognised when.* On a candidate's example notes: (a) strip the link brackets — every sentence is
still grammatical and says the same; (b) delete every parenthesis — no link is lost; (c) no section
consists only of links; (d) a session given the S1 requirement note and allowed one hop answers
"what must the system do, what does 'account' mean here, why, what is open" correctly; (e) the note
fits on one screen or the candidate states its length bound. Today's defect, for contrast:
`There are no append-only sections ([[D-054-every-body-is-immutable]]).` `[F D-064]`.

### G2 — One referent for the same item through change
*Why now.* It is the first unsupported dependency (1.5); the research names it the main gap rather
than the id grammar `[R §6, conclusion]`; a recorded pain exists (CAD-FR-32).
*Recognised when.* Run S2 and S4: the candidate shows what the test's anchor, a prose link in
another landed note and a coverage field each resolve to after every step, and for each says
*current*, *changed since referenced* or *deliberately pinned* — distinguishably. A reader reaches
the current statement from any old reference without walking a chain by hand.

### G3 — Identifiers fitted to the kind
*Why now.* The owner singled keys out twice and opened D-015 `[O]`; a scheme chosen later would
re-number landed notes, which is impossible after landing (D-042).
*Recognised when.* Per kind the candidate gives a table: grammar (checkable offline by a regular
rule), who mints which part, whether a counter is present and the reason, the path an id expands to
or the lookup needed and why (S7), and what happens to the id on rename, on move between domains,
on burial. In S5 no two notes end with the same id and no landed text needs rewriting — or the
candidate states exactly what Lynkeus rewrites and when. The landed `D-NNN`, `OQ-NNN`, `CAD-FR-NN`
notes remain valid untouched.

### G4 — The requirement note and its neighbours
*Why now.* The owner asked for links to decisions and open questions and allowed reworking the
requirement entity `[O]`; CAD-FR-19 has waited without an answer since D-065 removed the anchor
relations it relied on `[R §4 read]`.
*Recognised when.* The candidate shows the S1 note in full (frontmatter and body) and states: what
makes a demand one note rather than two; where "how we would know" lives and that a note without it
is detectably incomplete; which relations are checked fields and which are prose only; what happens
to `external-feature-requirement` and its 34 landed requests; what distinguishes this note from a
`decision` and from a `standard` (U8); and who writes acceptance criteria — once.

### G5 — Glossary and ontology
*Why now.* The only glossary today is in a skippable, branch-scoped file (K3); `term` is declared
and empty, so the first note sets the precedent (K5).
*Recognised when.* On S3 the candidate shows: two entries for "account" that cannot be mistaken for
one; the mapping between them with its kind (same, narrower, broader, overlapping, disjoint) and
who asserted it; a forbidden synonym that a reviewer or a checker can catch in code; the rename and
the redefinition as two visibly different events; where the preferred term lives given that
`aliases` holds the handle and is Latin-only and the slug and H1 are frozen `[R §4 inference]`;
and which role is accountable. Relations between concepts come from a closed, small list the
candidate justifies.

### G6 — Evolution over time
*Why now.* Immutability is the heaviest accepted constraint `[R §1]`, the owner named its decision
as revisable (U5), and the answer decides whether a living glossary is affordable.
*Recognised when.* For S2, S3 and S4 the candidate counts files created, moved and edited and ids
minted, and shows the trace left (which sort of change: reword, change of meaning, rename, split,
merge, retirement). It states plainly which of its features work under D-064 as accepted and which
need an extension of mutation modes, bounded how, and what an option that keeps D-064 pays instead.
No hand-kept index or change table is needed to see the current state (D-020).

### G7 — The agents
*Why now.* Three agents write to a directory that is not defined (K1); on a lean machine the
requirement kind has no author (K12); the owner asked whether the TPM is replaced, generalised or
dropped while a product-manager capability stays `[O]`.
*Recognised when.* The candidate gives a table kind × author role × profile with no empty and no
doubled cell; names who holds product judgement and how the owner's answers reach the note
(count of relays); shows where the note-writing method is described once and that S6 works; names
who notices a contradiction between two notes and what that role may do under immutability (raise
a finding or a successor, not edit). A "writer" with no authority over content must not be the
answer: it is the worst-supported option in the research `[R §7; brief §3.5]`.

### G8 — What Lynkeus validates
*Why now.* Without it every other goal decays as `config` did (KP); the owner has said Lynkeus
will be adopted permanently and will mint counters `[O]`.
*Recognised when.* The candidate lists each rule with one of three marks — *declared today in
vault.v0 as used by kadmos*, *needs a capability not seen in kadmos's own specs* (typed edge
targets and `sections` exist in the language but are barely used `[R §1 read]`), *needs something
new* — and says what still holds on a machine where Lynkeus is not yet run. Truth of prose is never
on the list: validation proves structure and declared links only `[R §1 read]`.

### G9 — Migration
*Why now.* Bringing `config` and `tla-plus` in line with D-065 is a correction, not a choice
`[R §8]`; the rest must not strand the consumers listed in 1.3.
*Recognised when.* On S8 the candidate orders the steps, names for each step which files in
devbox-setup change (agents, skills, commands, `se_output.schema.json`, `tests/deploy`, Codex TOML
adapters, the Antigravity copy), and shows that after every step each consumer still finds its
glossary, invariants and requirement ids. It says what is done with artifacts already written by
earlier runs.

### G10 — What requirements serve
*Why now.* Lower: the owner wants the product-manager capability to cover strategy and metrics
`[O]`, but the research prices the broad reading at up to eight new kinds `[R §4]` and D-007
argues against adding them at once.
*Recognised when.* A requirement can name what it serves and the link resolves; metrics have one
stated owner (today claimed by the TPM, written by the expert `[R §2 read]`); the candidate adds
only the kinds it can show a case for and says what is left as prose.

## 4. Non-goals and protected conditions

**Binding kadmos decisions (a candidate keeps them or is disqualified, unless the row says open).**

| Rule | Protected content | Open? |
|---|---|---|
| D-042 | `note_id` never changes; a vacated path is never reused by another identity | no |
| D-043 / D-056 | one home directory per kind; every note has a declared kind | no |
| D-054 / D-064 | a landed body is immutable; change by successor; predecessor buried in the same change | only if the owner meant D-033 (U5); a candidate that extends it says so and bounds it |
| D-065 | wikilinks inside a vault; `kadmos://<authority>/<path>` across vaults and from frontmatter; `ariadne-kadmou[<kadmos-link>]` from code, no slug or relation word; no cross-vault term registry; a note does not link into code | no — the owner opened D-015 and D-033 only |
| D-020 / D-022 | no manual index, MoC, state snapshot or session log; current state is derived | no |
| D-061 | no tags | no |
| D-006 / D-013 | Latin aliases and identifiers; documents in English | no |
| D-007 | no general abstraction before 3–5 concrete cases | binding as a test: each new kind names its cases or states that it goes ahead of them by owner instruction |
| D-046 / D-057 | `buried` is terminal; no live note is unreachable | no |
| D-015 (identifier clause) | one timestamp primary key, typed handle in `aliases`, no letter sub-ids | **open** `[O]` |
| D-003 | no numeric directory prefixes | open only under the other reading of U5 |

**Other protected conditions.**
- kadmos ships declarations only. The design adds no validator, generator or script to kadmos; what
  must be executed is a stated demand on Lynkeus or a hook in devbox-setup.
- Changes to kadmos are made as kadmos's own decisions, standards and spec edits, not filed as
  feature requests `[O]`.
- Descendants extend and never redefine; landed notes in kadmos and in descendants stay valid
  without body edits.
- The consumers of `domain_model.md` (1.3) keep an input throughout migration.
- The lean profile keeps working without the agents it excludes; Codex and Antigravity deployments
  are not broken by a change made for Claude Code.
- The owner is not asked the same question twice, and is asked only what a session cannot find out.

**Out of scope.**
- Implementing anything; editing either repository.
- Designing Lynkeus, Pinax or ariadne-kadmou (only demands on them).
- The schemes of daidalos, apme, nomos (unreadable); a carrier for evidence and causal chains
  (OQ-001 is open and the owner asked not to design it `[R §4 read]`).
- Choosing a sentence notation by evidence of superiority: none was found; EARS, SHALL with
  scenarios, fit criteria and Given/When/Then combine without conflict `[R §3]`.
- Cleaning kadmos's own internal contradictions (D-040 against D-064, superseded decisions left in
  `decisions/`, stale standards) except where an option depends on one — then it says so.
- Borrowing FPF names: ideas may be taken under kadmos's own names with provenance noted; the
  vendored edition retired several popular terms `[R §3]`.

## 5. Tensions the planners must resolve, not hide

| # | Between | Why both sides are real |
|---|---|---|
| T1 | an identifier one can say and that shows kind or domain ↔ stability under rename and reclassification | any classification fact inside an id turns reclassification into a change of identity; kind and issuing vault are stable, domain and parent are not `[R §6 inference]`; yet a mute counter is what the owner finds insufficient `[O]` |
| T2 | an id that expands to a path ↔ D-042 permanent paths and dated directories | today's path holds year and month, which an id does not; burial moves the file; either the id carries those facts, the home layout changes for new kinds, or a lookup remains |
| T3 | coherent prose with woven links ↔ machine-checkable typed relations | relations are checkable only as frontmatter fields `[R §3]`; prose links are untyped by a recent decision; stating a relation twice invites disagreement (K10) |
| T4 | immutability ↔ a living glossary | each redefinition costs an id, a file and a burial (K16); in-place change was rejected three ways in D-064 `[R §1 read]`; the owner may have reopened it (U5) |
| T5 | atomic notes ↔ a readable whole | D-020 forbids hand-kept indexes and MoCs; a reader still needs an order of reading for a domain |
| T6 | fewer agents in the lean profile ↔ one clear author per kind | what an agent file carries does not deploy on lean; what a skill carries has no single accountable holder |
| T7 | item identity that survives successors ↔ D-065's reason for linking by path | the path was chosen *because* a handle that resolves silently hides drift; a reference to "the item" needs an equally loud signal |
| T8 | one home per kind (D-043) ↔ several domains | a domain cannot be a directory holding all kinds; it is a field, a level under each home, or another vault (U4) |
| T9 | D-007 (cases first) ↔ designing kinds now | the cases sit in unreadable descendants (U3) |
| T10 | counters minted densely ↔ catching invented ids | a guessed number in a dense space resolves to a real, wrong note; in a sparse space it fails loudly `[R §6 inference]` — relevant even when Lynkeus mints |
| T11 | talking to the owner directly ↔ an independent challenger | a subagent gives independence and relays questions; the main session talks directly and challenges itself |
| T12 | a curator of consistency ↔ immutability | the curator cannot correct a note; curation becomes audit plus successors `[R §7 inference]` |
| T13 | documents in English, Latin identifiers ↔ a domain whose words are Russian | the preferred term of a concept may not be English; `aliases` is occupied and Latin-only |

## 6. Comparison characteristics (used unchanged in review and acceptance)

A candidate is compared as a whole — its vault-form side, its agent side, its demands on Lynkeus
and its migration, taken together; a strength of one candidate is never combined with the cost of
another. C6 is a gate; the rest are graded *better / equal / worse* against the other candidates
with the observation that supports the grade.

| # | Characteristic | "Better" means | How it is observed |
|---|---|---|---|
| C1 | **Reading coherence** | a single note is understood on its own by a human and by a session; links sit on the naming words | the G1 checks (a)–(e) on the candidate's S1 and S3 example notes; count of parenthesised or list-only links in the examples |
| C2 | **Continuity of reference** | after change, every old reference still tells item, current statement and whether it changed | the candidate's walk through S2 and S4, per reference type (prose link, relation field, code anchor) |
| C3 | **Identifier fitness** | per kind: checkable grammar, minted not invented, counter only where argued, file reachable from the id, defined behaviour on rename / re-domain / burial, landed ids untouched | the G3 table; S5 and S7 |
| C4 | **Cost and trace of change** | fewer file operations and minted ids per small change; the sort of change is recorded; current state derivable | counts for S2, S3, S4; the trace shown |
| C5 | **Vocabulary power** | a word resolves to one meaning per domain; homonyms and mappings explicit; forbidden synonyms catchable; rename distinct from redefinition | S3 worked in full |
| C6 | **Conformance (gate)** | no accepted decision in section 4 is broken silently; each revision of D-015, D-064 or D-003 is named, bounded and argued, with the features that depend on it | list of revised decisions per candidate; a silent breach disqualifies |
| C7 | **Demand on Lynkeus** | fewer new capabilities; none that is both unverified and load-bearing; useful before Lynkeus is adopted | the G8 list with its three marks; what works without Lynkeus |
| C8 | **Economy** | fewer new kinds, fields, relations, agents and skills for the same goals; each new kind names its cases | counts; the cases named (D-007) |
| C9 | **Ownership and lean survival** | one author role per kind per profile; a named holder of product judgement; fewest relays between owner and landed note; a named owner of consistency | the G7 table; S6 |
| C10 | **Migration safety and cost** | every consumer keeps its input at every step; fewer files touched; steps can be stopped between | the G9 step list on S8 |
| C11 | **Assumption load** | fewer claims resting on things nobody could verify here (Lynkeus, descendants, Obsidian resolution, model behaviour), each with the test that would settle it | the candidate's own list of inferences, checked against section 1.5 |
| C12 | **Coherence of the whole** | the parts need each other's actual properties and no part assumes a property another part gave up | reviewer traces three dependencies across the A-side / B-side / Lynkeus boundary |
| C13 | **Running cost** | fewer sessions and fewer notes loaded to do S1 and to answer the G1(d) question | counts stated by the candidate |

## 7. Assignment to the planning agents (GOALS.7)

**Result sought and its use.** Whole candidate designs from which reviewers and an acceptance
agent will pick three for the owner. The owner will *choose*, not implement, so each candidate must
let him see what he gets, what it costs and what it obliges him to decide.

**A candidate is whole when it contains:**
1. its answer to the first unsupported dependency (1.5) — what a reference refers to — stated
   before anything else, and its answer to U4 (carrier of a domain) and U8 (requirement note
   against decision and standard);
2. the vault-form side: kinds with homes, fields and relations, identifier and path rules per kind,
   lifecycle, the prose-link rule; which kadmos files would change;
3. the agent side: roles, skills, commands; the kind × author × profile table; what happens to
   `technical_product_manager`, `domain_expert`, `domain_modeller` and to their consumers;
4. the list of what Lynkeus must check and mint, marked as in G8;
5. the migration order (G9);
6. all eight reference scenarios worked, with real-looking notes (frontmatter and body with woven
   links), an id and the path it leads to, a supersession and the cross-domain homonym;
7. a row per characteristic C1–C13 with the observation behind it, and per goal G1–G10 whether it
   is reached, partly reached or traded away, and for which tension;
8. the decisions it revises (C6), and for U5 what it does under each reading;
9. its own inferences and unverified premises, marked.

**Conditions.** The protected conditions of section 4. The method the brief sets for planning
(PSDA, B.5.2, C.40, C.32, C.39, C.38; synergy between options). Marks for fact, research finding
and inference as in this file. Plain English about kadmos and the agents.

**Authority.** You may: read both repositories, the research report and notes, and the vendored
FPF; propose revisions of D-015 and, argued and bounded, of D-064 or D-003; propose new or
reworked kinds including `term` and `external-feature-requirement`; propose replacing, merging or
dropping agents, provided a holder of product judgement remains. You may not: edit anything but
your own output file; commit; install or run make targets; treat any other accepted decision as
open; decide an owner point of section 8 (use its default and say so); change the goals or the
characteristics — if you think one is wrong, say so in a separate marked paragraph and still
report against it; rank your own candidates for acceptance (that judgement belongs to the
reviewers; the author cannot supply independence from his own work).

**Means actually available.** The files listed in the brief §4. No Lynkeus source, no descendant
vault, no Obsidian to test in, no network beyond GitHub and web search, no memory between agents:
the only state that survives is the files in `research_notes/Kadmos spec design/`. Where a means
is missing, return the exact claim it leaves unsupported instead of assuming it.

**Completion.** Your contribution is complete when every item 1–9 is present for each candidate
you return, every scenario is worked rather than described, and the A.7 review has been run on
your text. It is not complete because a file was written. If an item cannot be done, return the
candidate with that item named as unmet and the reason — do not redefine the item.

**Return.** One file in this directory under the name the orchestrator gives you; in your final
message: the path, each candidate in three lines (what it is, its chief advantage, its chief
cost), which tensions it resolves in which direction, what is tentative, what you could not do.

## 8. Open points only the owner can settle

| # | Point | Why it matters | Default until he answers |
|---|---|---|---|
| O1 | Did he reopen D-033 (mutation) or D-003 (numeric directory prefixes) alongside D-015? | decides whether a mutable glossary may be proposed at all (T4) | both readings live; every candidate says what it does under each (brief §3.3) |
| O2 | Should code anchors and coverage fields follow the item or stay on the revision they were written against? | this is the first unsupported dependency seen from the reader's side (G2, T7) | each candidate answers it and shows S4; none assumes the owner's preference |
| O3 | Is a domain a value inside one vault, a level under each kind's home, or its own vault? | glossary, ids and paths all depend on it (U4, T8) | several domains inside one vault must work; across vaults the linking note of D-065 item 7 |
| O4 | May kinds be designed ahead of the D-007 cases by his instruction, or must the descendant vaults be read first? | every new kind's justification (U3, T9) | design proceeds; each kind names the cases it expects and is marked unverified; reading the descendants is recommended before any implementation |
| O5 | Does linking by path (D-065) stay, given ids that expand to paths? | T7; whether an id may ever be a link target | D-065 stays binding |
| O6 | How far does the product-manager capability reach — are strategy and metrics new note kinds? | G10, economy (C8) | minimal: a place to state what a requirement serves and one owner for metrics; no further kinds without cases |
| O7 | Who talks to him during requirements work — the main session or a subagent through relayed questions? | G7, T11 | open; each candidate states its choice and the number of relays |
| O8 | What will Lynkeus be able to mint and check, and when? | G8, C7; the whole of U2 | counters, grammar and uniqueness can be asked of it `[O]`; anything beyond is listed as a demand |
| O9 | May `external-feature-requirement` be reworked into a general requirement kind? | G4; 34 landed requests | allowed if every landed request stays valid without a body edit |
| O10 | Do Latin-only identifiers and English-only documents hold for a domain whose words are Russian? | G5, T13 | they hold; candidates flag where this hurts |
| O11 | Do lean machines write specification notes at all? | G7, K12 | yes — S6 must work |
| O12 | Are Codex and Antigravity in the first step or followers? | G9 | followers that must not break |

## 9. A.7 review of this file

1. **Acting subject.** Every action is given to something that can act: the owner, a session
   holding a role, Lynkeus, Obsidian. Repaired: section 1 first read "kadmos validates" and
   "the agent writes"; kadmos and agent files are descriptions (1.1), and the full/lean difference
   is a difference in which descriptions are deployed, not in who exists.
2. **Distinctions named only where used.** Role against session is used for the lean profile
   (K12, G7) and nowhere else forced. Skill (description of a method) against the work of writing
   a note is used for G7 and T6.
3. **Description boundary.** P, A and B are three descriptions with different subjects (a product;
   the form of notes; roles and methods). "Ontology" is used only for concepts of a product's
   domain, never for kadmos's set of kinds `[R §1 notes the two senses]`.
4. **Method and work.** The planning method is cited, not restated; "migration" in G9 is a planned
   order, not performed work; scenarios S1–S8 are test situations, not a design.
5. **Episteme and carrier.** Note, statement, item, concept, term, identifier and path are kept
   apart by the table in section 0. Repaired: G2 first said "one note across its successors" —
   a note has no successors of itself; an *item* is stated by successive notes. G5 first said
   "a term's meaning per domain" — a term designates; the *concept* has the meaning. G3 keeps
   identifier and path separate so that "expands to" stays a relation between two things.
6. **Grouping.** "The agents" is never an actor; section 1.3 names which sessions write and which
   read.

Goal, requirement on the design, check and characteristic are kept in separate sections (3, 4, per
goal "recognised when", 6). No metric is claimed: the counts in C4, C8, C13 are observations on a
candidate's worked scenarios, not measurements of a running system.

**Tentative in this file.** The choice of the first unsupported dependency (an argument, 1.5);
the mechanisms marked `[I]` in 2.1, above all K3, K9 and K14; the priority of G9 as *must* and G10
as *should*; the reading of U5. **Not done.** Lynkeus, the descendant vaults and real pipeline
artifacts were not read; B.5.WN was taken from the brief's reading, not re-read; the research notes
were consulted only through the report.

# FPF patterns applicable to a note-based specification, glossary and ontology system (kadmos)

Kind: research finding; every `### Inferences` block is the researcher's proposal for kadmos, not a decision and not FPF text. It answers "which patterns of the vendored FPF edition bear on a note-based specification, glossary and ontology, and where they are in the spec" for whoever checks a claim about FPF or designs the note kinds. Spec text is not quoted here: a finding gives the pattern id and the line, and the wording is read at that line. Shortened; the fuller text with the quotations is `git show 6800482:"research_notes/Спецификация и онтология в Kadmos/fpf_patterns.md"`.

Source convention. All citations are to the vendored FPF Core spec unless stated otherwise:
`roles/devbox/files/dot_ai/skills/fpf-thinking/references/FPF-Spec.md` (142,713 lines; abbreviated **Spec**). A citation has the form `Spec §<pattern-id>:<slot> (L<approx. line>)`. Pattern ids and titles are copied verbatim from the `##` headings of this vendored edition. Other files are cited by path relative to `roles/devbox/files/dot_ai/skills/fpf-thinking/`.

**Edition warning (affects every question).** The vendored edition has been heavily reworked relative to older public FPF texts. Several notions the brief asks about by their older names have been *retired or renamed* in this edition: `U.BoundedContext` (retired — see Q1), `U.RoleAssignment`/`U.Role` (now `U.SystemRoleAssignment` and "system-role kind", A.2/A.2.1), `U.Service`/service clause (now `U.PromiseContent`, A.2.3), two-part `SenseCell(Context, LocalSense)` (now three-part `SchemeSenseCell`, F.17). The notes use the vendored names and flag the older ones.

## Q1. Bounded contexts and meaning: context-local meaning, senses, Bridges, congruence and loss, Part F (Unification Suite), homonyms and synonyms

### Cited Findings

**A.1.1 — Bounded Model-Use Structure: Applicability, Use and Expression Coherence (DDD Bounded Context)** (Spec L3144–3636)
- DDD mapping table (Spec §A.1.1:4.6, L3439–3449).

**E.10.D1 — Recovering What "Context" Means in Use** (Spec L109038–109214)

**F.0.1 — Source-Local Meaning Recovery** (Spec L126541–126791)
- Invariants (§F.0.1:4.6, L126619–126626).
- Checklist ids SCR-F01…F08 and RSCR-F01…F05 (§F.0.1:7, L126725–126740).

**F.2 — Source-Local Term Harvesting & Normalisation** (Spec L127869–128079)
- Vocabulary (§F.2:5, L127914–127922): exact source basis, attested phrase, LocalExpression, Local Normal Form (LNF), additional labels (Tech / Plain), LocalSenseClaim, source-local lexical note, homonymy signal.
- Guard-rails (§F.2:7, L127946–127953).
- Worked note format example (§F.2:8, L127959–127964).

**F.3 — Source-Local Sense Clustering** (Spec L128080–128338)
- Invariants (§F.3:8, L128185–128192).
- Optional **Local-Sense Card** fields (§F.3:11, L128220–128230).

**F.7 — Display Source-Local Comparisons in a Concept-Set Table** (Spec L129375–129616)
- Invariants (§F.7:8, L129469–129477).

**F.8 — Mint-or-Reuse Decision for a Name** (Spec L129617–130076)
- Invariants (§F.8:5, L129871–129878).

**F.9 — Relate Local Meanings across Contexts (Alignment and Bridge)** (Spec L130077–130714); **F.9.1 — Bridge Stance Note — Clarify a Bounded Use** (L130715)
- Vocabulary (§F.9:5, L130225–130238).
- Bridge kinds (§F.9:6, L130246–130261). Same-family: **Equivalence** (symmetric), **Narrower-than**, **Broader-than** (asymmetric), **Partial-overlap** (symmetric), **Disjoint** (symmetric). Cross-family: **Design-spec-to-run-occurrence**, **Measurement-evidence-for**, **Policy-constraint-on**, **Viewpoint-correspondence**.
- Invariants (§F.9:10, L130335–130349).

**A.6.9 — Cross-Context Sameness Disambiguation (RPR-XCTX)** (Spec L25539) and lexical rule **L-BRIDGE** (Spec §E.10:9.1, ~L107010) — both route to F.9.

**C.3.3 — KindBridge and CL^k — Correspondence between Distinct Kinds** (Spec L58313) — a bridge counterpart for kinds (types) rather than word senses; see Q3.

**F.17 — Make a Settled Naming Decision Recoverable for Reuse (Unified Term Sheet)** (Spec L133228–134391)
- When to create a row (§F.17:6, L133410–133418).
- Row schema (§F.17:7, L133424–133444): `UTSRowId`; `Unification thread`; `Block` (optional); `Governed value` / `EntityOfConcern`; `NameCardRef`; `Governed value kind`; `Defining or constraining pattern`; `Reference scheme`; `Unified Tech name`; `Unified Plain name` (when needed); `SenseCellRefs` (one or more); `BridgeRefs` (only for an actual cross-local relation); `Row rationale`; `Admissible use`; `Not this use`; `Row edition id`; `EpistemeEditionRelationRef`; `Currentness condition` ("Claim stating what reopens review"); `Notes`.
- Static rules UTS-SCR-01…13 (§F.17:10, L133492–133504).
- Regression rules UTS-RSCR-01…06 (§F.17:11, L133514–133519).

**F.18 — Local-First Unification Naming Protocol** (Spec L134392–135361)
- **NameCard** expanded fields (§F.18:4.2, L134479–134500).
- Decision rule for synonym vs homonym (§F.18:4.1 and :9, L134474, L135304).

**F.14 — Anti-Explosion Control for System-Role and Status Name Families** (Spec L132087) and **F.15 — Static and Regression Conformance Harness for Naming and Semantic Unification** (L132427) — gates applied before minting any card/cell/row (F.17:4 step 2, L133294); not read in detail.

### Inferences
- Mapping to kadmos: a **glossary note = F.2 "source-local lexical note"**, one per (domain vocabulary, expression, sense). Minimum front-matter borrowed from F.2/F.3/F.17: `scheme` (which domain vocabulary + its edition/version), `expression` (LNF), `sense` (one-sentence LocalSenseClaim), `basis` (link to the source passage / expert statement / decision note), optional `tech_label`/`plain_label`, `counterexample` ("what this term does *not* cover here"), `aliases`, `not_this_use`, `reopen_when`.
- "Domain" in a multi-domain project should be modelled as a *reference scheme* (a named, versioned vocabulary the note is read under), not as a folder that "contains" systems, teams and documents — that container reading is exactly what A.1.1 retired.
- **Synonyms within a domain**: same scheme + same sense ⇒ one glossary note with one preferred label and listed aliases (F.13 `aliases`), no bridge. **Homonyms across domains** (or two senses within one domain): separate glossary notes, each recording a "homonymy signal"; a *bridge note* is written only when some requirement/decision actually needs to move between the two, and it records kind (equivalent / narrower / broader / overlap / disjoint), direction, known loss, and — separately — the use it is approved for.
- A project "ubiquitous language" table = F.7 Concept-Set table *as a view generated from notes*; it must not be the place where equivalence is asserted.
- F.17's UTS row is the upgrade path for the few terms that become cross-domain/public; most terms should stay local notes (F.14/F.8 "lightest sufficient result").
- The CL scale (0–3) is too heavy and, in this edition, explicitly demoted to "optional shorthand"; borrow only the *named bridge kinds + loss note*.

### Gaps
- The vendored edition does not give a single definitional table of CL0–CL3 inside F.9; I found only its uses (L53495, L130237, L130275). The exact per-level wording was not located (older FPF editions defined CL0–CL3 in B.3/F.9; not verified here).
- F.1, F.0.2, F.14, F.15, F.16 were located but not read in full.
- No web check against upstream (github.com/ailev/FPF) was performed; ids are from the vendored snapshot only.

## Q2. Lexical discipline: registers (Tech/Plain), lexical firewall, overloaded words, strict distinction (A.7), deprecation/aliases, lexical debt

### Cited Findings

**E.10 — Unified Lexical Rules for FPF** (Spec L105582–107346; sub-patterns E.10.LRN, E.10.INT, E.10.DEV, E.10.MOVE, E.10.ARCH, E.10.ROLE, E.10.P, E.10.D1, E.10.D2)
- **Overloaded-word recovery rows (LEX L-rules, normative)** — §E.10:9.1 (L106983 ff.).
- LEX acceptance tests (§E.10:9.3, ≈L107040–107075).
- Checklist (§E.10:14, L107235–107243).

**E.10.ROLE — Recover What "Role" Means in This Claim** (L108807): "Bare *role* has no default Tech reading" (E.10:9.4, ≈L107100).

**E.10.D2 — EntityOfConcern, Description Episteme, and Specification-Use Discipline** (Spec L109215–109632)

**A.7 — Distinction: Repair Conflations of FPF Objects (Clarity Lattice)** (Spec L26512–26877) — the pattern the brief calls "strict distinction".
- Orthogonal characteristics (§A.7:5.1, L26570–26576).
- Checklist CC-A7.1…CC-A7.10 (L26732–26741).

**E.5 — Four Guard‑Rails of FPF** (L102488) and **E.5.1 — DevOps Lexical Firewall** (L102582)

**F.13 — Lexical Continuity & Deprecation** (Spec L131779–132086)
- Five relations (§F.13:6.1, L131849–131867): `renames`, `aliases`, `splits`, `merges`, `retires`.
- Invariants (§F.13:7, L131875–131881).

**F.19 — Ontology-First Plain Technical Rewriting** (Spec L135362; signs for use §F.19:0, L135381–135394).

**A.6.P family (precision restoration)** — exists as a family of wording-repair patterns for specific overloads: A.6.F "Function and Functional Precision Restoration (RPR-FUNCTION)" (L23458), A.6.M "Module and Interface Claim Repair" (L23877), A.6.RSIR (relation/signature/interface/role/slot, L22586), A.15.6 "Recover What Project, Process, or Case Wording Refers To" (L32347), C.16.Q "Quality-Term Precision Restoration" (L62607), A.19.SPR "Repair State and Status Wording" (L36912), C.2.P (episteme/publication/source wording, L54568). Not read in detail.

### Inferences
- For kadmos: a short **"overloaded words" guard list** per project (process/function/service/role/context/owner/status/capability/task) where the rule is not "forbidden" but "the note must say which of {way of doing, description of it, actual occurrence, promise, ability, acting system} it means". This is the cheapest high-value borrowing from E.10/A.7.
- Glossary note front-matter: `label` (Tech, used in writing), `plain` (display-only twin), `aliases` (read-only), `status` + `continuity: renames|aliases|splits|merges|retires -> [[note]]`, `epoch` note. Never edit a term's sense in place: if the *sense* changed, create a new note and link with split/merge/supersede; if only the *wording* changed, rename and keep the old label as alias (F.13 "Truth over comfort", "Non-retroactivity").
- "Specification" in kadmos should be treated per E.10.D2 as a *use* of description notes that have checkable claims and a named check — i.e. a requirement note is "spec-grade" only when it carries an acceptance/verification link; otherwise it is a description.
- The lexical firewall (E.5.1) argues for keeping tool/file-format mechanics (Obsidian syntax, lint scripts) out of the *definition* of note kinds: define kinds conceptually, put the tooling in a separate convention note.
- "Didactic vs normative terms": FPF's concrete device is the Tech/Plain twin plus per-pattern `Normativity` header and `(informative)`/`(normative)` slot markers (seen in E.8 header block L103355 and in slot titles such as "E.10:10 - Optional detailed lexical checks *(informative)*"). A note-level `normativity: normative|informative` field is a reasonable borrowing.

### Gaps
- "Lexical debt": 0 occurrences in Spec (grep). The nearest notions are F.13 deprecation, F.14 anti-explosion, and B.3.4 "epistemic debt" (which concerns evidence, not vocabulary).
- "Lexical firewall" in FPF is specifically the *DevOps* Lexical Firewall (keeping tool/implementation jargon out of Core), not a general firewall between domain vocabularies — the latter job is done by F.9 bridges.
- E.10:0 (the ~760-line "Use this when" cue surface, L105592–106354) and E.10:8 LEX.Morph (suffix/casing rules) were not read in full.

## Q3. Kinds, typing and ontology structure: `U.Kind`, subkinds, holons/systems vs episteme, roles, mereology, characteristics (CHR), well-formed relations; reusable upper-level categories

### Cited Findings

**A.1 — Recognize a Whole with Parts (U.Holon and Admitted Holon Kinds)** (Spec L2559–2941)
- Admitted hierarchy (§A.1:4, L2647–2652).

**C.2.1 — `U.Episteme`: Constitution, Empirical Grounding, and Edition Relations** (Spec L53574–54567)

**C.3 — Kinds, Intent and Extent, and Typed Reasoning** (L57730); **C.3.1 — Kind Identity and Subkind Relations (U.Kind and U.SubkindOf)** (L57909); **C.3.2 — Kind Intent, Membership Judgment, and Extension** (L58071); **C.3.3 — KindBridge and CL^k** (L58313); **C.3.4 — KindUseAdaptationDeclaration** (L58517); **C.3.5 — KindAT — Intentional Abstraction Facet for Kinds (K0…K3)** (L58736)
- C.3.2 objects (L58117–58124).

**A.2 — System-Role Kinds and Assignments** (L4631); **A.2.1 — U.SystemRoleAssignment - Contextual System-Role Assignment** (L5070); **A.2.5** (assignment state, L6657); **A.2.7 — SystemRoleKindRelationStructure - Relations among System-Role Kinds** (L7992); **F.4 — SystemRoleKindDescription** (L128339); **F.6** (assignment/work attribution check, L128986); **A.13 — The Agential Role & Agency Spectrum** (L29333); **A.15 — System-Role–Method–Work Alignment** (L29927)

**A.3 — Transformer Quartet: Distinguish Work, Performer, Method and Method Description** (L9602); **A.3.1 U.Method** (L9818); **A.3.2 U.MethodDescription** (L11941); **A.15.1 `U.Work`: Dated Performed Work Occurrence** (L30321); **A.15.2 `U.WorkPlan`** (L30966); **A.2.2 — System Capability** (L5434); **F.11 — Distinguish Method, MethodDescription, Work and Outputs** (L131249)

**A.14 — Mereology: Components, Portions, Aspects & Phases** (Spec L29543–29926); **C.13 — Constructional Mereology (Compose‑CAL)** (L61089); **B.1** holon aggregation (L42726)

**A.17 — Canonical "Characteristic" (A.CHR-NORM): Name What Is Measured** (L35912); **A.18 — CSLC in Kernel (Characteristic ⟷ Scale ⟷ Level ⟷ Coordinate)** (L36052); **A.19 — CharacteristicSpace** (L36221); **C.16 — Measurement & Metrics Characterization (MM‑CHR)** (L61358); **C.25 — Q-Bundle** (quality claims, L68326)

**Well-formed relations: A.6.5 — Relation-Declaration Slot Discipline - SlotKind, ValueKind, RefKind** (L24288); **A.6.REL — Relation Obtaining and Individuation** (L16496); **A.6.RCD — Relation Claim Derivation and Relation-Kind Admission** (L22188); **A.6.P — Relational Precision Restoration** (L20957); **A.6.0 — U.Signature** (L16925)
- Checklist §A.6.5:7 (L24570–24581).

**A.11 — Ontological Parsimony** (Spec L28572–28734) and **E.24 — U.Ontic and Ontic Introduction Discipline** (L124430), **E.24.CD — Ontic Candidate Detection and First-Use Disposition** (L125223), **E.24.UK — U-kind Admission and Ontic Settlement** (L125991), **A.8 — Universal Core Principle: Test a U-Kind Across Domains** (L27513)
- Four gates before adding a kind/relation (§A.11:2, L28629–28632).

**A.22 — Structure and Structural Views** (L41835): a selected `U.Structure` is not a holon (CC-A1-12, L2873). Not read in detail.

### Inferences
- Minimal upper-level categories reusable for a kadmos domain ontology (labels simplified; ids in brackets show origin): **System** (anything that can act: person, team, service, device) [A.1]; **Description/Claim note** (anything that states something and cannot act: requirement, model, policy, spec) [C.2.1]; **Way of doing** vs **its description** vs **actual occurrence** [A.3, F.11]; **Role-kind** + **Assignment** (who holds the role, when) [A.2, A.2.1]; **Capability** (ability under conditions) [A.2.2]; **Promise** (consumer-facing outcome + acceptance) and **Commitment** (who owes what) [A.2.3, A.2.8]; **Kind** with **subkind-of** [C.3.1]; **Characteristic + Scale** for any measured or enumerated attribute [A.17, A.18]; **Scope** (where a claim holds) [A.2.6].
- Relation types FPF treats as distinct and well-founded, suitable as the *closed link vocabulary* of ontology notes: `subkind-of` (criterion entailment), five part-of relations (`component-of`, `constituent-of`, `portion-of`, `aspect-of`, `phase-of`), collection membership (per-collection rule, not generic `member-of`), role assignment (system ↔ role-kind, with interval), `describes` (description ↔ entity of concern), evidence-use (description ↔ claim), bridge (sense ↔ sense), edition/continuation (description ↔ later description). FPF warns specifically against mixing `subkind-of` with part-whole and against a single generic `member-of`.
- An **ontology (kind) note** should carry: candidate domain ("kind of what?"), membership criterion in one sentence, nearest excluded case (A.11 Boundary gate / C.3.1), parent kinds (with whether inclusion is by criterion or by enumeration), and "why it exists" (which decision/requirement needs the distinction — A.11 action-facing gate, E.24 "question the ontology must let someone answer").
- Classification results should be three-valued (`true/false/unknown`) and separate from the kind definition — useful for "is X an instance of Y?" open questions.
- An attribute with an enumerated value set should be written as characteristic + scale type (nominal/ordinal/…) + allowed values; do not average ordinal values.

### Gaps
- C.3.5 KindAT (K0…K3) and C.3.3 KindBridge/CL^k were located but not read; exact level definitions not captured.
- A.6.RCD's criteria for admitting a *new relation kind* were not read; only its existence and A.11's reference to it (CC-A11-3) are confirmed.
- FPF gives no ready-made "domain ontology template" (no OWL/SKOS mapping section was looked for or found in the passages read).

## Q4. Requirements/specification-like notions: requirement, specification, method vs description vs work, promise/commitment, deontics, acceptance/evidence, design-time vs run-time, F–G–R, assurance, evidence graph, problem framing, characterisation → indicators → acceptance

### Cited Findings

**A.6.B — Boundary Norm Square (Laws / Admissibility / Deontics / Work‑Effects)** (Spec L15172–16058); **A.6 — Signature Stack: Classify and Place Boundary Claims** (L14252); **A.6.C — Contract Unpacking for Boundaries** (L16059)
- The square (§A.6.B:4.2, L15253–15258).

**A.2.8 — `U.Commitment` — Individual Duties to Act or Refrain** (L8504); **A.2.8.PER — Granted Permission, Exercise, and Non-Prohibition** (L8843); **A.2.9 — `U.SpeechAct`** (L9181)

**A.2.3 — `U.PromiseContent` — Promised Outcomes and Acceptance Criteria** (Spec L5797–6348); **F.12 — Evaluate Promise Fulfilment from Work Evidence (Service Acceptance)** (L131492)
- Schema fields (L5887–5898): `content`, `promisedOutcomeSpecRef`, `effectiveReferenceScheme`, `providerSystemRoleKindRef`, `consumerSystemRoleKindRef?`, `claimScope`, `accessSpec?`, `acceptanceSpec`, `unitOfDelivery?`.
- Recommended (informative) `AcceptanceSpec` mini-schema (§A.2.3:4.1.3, L5981–5996): `targetOutcomeSpecRef?`, `criterionRefs`, `evaluationMethodRef`, `evaluationMethodDescriptionRef?`, `verdictScaleDescriptionRef`, `GammaTimePolicyRef?`.
- F.12 evaluation content (§F.12:4, L131538–131545).

**F.10 — Apply and Interpret Evidence, Standard and Requirement Statuses** (Spec L130926–131248)
- Three status families (§F.10:4.1, L130985–130987).
- `StatusUseRelation` fields (L131004–131018).
- Checklist highlights (§F.10:7, L131182–131195).

**A.11.OP — Decision-Relevant Least Action and Operational Parsimony: Test a Proposed Requirement** (Spec L28735–29004)
- Three admission branches: **Decision-changing result**, **Selected realization**, **Assurance or recoverability preservation** (L28822–28824).

**C.39.RQ — Construct Situated Method Requirements** (L89382, L89395). Scoped to requirements on *methods/ways of working*, not product requirements.

**A.4 — Compare a System's Intended Design with Its Operating Conditions** (Spec L14087) — the design-time/run-time split in this edition
- Account-claim force table (§A.4:4, L14122–14126).

**F–G–R: C.2.2 — Reliability R in the F–G–R triad** (L55110); **C.2.3 — Formality of an Episteme** (L55695); **A.2.6 — Unified Scope Mechanism (USM)** (L7017)

**B.3 — Is This Claim Supported for This Use? — Trust and Assurance Calculus** (L46869); **B.3.3 — Assurance Subtypes & Levels** (L47224); **B.3.5** (CT2R-LOG, L47480)
- Subtypes (§B.3.3:3.1, L47252–47254).

**A.10 — Evidence Graph Referring: Claim-Bound Evidence and Provenance Graph** (L27811); **A.2.4 — Episteme Evidence-Use and Status-Use Relations** (L6349); **G.6 — Evidence Graph and Provenance Ledger** (L139342); **A.21 — Gate Decisions from Independent Check Results** (L41535)
- Checklist §A.10:6 (L28148–28157).

**Problem framing: C.22.2 — ProblemCard** (L66845); **C.22.PFR — Problematic-For Relation** (L66451); **B.5.2.0 — `U.AbductivePrompt`** (L52333); **A.16.1 — `PreArticulationCuePack`** (L35506); **E.18.1 — P2W Problem-to-Work Carry-Through** (L118890); practical card **PROBLEM-SHAPING** (L≈810)

### Inferences
- **Atomic requirement note model** (borrowing A.6.B + A.2.8 + A.2.3 + F.10 + A.2.6):
  - `job`: one of `definition/invariant (L)`, `admission rule/gate (A)`, `obligation (D)`, `finding/evidence (E)` — one job per note; split mixed statements and link the pieces. kadmos's existing "invariant" note kind maps to L; "requirement" maps to D (and sometimes A); test results/verification records map to E.
  - for D-notes: `modality` ∈ {MUST, MUST_NOT, SHOULD, SHOULD_NOT}; `bearer` = the system (component/team/role-holder) that owes it — not a role label or a document; `referent` = the outcome/behaviour/promise; MAY/optional is *not* a requirement (it is a permission or an admission rule).
  - `scope`: where the claim holds (domain, product slice, version range) as a set-like statement, not a level.
  - `acceptance`: criterion + how it is evaluated + verdict scale (pass/fail, pass/partial/fail, inconclusive) + evaluation window.
  - `status`: not a bare mutable field. Per F.10 a status is an assertion about the clause (applicable / satisfied / violated / waived / pending evaluation) with scope, window and source. In a vault this suggests *verification notes* (E-job) that link to the requirement and carry date + evidence, with the requirement's displayed status being derived.
  - `rationale`/`serves`: link to the decision or need that makes it mandatory (A.11.OP: a requirement must reach a named decision, realise a selected result, or preserve a named assurance — "the requirement's own route state is not its receiver").
- **Verification links** should carry *what claim, for what use* (B.3/A.10); a bare `verified_by` link is explicitly called insufficient (CC-B3.3.1). Distinguish "follows from the spec" (verification) from "works in real conditions" (validation), and both from "terms actually match" (concept-bridge).
- **Design vs run**: tag each note as about the designed thing/intended behaviour or about an observed occurrence; never let a design note serve as evidence that something happened (A.7, A.4, F.10 CC-F10-10).
- F–G–R in this edition is deliberately *de-scaled*: borrow the three questions (how explicit/formal is the statement; over what scope does it hold; how well is it supported for this use) as free-text or small local enums, not FPF-wide numeric levels.

### Gaps
- No `U.Requirement` kind exists in the vendored Spec (requirement is treated as clause/claim + status family + commitment). A grep for `U.Requirement` in the Spec returns 0 occurrences; "one statement per card" and "time-slice" also return 0 occurrences as phrases.
- The older-edition numeric ladders (F0–F9 formality, G levels, assurance levels L0–L2, CL0–CL3 definitions) are either explicitly absent (F, G) or not found in the passages read (assurance levels, CL table). Reports that cite those ladders would be citing a different FPF edition.
- A.19.CHR / A.19.UINDM / G.4 bodies (the "characterisation → indicators → acceptance" chain) and A.21 gates were not read; only titles and positions are confirmed.
- A.6.C (Contract Unpacking) body not read.

## Q5. Evolution over time: editions, DRR, change classes, evolution loop, evidence decay/epistemic debt, deprecation, lifecycle states, temporal scope, supersede-not-edit

### Cited Findings

**C.2.1 — edition relations** (Spec L53574 ff.)

**E.15 — Pattern Change, Edition Continuity, and Impact Analysis** (Spec L113166–113418)
- Delta classes (§E.15:4.3, L113241–113244).
- Affected reach (§E.15:4.2, L113229–113231).

**E.9 — Design-Rationale Record (DRR) for FPF Content Decisions** (Spec L104752–105117); **E.9.DA** (DRR adequacy, L105118)
- Minimum kernel (§E.9:4, L104839–104842).

**A.10.1 — Revalidate Affected Uses When a Relied-on Source Changes** (Spec L28225)
- Nine-step move (§A.10.1:4.1, L28296–28305).

**C.11.DBR — Reconsider a Decision When Its Relied-on Basis Changes** (L60369; §C.11.DBR:7, L60509–60511). Also **B.5.RR — Revise Reasoning After a Premise or Question Changes** (L50539).

**B.3.4 — Can Earlier Evidence Still Support This Use? — Evidence Decay and Epistemic Debt** (Spec L47336–47479); **G.11 — Decide Whether and How to Refresh SoTA Packs… (Telemetry and Decay)** (L141555)

**B.5.1 — Coordinate Development States: Explore → Shape → Evidence → Operate** (Spec L51951–52017)
- States (§B.5.1:3, L51975–51978).

**A.16 — Language-State Moves** (L34969); **A.16.0 — Keep an Episteme's Language-State and Publication History Recoverable** (L35206); **A.16.1 — `PreArticulationCuePack`: Preserve an Early Cue Before Choosing Its Use** (L35506); **A.16.2 — Reopen, SketchBackoff, Respecify, or Retire a Language-State Publication** (L35726)
- Move family (§A.16.2:4.1, L35760–35763).

**B.4 — Coordinate Repeated Adaptation (Canonical Evolution Loop)** (Spec L47895)
- Continuity question per subject kind (§B.4:4.1, L47939–47943).

**Temporal scope:** **B.1.4 — Specify Order-Sensitive or Temporal Aggregation (Γ_ctx, Γ_time)** (L43718); **C.27 — Temporal Claim Adequacy** (L70479); **C.27.TA — Temporal Aspect: Time Windows, Rhythm, Cadence, and Currentness** (L70955); `GammaTimePolicyRef` in acceptance specs (A.2.3, L5989); `PhaseOf` (A.14); `StatusWindow` (F.10); `AssignmentInterval` (A.1.1:4.4, L3395). Work as the dated occurrence: A.7:5.3 (L26595).

**Term/sense evolution:** F.13 (five continuity relations — see Q2); F.17 UTS-RSCR-01 (L133514: the old coordinate is kept while cited and the old address is not reused); F.17 row field `Currentness condition` and NameCard `RefreshCondition`; F.0.1 RSCR-F01 (L126736); F.0.1:4.4 (L126603–126605).

### Inferences
- **Supersede rule for kadmos**: a note's identity = what it claims + what it is about + which vocabulary it is read under. Editing typos/wording/examples in place is fine (Δ-0/Δ-1). Tightening without intended meaning change (Δ-2) needs a stated continuity claim and a check of dependants. A change of obligation, scope, criterion, referent, or term sense (Δ-3) ⇒ new note + `supersedes`/`superseded_by` link + decision note; the old note stays readable with a `retired`/`superseded` marker and epoch note. This matches both C.2.1 and F.13 "Non-retroactivity". The in-place Δ-0/Δ-1 edits collide with kadmos D-054, which requires a successor for every change of a landed body (`../../reports/Specification and ontology in Kadmos.md § 3` "What FPF gives — with a warning about the edition").
- Record on each change a `delta` class (editorial / re-expression / clarification / semantic) judged by *effect*, not by diff size.
- **Impact analysis via backlinks**: backlinks are candidate dependants only; each must be classified `depends / mentions only / unresolved` (E.15). Agents should not auto-flag every backlink as stale ("reopen only affected", B.3.4, A.10.1).
- **Lifecycle field**: `state: exploration | shaping | evidence | operation` on requirement/term/ontology notes is a directly borrowable four-value status that is independent of verification status (B.5.1: "do not prescribe an assurance ladder"). The A.16.2 moves give the reverse transitions: `reopen`, `back off to sketch`, `respecify`, `retire`.
- **Freshness**: prefer `reopen_when:` (event/condition trigger) over blanket expiry dates; use `review_due` only where a real calendar boundary exists and say what it bounds (B.3.4).
- "Epistemic debt" can be borrowed as a plain backlog label (count of notes whose basis changed and that have not been re-checked), with the explicit FPF caveat that it is an optional planning indicator.
- The DRR four-part kernel (Problem frame / Decision / Rationale / Consequences + reopen condition), with "decision first, in plain language" and "keep only alternatives that explain the answer or a reopen condition", is a ready template for kadmos decision notes; the E.9 pattern itself is scoped to FPF's own content, so only the template shape transfers.

### Gaps
- B.4 loop phases beyond the "name the subject and continuity question" step were not read; I cannot quote the canonical loop steps of this edition.
- E.4.PFR "Pattern-Framework Relation and Edition Discipline" (L101715) and G.11 bodies not read.
- C.27/C.27.TA and B.1.4 (Γ_time) bodies not read; "time-slice" as a literal term was not searched. `U.ContextSlice` appears as the element over which `U.ClaimScope` is defined (L7401).

## Q6. Decision/option patterns linking specification to decisions and open questions

### Cited Findings
- **A.0 — Generative Search Onboarding Glossary (NQD & E/E‑LOG)** (L2302): names the failures single-winner bias, metric confusion and hidden policies (§A.0:2, ≈L2320–2325).
- **B.5.2 — Generate and Compare Candidate Explanations (Abductive Loop)** (L52018; §B.5.2:4, L52067, L52071); **B.5.2.0 — Question Form for Entering Abduction (`U.AbductivePrompt`)** (L52333); **B.5.2.1 — Instrument Abductive Hypothesis Generation with Novelty–Quality–Diversity (NQD)** (L52568).
- **C.11 — Decision Theory (Decsn-CAL)** (L59444) with `OptionSet` / `ChoiceResult` (named in practical card OPTION-COMPARISON); **C.11.DUA — Make Advice and Evidence Demands Worth Their Burden** (L60560); **C.38 — Construct Comparable Ways to Obtain One Result** (L87146); **C.18 — Open-Ended Search Archive and Front Stewardship** (L63836); **C.19 — Explore-Exploit Live-Pool Governor** (L64327); **G.5** (selected-set result, L138540).
- **C.32.ADR — Architecture Decision Record Projection** (§C.32.ADR:4, L84605–84614): candidate basis, rationale with accepted losses, what the decision fixes and what stays open, confirmation conditions.
- **E.9 DRR** kernel and "reopen condition" — see Q5. **A.11.OP** — a requirement is justified by the decision/result/assurance it reaches — see Q4.
- **B.5.WN** on open questions: an unresolved question can have a stable address (§B.5.WN:4.2, L49020).
- `SKILL.md` § Boundaries and § Domain framework routing: `diverge-synthesize-select` owns the user-facing decision card; Decision Design (PSDA.1, PSDA.5, PSDA.6, PSDA.8, PSDA.9, PSDA.14) supplies formulation and alternatives.

### Inferences
- Link model for kadmos: `requirement --justified_by--> decision` (A.11.OP receiver), `decision --answers--> open question` and `decision --chose_from--> options` (option notes or an option list kept inside the deliberation note, with rejected options retained only when they explain the answer or a reopen condition), `decision.reopen_when` (C.11.DBR / E.9), `open question` as a first-class addressable note stating "what remains unknown" (B.5.WN).
- A deliberation note corresponds to the abductive/option-comparison record: prompt, candidates, comparison criteria, what was kept and why, allowed downstream use.
- An ADR-style decision note should state "what it fixes and which choices remain open" — this is the natural bridge from decision to derived requirement notes (fixed part → requirements; open part → open questions).

### Gaps
- C.11 body (decision calculus), PSDA patterns and NQD characterisation (C.17) were not read; only entry-level statements are cited.
- No FPF pattern literally named "diverge–synthesize–select" exists in the vendored Spec.

## Q7. Authoring/publication patterns: multi-view describing, MVPK, pattern template, checklists, didactic principles

### Cited Findings

**B.5.WN — Develop Lines of Thought with Notes** (Spec L48961–49224) — the only FPF pattern explicitly about note systems
- Checklist (§B.5.WN:7, L49160–49167).

**E.17.0 — Viewpoint and View Recognition for Multi-View Describing** (L113710); **E.17.1 — Viewpoint Bundle Library** (L114274); **E.17.2 — TEVB - Project-local Typical Engineering Viewpoint Bundle Template for Holons** (L114731); **E.17 — Multi‑View Publication Kit** (L115119); **E.17.EFP** (explanation faithfulness, L115754); **E.17.AUD — Keep a Publication Unit Stable** (L117102); **E.17.AUD.OOTD — Clarify the Primary Subject of a Publication Unit** (L117725); **E.24.PUB — Episteme Publication: Availability, Form and Carrier** (L125579); **A.6.3 — Episteme viewing** (L18514)
- Minimal authoring template (§E.17:14, L115736–115742).

**E.8 — FPF Authoring Conventions & Style Guide** (Spec L103191–104286); **E.11.PFP — Framework Publication Form Profile for Markdown** (L111534)
- Canonical pattern template (§E.8:4, L103354–103370).

**E.6 — Didactic Architecture of the FPF Specification** (L103044); **E.7 — Archetypal Grounding** (L103130 — every rule shown on a worked case); **E.12 — Didactic Primacy & Cognitive Ergonomics** (L112329); **E.13 — Pragmatic Utility and Proxy-to-Value Alignment** (L112496); **E.14 — Human-Centric Working-Model: Readable Claims and Recoverable Assurance** (L112708)

**C.41 — Select Checklist Questions for a Work Result** (L94159; §C.41:0.1, L94169) with C.41.TF (template), C.41.OF (fit to occasion), C.41.UA (use), C.41.SR (reconcile), C.41.QC (qualify criteria). **E.19 — Pattern Quality Gates: Review and Refresh Profiles** (L120873).

### Inferences
- Note format for kadmos (short, atomic), assembled from E.8 + B.5.WN + E.14: (1) **statement** first, in domain language (recognition text); (2) **grounds/why** kept with it (CC-WN-1, E.12 rationale mandate); (3) **scope/boundary** incl. one nearest non-example (A.11 boundary gate, F.3 counterexample); (4) typed **links** each saying what the connection contributes (CC-WN-3) — not bare "related"; (5) optional **check** line (how you would know it holds) for spec-grade notes; (6) **reopen-when**. The 12-slot E.8 template is far too heavy for a note but its slot *order* (frame → problem → solution → grounding example → checklist → anti-patterns → relations) is a good order for a "pattern/convention" note in the vault.
- Views: glossary table, per-domain ontology map, requirements-by-component list, traceability matrix should be *generated views/MOCs* over atomic notes with a declared reader and use, and must not introduce claims absent from the notes (A.6.B L15279; E.17 "Preserved and omitted", "Return to source").
- Role-specific views for the three agents (product manager / domain expert / domain modeller) correspond to viewpoints (E.17.0/E.17.2); FPF's advice is to add a view only when a distinct reader/use needs it.
- Stable addressing: ids independent of file position plus a visible end marker for long notes are concrete, cheap retrieval aids for LLM agents (E.8 footer; USING-FPF).
- Checklists per note kind should be short and only contain checks that change the next use (E.17:9, C.41) — an argument against long universal front-matter schemas.

### Gaps
- "Minimal viable formality" is not an FPF term in this edition (grep for "minimal(ly) viable formal" returned nothing); the corresponding ideas are E.12 (justify added rigour), A.11/A.11.OP (parsimony), F.8/F.14 ("lightest sufficient result"), and the recurring "stop at the smallest sufficient result".
- "One statement per card" is not an FPF rule by that name (not found as a phrase; closest rules cited above).
- E.17.2 TEVB viewpoint list, E.11.PFP Markdown profile and C.41 sub-pattern bodies were not read.

## Q8. How FPF is meant to be applied by an agent (SKILL.md, USING-FPF.md, agents/, DPFs/); ready-made checklists/prompts for glossary work

→ `roles/devbox/files/dot_ai/skills/fpf-thinking/SKILL.md` § Workflow, § Domain framework routing, § Boundaries; `roles/devbox/files/dot_ai/skills/fpf-thinking/references/USING-FPF.md`

## Q9. Limits and warnings: what FPF declares out of scope, and where its terminology is too heavy for a small project

### Cited Findings
- Stated limits: Spec `## What FPF Is Not` (L989–996); `## Decide Whether FPF Fits` (≈L889); FPF.Reference:10 (L1311–1318); FPF.Reference:20 (L2282–2286); E.5 GR-1 and GR-2 (L102522–102527), E.5.2 (L102664), MG-K5 (L106613).
- Stop-at-the-smallest-result statements inside patterns: F.0.1 (L126620, L126637), F.3 (L128230), F.17 (L133418, L133422), F.8 (L129872), F.9 (L130596), F.18 (L134411), A.1.1:4.7 (L3467), A.7 CC-A7.9 (L26740), A.11.OP (L28806).
- Scales removed in this edition: no universal F0–F9 (L55736), no G levels (L7401), CL "optional… never grants a use" (L130237) — FPF itself retreated from numeric ladders.

### Inferences
- **Borrow the idea, not the term** (too heavy for a small project):
  - `SchemeSenseCell <ReferenceScheme, LocalExpression, LocalSenseClaim>` → "term note = (vocabulary, word, one-sentence meaning)".
  - `BridgePredicateProfile` + separate "bounded-use claim" + A.10/B.3 reliance → "bridge note with relation kind, direction, known loss, and 'OK to use for…/not for…'".
  - C.2.1 episteme triple + `EpistemeEditionRelation` → "note identity = claim + subject + vocabulary; meaning change ⇒ new note + supersedes link".
  - `U.SystemRoleAssignment` species, `SlotKind/ValueKind/RefKind` → "role note + 'who holds it, when' link; typed link names".
  - E.24.PUB publication/expression/carrier relations, A.22 four discriminators, `BoundedModelUseStructure` → skip entirely; keep only "a domain is a named, versioned vocabulary, not a container".
  - UTS row with 19 positions → a small cross-domain term table generated from notes.
  - MVPK faces → "plain summary view vs. typed card view vs. evidence view", only when a reader needs them.
- **Worth borrowing nearly verbatim** (cheap, high value): F.13's five continuity relations; F.9's five same-family bridge kinds; A.6.B's L/A/D/E job split; A.2.8's four deontic modality tokens (MAY is not a requirement); A.14's part-of kinds; B.5.1's four development states; E.15's Δ-0…Δ-3 change classes; E.9's four-part decision kernel + reopen condition; A.11's four parsimony gates before adding a kind; B.5.WN's eight-item note checklist; A.7's "description ≠ method ≠ work ≠ capability; an episteme cannot act".
- **Edition risk**: this vendored edition has retired concepts that popular descriptions of FPF still use (`U.BoundedContext`, `U.RoleAssignment`, F0–F9, CL as gate). A kadmos design should cite the vendored ids and avoid depending on the retired vocabulary; FPF's own naming is evidently unstable across editions, which is a further argument for borrowing ideas under kadmos-native names (and recording the FPF origin as a provenance link).
- FPF's writing style in this edition is extremely qualification-heavy ("independently governed", "obtaining", "by value"); copying its prose conventions into short notes would defeat the short-note goal.

### Gaps
- No upstream check was done (web not used); whether the vendored snapshot is the latest upstream edition is recorded in `references/upstream-snapshot.json`, which was not inspected.
- E.2 (Eleven Pillars) and E.3 (principle precedence) — where FPF states its own priorities among rigour, didactics and pragmatics — were not read; the pillar names "P‑2 Didactic Primacy" and "P‑10 Open‑Ended Evolution" are confirmed only from cross-references (L2305, L112359).
- Coverage caveat for the whole file: the Spec is 142,713 lines; this study read practitioner entries, Solution heads and Conformance Checklists of roughly 45 patterns and only titles of the rest. Line numbers are approximate (±5) where prefixed with "≈".

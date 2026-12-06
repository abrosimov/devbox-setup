# Identifier (key) schemes for individually identified specification items in a git-versioned, multi-writer markdown vault

Kind: research finding; no single design is recommended and nothing here is an owner decision. It answers "how does kadmos identify notes today, and what does external practice show about identifier schemes" for whoever implements the chosen option or checks why an identifier scheme was rejected. Scope: (A) kadmos, read from the local clone `/home/user/kadmos` (HEAD `408316f`) and from `/home/user/devbox-setup`; (B) external survey with a comparison matrix. Shortened; the fuller text is `git show 6800482:"research_notes/Спецификация и онтология в Kadmos/identifier_schemes.md"`.

Source conventions:
- Local sources are cited as repository-relative paths in backticks (kadmos unless prefixed `devbox-setup:`).
- **[fetched]** = the primary page or file was read in this session (2026-12-06). **[search]** = known only from a search extract; the wording was not compared with the original. **[prior]** = stated from the researcher's prior knowledge with the canonical URL, not fetched. **[local]** = read in a local repository. The inventory of which source has which status, and the network limits behind it: `../../reports/Спецификация и онтология в Kadmos.md § 8` "Что не удалось проверить". Treat [search] and [prior] items as needing a spot check before they are quoted in a decision.

---

## A1. Kadmos today: what is the id of a note, what is a link target, how are ids minted, what is adopted / planned / rejected

### Cited Findings

**Two identifiers, declared roles (adopted)**
- The root schema declares three roles: `identity { property_name: "note_id" }`, `kind_claim { property_name: "subtype" }`, `typed_id { property_name: "aliases" }` — `.vault-spec.txtpb` (same in `distribution/vault_spec.txtpb` lines 18–20).
- `note_id`: required, non-empty, `unique { scope: UNIQUE_SCOPE_VAULT }`, pattern ASCII digits of length **14 or 17**, "written as a quoted string, since Lynkeus refuses a YAML integer" — `.vault-spec.txtpb`.
- `note_id` never changes: "a change of `note_id` is impossible, and a validator that finds one reports it. A note that needs another identity is a new note, linked by supersession" — `decisions/2026/10/D-042-identity-and-paths-are-permanent.md` (accepted).
- The field name was fixed by `decisions/2026/07/D-014-underscore-frontmatter-vocabulary.md` (accepted): `note_id` matches `^[0-9]{14}([0-9]{3})?$`; "the typed handle lives in `aliases`; a bare `id` key is banned". `id` was rejected because in the sibling vault W&W it "holds the *typed handle*, not the timestamp".
- `decisions/2026/07/D-015-cadmus-iwe-split.md` line 100–102: "`note_id` discipline …: one primary-key timestamp, typed handle in `aliases`, **no letter sub-ids**".

**How `note_id` is minted (adopted, by hand)**
- "`note_id` is the creation timestamp as fourteen digits, `yyyymmddHHMMSS`. Search the repository to confirm it is unclaimed; add a three-digit suffix when it is not." — `.agents/skills/write-decision-or-open-question/SKILL.md` § Allocate identity; same rule in `.agents/skills/write-deliberation/SKILL.md`.
- The three extra digits were originally milliseconds added by agents/tools: "формат известен (`YYYYMMDDHHMMSS`, агенты добавляют 3 мс-цифры)" — `roadmaps/cadmus-gather/wave-1/schema-dialect-unification.md`; "tool-only аллокация (`--ms` против коллизий параллельных веток)" — `roadmaps/cadmus-gather/wave-1/id-discipline-harvest.md` (status `planned`; the allocator tool is not in kadmos, which "contains no executable validator, materialiser, generator" — `AGENTS.md`).
- In practice `note_id` is frequently **not a real timestamp**. Requests carry values such as `"20260926120000004"`, `"20261129120000030"`, `"20261206120000034"` (date + `120000` + the requirement number). The vault admits it: "this request's own `note_id` copies the shape of the last request's, because the template leaves the value blank" — `requests/2026/11/29/apme/CAD-FR-30-kadmos-says-how-each-frontmatter-key-of-a-note-is-formed.md` (status `proposed`). Counted in this session: of 265 `note_id` lines, 204 are 14-digit, 45 are 17-digit, 15 are empty (templates) and one is malformed (9 chars); a large share end in round `…HHMM00`/`…120000` patterns.

**Typed handles: grammar, widths, scope (adopted)**
- Each typed kind declares a descriptor in its home directory spec: `canonical_prefix`, `legacy_prefixes {}`, `decimal_width`, `retired_handles {}`. Declared today, all with `decimal_width: 3`: `D` (`decisions/.vault-spec.txtpb`), `OQ` (`open_questions/.vault-spec.txtpb`), `TERM` (`vocabulary/.vault-spec.txtpb`, "No term note exists yet"), `PRINCIPLE` (`interaction/.vault-spec.txtpb`), `DELIBERATION`, `POSITION`, `OBJECTION` (`deliberations/.vault-spec.txtpb`).
- Templates put the handle in `aliases` and in the H1: `aliases: - "D-NNN"` / `# D-NNN: {{title}}` — `templates/decision_template.md`, `templates/open_question_template.md`, `templates/position_template.md`.
- Counter rule: "The handle is the highest existing number of that prefix plus one, counted across the live directory, `archive/` and `graveyard/`. Numbers are never reused." — `.agents/skills/write-decision-or-open-question/SKILL.md`. So the counter is **per prefix (kind), per vault, global over time** (not per month, not per directory). `POSITION-NNN`/`OBJECTION-NNN` are also counted across the whole of `deliberations/`, not per deliberation — `.agents/skills/write-deliberation/SKILL.md`.
- Never reused: "The typed handle of a subtype, such as `D-042`, is already never reused." — D-042. Visible gaps confirm burial rather than reuse: `D-033`, `D-036`–`D-038`, `D-045`, `D-049` live under `graveyard/`, `OQ-003`/`OQ-004` under `archive/2026/10/`.
- Untyped kinds (`standard`, `roadmap-item`, `changelog-entry`, `state-snapshot`, `katoptron-case`, …) have **no handle**: their filename is a bare slug (`standards/kadmos-links.md`) or `date-slug` (`changelog/2026/10/2026-10-19-owner-decisions.md`).
- A third pattern: `external-feature-requirement` keeps its human id in its own field `requirement_id` (pattern "Upper-case words joined by `-`, the last word digits, for example CAD-FR-18"), not in `aliases` — `requests/.vault-spec.txtpb`; CAD-FR-19 calls it "the only typed-by-pattern unit kadmos ships today". `CAD-FR-NN` = receiver project code + `FR` + two-digit counter, counted across all requesters.

**Why `D-022` vs `REQ-00012` (three vs five digits)**
- Five digits come from the donor vaults: praetor "`note_id`, pad 5" expectation and W&W "framework defaults: zero_pad 5, separator `-`", handles like `INVARIANT-00008`, `TASK-00080` — `roadmaps/cadmus-gather/wave-1/schema-dialect-unification.md`, `id-discipline-harvest.md`.
- "The template ships handles with five-digit padding. Kadmos's own notes migrate separately." — `decisions/2026/10/D-032-distribution-through-pinax.md` (accepted).
- **Planned**: `roadmaps/identifiers/handle-width-migration.md` (status `planned`, priority medium): "Every typed handle in this vault uses five-digit padding … Existing three-digit handles such as `D-016` keep resolving." Constraints: "Handles cited in landed note bodies and in decision filenames cannot change; the old form survives as a legacy handle." and "The source schema has one global pad width; per-kind width and legacy handles arrive with `vault.v1` (`decimal_width`, `legacy_prefixes`)." Open: "a renumbering command, or only the legacy-handle support it already declares."
- Five-digit handles appear in kadmos only as *examples*: `D-00017`, `INV-00007`, `SPEC-00003` in `standards/kadmos_links_vectors.txtpb`. The kinds `REQ`/`INV`/`SC`/`WS` are **requested, not declared**: `requests/2026/10/22/devbox-setup/CAD-FR-19-delivery-units-as-kadmos-subtypes.md` (status `proposed`; D-065 says it "will be answered by a decision of its own"). The root `admits` list has no `requirement`, `invariant`, `scenario` or `workstream`. Also planned separately: `roadmaps/note-kinds/requirement-and-adr-subtypes.md` (path sketch `functional-requirements/YYYY/MM/<slug>/` — note: slug, no handle) and `roadmaps/note-kinds/specification-subtype.md`.
- Observation: `distribution/vault_spec.txtpb` contains no `canonical_prefix`/`decimal_width` at all (grep), so "the template ships five-digit padding" is not visible in the distributed spec as it stands.

**Paths and slugs (adopted)**
- `decisions/<yyyy>/<mm>/D-NNN-<slug>.md`, `open_questions/<yyyy>/<mm>/OQ-NNN-<slug>.md`, "with a lowercase ASCII kebab-case slug" — skill; D-034 clause 1. Deliberations: `deliberations/<yyyy>/<mm>/DELIBERATION-NNN-<slug>/` with positions/objections beside the root note. Requests: `requests/<yyyy>/<mm>/<dd>/<from>/<requirement_id>-<slug>.md`.
- One kind has one home directory — `decisions/2026/10/D-043-a-subtype-has-one-home-directory.md`.
- Body and path immutability, retention moves: `kadmos_entity_model.md § 5`. Consequence for identifiers: a slug can never be corrected after landing, and a *changed* requirement/term is a **new note with a new `note_id`, a new handle and a new path**, linked by `supersedes`/`superseded_by`.
- Numeric sorting prefixes on directories are rejected: `decisions/2026/06/D-003-drop-numeric-prefixes.md`; `AGENTS.md`: "Never introduce PARA, numeric category prefixes".

**Link targets (adopted)**
- Inside one vault: Wikilinks by file basename, e.g. `[[D-042-identity-and-paths-are-permanent]]` (handle + slug). "Links by basename keep resolving" after a retention move — skill. Path-qualified links have only their target rewritten after a move — `decisions/2026/11/D-062-links-in-a-landed-body-follow-a-moved-target.md`.
- Link grammar `kadmos://<authority>/<path>[#<fragment>]` and the resolution outcomes: `kadmos_entity_model.md § 2`.
- Path, not handle, on purpose: "A path was chosen over a bare handle because a retained target is exactly the drift a dependency update should surface, while a handle would resolve silently. No version travels in a link, because the lock pins every dependency once" — `decisions/2026/11/D-065-one-kadmos-link-format-and-code-links-without-slugs.md` (accepted, owner decision 2026-11-26). The predecessor D-036 adds: "The handle still travels inside the basename of a typed note."
- Neither `note_id` nor the handle is a link target anywhere in kadmos. `note_id` is consulted only in the eviction inventory ("listed, with its `note_id` and `retained_from`") — `standards/kadmos-links.md`, D-055.
- Sub-note addressing: headings and Obsidian block ids only; "Inside kadmos there are no ordinal or content addresses of a paragraph" — `roadmaps/references/paragraph-links.md`. Katoptron uses numbered headings as in-note ids ("`Cause 001` … Bare abbreviations such as `C01` are not references. Published headings are never renumbered or reused.") — `standards/katoptron.md`. In-body claim handles (e.g. `IDEM3`) are requested, not provided: `requests/2026/09/26/nomos/CAD-FR-04-claim-atom-handles.md` (proposed, blocked by OQ-001) asks for "a prefix registry mapping each prefix to exactly one owner note".

**Cross-instance namespacing (adopted)**
- Ids are namespaced only by the *referrer-local* dependency alias (authority: `kadmos_entity_model.md § 2`); there is no global vault namespace and no version in the link (the lock pins the digest).
- Terms across vaults and the rejected cross-level registry (CAD-FR-14): `kadmos_entity_model.md § 4`.

**Code anchors**
- Adopted form, the buried three-field form and the open points: `kadmos_entity_model.md § 2`.

**Parallel branches minting the same number**
- Kadmos has no adopted mechanism. The only treatment is the planned `roadmaps/cadmus-gather/wave-1/id-discipline-harvest.md`, which records live evidence from the sibling vault praetor: on 2026-07-22 "две параллельные сессии в praetor выделили один и тот же typed id (`TASK-00080`) — у `note_id` есть `--ms` против коллизий веток, у typed id механизма координации нет вообще … gapless-плотность требует «max+1», а max каждый берёт из своего дерева; merge проходит молча (имена файлов разные), дубль-alias всплывает только в отчёте".
- Planned mechanism there (owner direction 2026-07-22, "master — точка сериализации"): (1) CI validates the *merge result*; duplicate aliases / duplicate `note_id` are an unconditional hard fail; (2) new handles on a branch must continue master's max at merge time, else the branch is renumbered; (3) a renumber tool rewriting frontmatter, filenames and prose/wikilink mentions within the branch diff ("ручная перенумеровка 00080→00081..00085" was done once by hand); (4) target state: **two-phase mint** — "в ветке нота живёт с провизорным handle (только `note_id`), финальный номер присваивает точка посадки".
- D-042 leaves open "Whether the typed handle should be kept per subtype while `note_id` stays unique across the whole vault … no reader depends on it now."

### Inferences
- Kadmos's *identity* (`note_id`) and its *addresses* (basename, path) are different things, and every existing link depends on the address. The handle is in effect a third, human-facing key embedded in the address.
- Because the path embeds creation year/month, the handle and the slug, a kadmos address is a composite of four facts frozen at landing; it is stable only because bodies and paths are forbidden to change, not because the key is opaque.
- Since a landed note is immutable, "revision of the same item" does not exist at note level: every revision is a new identity. Nothing today identifies "the same requirement / the same term across its successors" except walking the `supersedes` chain (the analogue of jj's change-id is absent).
- The statement in `handle-width-migration.md` that per-kind width "arrive[s] with `vault.v1`" looks out of date relative to the current `vault.v0` directory specs, which already carry `decimal_width` and `legacy_prefixes` per kind.

### Gaps
- Whether Lynkeus actually enforces uniqueness of typed handles (the `typed_id` role) could not be determined from kadmos; only `note_id` uniqueness is declared in the files read. Lynkeus's repository was out of scope.
- No kadmos note states the rationale for three digits for kadmos's own kinds beyond history.
- How Obsidian resolves two files with the same basename in different dated directories was not checked against the application (kadmos itself says such claims must be flagged as unchecked).

---

## A2. Id conventions the devbox-setup agent pipeline already relies on

→ `current_agents_and_artifacts.md § 2` (homes and ids of delivery units), `§ 5` (working records, finding ids, `Agent-Run`), `§ 7` (id-style table).

---

## A3. Pain points of the current scheme

### Cited Findings (admitted by the documents)
- Silent handle collisions on parallel branches, mixed widths, hand allocation and unspecified `note_id` formation: § A1.
- **Renumbering cost**: a renumber touches "frontmatter, именах файлов и всех prose/wikilink-упоминаниях" — same; and after landing renumbering is impossible: "Handles cited in landed note bodies and in decision filenames cannot change" — `roadmaps/identifiers/handle-width-migration.md`.
- **In-body atoms are not addressable or owned** — `CAD-FR-04`; review findings need an id of their own — `CAD-FR-34`.
- **Links into moved targets** and the `stale`/`renamed` outcome classes: `kadmos_entity_model.md § 2`, `§ 5`.
- **Three names for the id field across three vaults** (`note_id`, `note-id`, `id` holding the handle) and a duplicate scan that "silently mask[ed] the split" — `schema-dialect-unification.md`.
- **Old anchors orphaned by a format change**: apme and devbox anchors in the three-field form must be rewritten "in their own repositories" — D-065.

### Inferences (not stated by kadmos)
- *Ids baked into paths*: the address includes `yyyy/mm`, so a link writer must know the creation month of the target; an agent given only `REQ-00012` cannot build the `kadmos://` link without a lookup. A wrong month yields `renamed`, not `resolved`.
- *Opaque counters carry no meaning for terms*: `TERM-007` says nothing in prose or in a code comment; the slug in the filename carries the meaning but is frozen at landing, so a renamed term keeps a misleading basename or becomes a new note (new `TERM` number, new path) — a rename is therefore an identity change at note level.
- *No domain/context namespace inside a vault*: one `TERM`/`REQ` counter for all bounded contexts; `bounded_context` is a field, invisible in the handle and the path; two homonymous terms in two contexts differ only by number and slug.
- *No revision component and no stable "item id" across successors* (§ A1 Inferences): coverage links (`implements`, `covers`) point at one immutable revision; under today's rule, when a requirement is superseded every inbound link goes `stale`, because kadmos does not repoint links in landed bodies (`kadmos_entity_model.md § 5`). The owner has since ruled that links to other notes may change (`../Kadmos spec design/00_owner_brief.md § 7`); the candidate rule is `../Kadmos spec design/05_revised_candidates.md § 2.2`. This is the behaviour OpenFastTrace achieves on purpose with its revision number (B5), but without a key that says "same requirement".
- *Three counters of different width and scope* (`D-NNN`, `REQ-NNNNN`, `CAD-FR-NN`) plus `R<round>-F<n>` and run ids: no single grammar a linter or an agent can validate.
- *Counter exhaustion/sort*: three digits overflow at 999; width change breaks lexical sort and regexes.
- *Split/merge of terms* have no dedicated relation: only `supersedes`/`superseded_by` (sequences, so n:m is expressible) — no `replaced_by` vs `consider` distinction, no alias list of former names other than Obsidian `aliases`, which is already occupied by the handle.

### Gaps
- No kadmos note discusses UUID/ULID/hash ids, check digits, or namespaced handles: grep for `uuid|ulid|namespace|collision` over the vault returns only unrelated hits. The design space of Part B is not yet recorded there.

---

## B1. Opaque vs meaningful ids; label/id separation; alias and redirect mechanisms

### Cited Findings
- OBO Foundry: "All OBO term IDs are CURIEs (prefixed identifiers) of the form `IDSPACE:LOCALID`"; IRI pattern `http://purl.obolibrary.org/obo/` IDSPACE `_` LOCALID (GO:0050918 ↔ `…/obo/GO_0050918`); "There is a 1:1 mapping of OBO IDs to Foundry-compliant URIs"; "Each OBO ID is assigned to a only single term within the set of all OBO ontologies"; IDSPACEs ≥ 3 letters and case-insensitively unique; versioned files at `/obo/idspace/YYYY-MM-DD/idspace.owl` — [OBO Foundry ID policy (GitHub source)](https://github.com/OBOFoundry/OBOFoundry.github.io/blob/master/id-policy.md) [fetched].
- Gene Ontology merge: editors pick a "winning" id; the losing id becomes an alternative id (`alt_id`) of the survivor; `replaced_by` must name a primary id (CI check fails otherwise); `consider` marks a possible substitute needing human review — [GO wiki: Merging Ontology Terms](https://wiki.geneontology.org/Merging_Ontology_Terms) [search]. Obsolete terms keep their ids, get an obsolete tag and lose their relationships — [GO term elements](https://geneontology.org/docs/GO-term-elements) [search].
- SNOMED CT SCTID: item identifier + (optional 7-digit namespace identifier) + 2-digit partition identifier (short format 00 concept / 01 description / 02 relationship; long format 10/11/12, 16 postcoordinated expression) + Verhoeff check digit, chosen because it "detects a higher proportion of common typographical errors than either the IBM or Modulus 11 check" — [SNOMED CT Release File Specification §6 identifiers](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-release-file-specification/snomed-ct-identifiers), [§6.4 check digit](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-release-file-specification/snomed-ct-identifiers/6.4-check-digit), [§6.5 partition identifier](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-release-file-specification/snomed-ct-identifiers/6.5-partition-identifier) [search]. Note the design: *kind* (partition) and *minting authority* (namespace) are encoded; meaning is not; descriptions (terms) have their own SCTIDs distinct from concept ids.
- ARK/NOID: opaque strings from digits + consonants ("the absence of vowels helps avoid accidentally creating words"), optional check character detecting "the most common transcription errors"; "only four characters are needed to represent as many as 1.6 million identifiers"; inflections are a resolver feature — [ARK Alliance: NOID](https://arks.org/resources/noid), [ARK Internet-Draft](https://datatracker.ietf.org/doc/html/draft-kunze-ark) [search].
- W3C "Cool URIs don't change" (Berners-Lee, 1998): leave out of a URI anything that may change — author name, subject, status, access, file extension, software mechanism; dates are acceptable because creation date does not change — [w3.org/Provider/Style/URI](https://www.w3.org/Provider/Style/URI) [prior].
- SKOS labels and mappings: `glossary_ontology_evolution.md § 2`.

### Inferences
- What breaks when a meaningful id's term is renamed: either the id is kept and now lies (the id says `customer`, the label says `account holder`), or it is changed and every inbound reference (notes, code comments, commit history, external vaults) must be rewritten or redirected; in git, history still holds the old id forever, so a redirect/alias table is needed in any case.
- What is lost with opaque ids: they cannot be typed from memory, a reviewer cannot see a wrong reference by reading (`GO:0050918` vs `GO:0050981`), and prose needs the label next to the id (kadmos already has a request for this: `CAD-FR-21` "An inline link carries its claim as display text"). Check digits and resolvers are the standard compensation.
- The three recurring obsolescence relations — *replaced_by* (exact successor, automatable), *consider* (candidate, needs a human), *alt_id/redirect* (merged-into) — map onto rename (no id change), split (obsolete + several `consider`, or keep id for the narrower sense), merge (redirect/alt_id), deprecate (tombstone, id never reused).

### Gaps
- The OBO page fetched does not itself state "never reuse", obsoletion, or editor ID ranges; those live in OBO principle pages and ODK docs (per-editor `idranges.owl` allocations for conflict-free parallel minting) that could not be fetched — [OBO principle: versioning/identifiers](https://obofoundry.org/principles/fp-003-uris.html) [prior, unverified].
- No controlled study comparing opaque and meaningful ids for requirement or glossary work was found.

---

## B2. Sequential counters and concurrency without a central server

### Cited Findings
- Log4brains reversed its own decision: first "Use the ADR number as its unique ID" (2020-09-26, as adr-tools does), then "Use the ADR slug as its unique ID" (2020-10-16) because numbering "causes an issue during a git merge when two developers have created a new ADR on their respective branch. There is a conflict because an ADR number must be unique." Files are named `YYYYMMDD-slug.md` — [log4brains ADR 2020-10-16](https://thomvaill.github.io/log4brains/adr/adr/20201016-use-the-adr-slug-as-its-unique-id/), [ADR 2020-09-26](https://thomvaill.github.io/log4brains/adr/adr/20200926-use-the-adr-number-as-its-unique-id/) [search summary; page host not reachable for direct fetch].
- MADR issue #28: numbering can break "when different PRs create ADRs at the same time"; proposed fix is a lock file holding the last number so that the second merge conflicts visibly — [adr/madr#28](https://github.com/adr/madr/issues/28) [search].
- Rust RFCs take the number of the pull request that proposed them; Kubernetes KEPs take the number of their tracking issue; PEP numbers are assigned by the PEP editors, not by the author — [rust-lang/rfcs README](https://github.com/rust-lang/rfcs#what-the-process-is), [KEP template](https://github.com/kubernetes/enhancements/tree/master/keps/NNNN-kep-template), [PEP 1](https://peps.python.org/pep-0001/) [prior].
- Alembic: revision ids are random hex; ordering is a `down_revision` graph; parallel branches yield "Multiple head revisions are present", resolved by `alembic merge`, which creates a revision with two parents — [Alembic: Working with Branches](https://alembic.sqlalchemy.org/en/latest/branches.html) [search]. A known pitfall: two people independently creating merge revisions — [Mergify blog](https://mergify.com/blog/alembic-multiple-heads-git-revisions) [search].
- Doorstop, Sphinx-Needs and StrictDoc identifier formats: `requirements_as_linked_notes.md § 1`.
- OpenFastTrace: id = artifact type `~` name `~` revision, e.g. `req~specification-item~2`; names are words chosen by the author, so no counter exists to collide — [OFT user guide](https://github.com/itsallcode/openfasttrace/blob/main/doc/user_guide.md) [search].
- TRLC: items are named `package.name` with a declared type; names are author-chosen identifiers — [bmw-software-engineering/trlc](https://github.com/bmw-software-engineering/trlc) [prior].
- Kadmos's own planned answer is variant (b) evolving into two-phase minting — `roadmaps/cadmus-gather/wave-1/id-discipline-harvest.md` (§ A1 "Parallel branches").

### Inferences
- Counter schemes need exactly one of: a serialisation point (forge PR number, merge queue, merge-time assigner), pre-partitioned ranges (per agent/editor/branch — the OBO editor-range practice and SNOMED namespaces are the same idea), or a post-hoc CI gate + cheap renumber. The gate without the renumber tool makes collisions visible but expensive; in kadmos renumbering is legal only before landing, which fits "provisional on branch, final at landing".
- PR-number borrowing requires a forge and one PR per item; it does not fit agents minting dozens of requirement notes in one branch.
- Two-phase minting implies that anything written on the branch that mentions the provisional handle (code anchors, commit trailers, other notes) must be rewritten at landing, or must reference the stable id instead — which is the dual-id argument (B6).
- Gapless numbering is incompatible with coordination-free minting; schemes that give up gaplessness (ranges, random, timestamp) need no merge-time rewrite.

### Gaps
- adr-tools' own guidance on collisions was not found (search returned none).
- No measurement of how often counter collisions occur in multi-agent repositories was found; kadmos has one recorded incident (`TASK-00080`).

---

## B3. Decentralised unique ids

### Cited Findings
- TypeID spec v0.3.0: `prefix_suffix`; prefix ≤ 63 chars of lowercase ASCII letters and `_` (regex `^([a-z]([a-z_]{0,61}[a-z])?)?$`, SHOULD ≥ 3 chars); suffix = 128-bit UUIDv7 as 26 chars of lowercase Crockford base32 (`0123456789abcdefghjkmnpqrstvwxyz`), first char ≤ `7`; total 26–90 chars; example `user_01h5fskfsk4fpeqwnsyz5hj55t` — [jetify-com/typeid spec](https://github.com/jetify-com/typeid/tree/main/spec) [fetched].
- UUIDv7 (RFC 9562, May 2024): 48-bit Unix-ms timestamp + version/variant + 74 random bits; time-ordered — [RFC 9562](https://www.rfc-editor.org/rfc/rfc9562) [prior]. ULID: 48-bit ms timestamp + 80 random bits, 26 Crockford base32 chars, lexicographically sortable — [ulid/spec](https://github.com/ulid/spec) [prior]. KSUID: 32-bit seconds + 128 random bits, 27 base62 chars — [segmentio/ksuid](https://github.com/segmentio/ksuid) [prior]. NanoID: 21 chars URL-safe by default, configurable alphabet/length, no time component — [ai/nanoid](https://github.com/ai/nanoid) [prior]. Snowflake: timestamp + machine id + sequence in 64 bits, needs worker-id assignment (i.e. coordination) [prior].
- Crockford base32 excludes I, L, O, U and defines an optional mod-37 check symbol — [crockford.com/base32](https://www.crockford.com/base32.html) [prior].
- Jujutsu: the change ID "follows the commit as it's rewritten"; the commit ID is the Git-compatible content hash; change ids are 32 "reverse hex" characters using `z`–`k` instead of `0-9a-f`, so they are visually distinguishable from commit hashes; a change id can become ambiguous (divergence) and then needs an offset; a `change-id` commit header is shared with GitButler/Gerrit — [jj glossary](https://github.com/martinvonz/jj/blob/main/docs/glossary.md), [jj tutorial 0.41](https://docs.rs/crate/jj-cli/0.41.0/source/docs/tutorial.md), [jj divergence guide](https://docs.rs/crate/jj-cli/0.41.0/source/docs/guides/divergence.md), [Gerrit design doc: support Jujutsu](https://www.gerritcodereview.com/design-docs/support-jujutsu-solution.html) [search]. jj displays the shortest unique prefix of each id highlighted, the same idea as git's abbreviated hashes that grow when ambiguous [prior].
- Content addressing (git object ids, IPFS CIDs): the id is a function of the bytes, so any edit yields a new id — [Git internals: objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects) [prior].
- Check-digit families: Luhn (mod 10; misses some transpositions), ISO 7064 (mod 11-2, mod 37-36 for alphanumerics), Verhoeff and Damm (detect all single-digit errors and all adjacent transpositions) — [SNOMED §6.4](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-release-file-specification/snomed-ct-identifiers/6.4-check-digit) [search, for Verhoeff]; others [prior].

### Inferences
- Why a content hash fails as identity for a mutable item: (1) a typo fix changes the id and breaks every inbound link; (2) two independently written identical statements collapse into one id although they may have different owners and lifecycles; (3) normalisation rules become part of the identity contract. In kadmos, though, landed bodies are immutable, so a content hash *would* be a valid **revision** id (it is what the Pinax lock already does per vault with OCI digests) — it just cannot be the *item* id before landing or across successors.
- A timestamp id minted by an LLM agent is not a clock reading unless a tool supplies it: kadmos's fabricated `…120000NNN` ids show agents invent plausible timestamps. Any scheme that needs entropy or a clock needs a minting tool (or a hook that fills the id), not a template blank.
- Short random ids with unique-prefix resolution (git/jj style) give a speakable handle without a counter: e.g. 6 Crockford chars = 30 bits; by the birthday bound, ~1 % collision probability is reached at roughly 4,600 ids in one namespace, ~50 % at ~38,000 — so a per-kind or per-context namespace plus a CI uniqueness gate (collision = re-mint before landing) is required; 8 chars = 40 bits (~1 % at ~148,000). [Arithmetic by the researcher, not from a source.]
- Time-ordered ids leak creation order (useful for kadmos's dated layout: the directory could be derived from the id rather than chosen), random ids do not.

### Gaps
- No source was found evaluating TypeID/ULID specifically for human-edited markdown or requirement ids.

---

## B4. Hierarchical and namespaced ids

### Cited Findings
- SysML v2 / KerML: an element has an `elementId` (UUID string, e.g. `9c0d5f85-07cb-4013-aaec-7be7c8bc362e`), a `declaredName`, and a `declaredShortName` written in angle brackets before the name (`requirement <'R1'> MassLimit`); elements are otherwise referenced by qualified name (`Pkg::Name`) — [MathWorks System Composer SysML v2 element API](https://www.mathworks.com/help/systemcomposer/ref/systemcomposer.sysml.element.html), [Cameo/Nomagic SysML v2 element names](https://docs.nomagic.com/SYSML2P/latest/element-names-304006217.html) [search]. Standard-library element UUIDs are derived from the qualified name (name-based UUID), per [OMG issue KERML_-36](https://issues.omg.org/issues/KERML_-36) [search].
- Johnny.Decimal: `AC.ID` (area/category/item, e.g. `12.04`), at most 10×10 categories; ids are assigned next-free within a category and an index is kept — [johnnydecimal.com](https://johnnydecimal.com/) [prior]. Kadmos rejects numeric category prefixes for directories (`D-003`, `AGENTS.md`) [local].
- Standards clause numbering and section-derived requirement ids (`REQ-4.2.1`): the id is the position; inserting a clause renumbers followers, which is why ISO/IEC Directives Part 2 number clauses but standards are cited with edition/year, and why Doorstop separates `level` (position) from UID [prior].
- ReqIF: every `SPEC-OBJECT` has an `IDENTIFIER` (typically a GUID, immutable across exchanges) while the human-visible id is an ordinary attribute (commonly `ReqIF.ForeignID`) — [OMG ReqIF 1.2](https://www.omg.org/spec/ReqIF/) [prior]. OSLC: resource URI as identity plus `dcterms:identifier` and `oslc:shortTitle` for humans [prior].
- Bounded contexts and homonyms: `glossary_ontology_evolution.md § 3`, `§ 5`; the kadmos rule: `kadmos_entity_model.md § 4`.

### Inferences
- Three different things can be put in a prefix, with different stability: **kind** (rarely changes for an item; SNOMED partition, TypeID prefix, kadmos `D-`), **minting authority** (never changes; SNOMED namespace, ARK NAAN, OBO IDSPACE, an agent/branch range), and **classification** (domain, bounded context, parent — the part that does change). Only the third makes reclassification an identity change. Kadmos already namespaces by authority at vault level (`kadmos://<authority>/`) and by kind (prefix); it has no classification in the handle.
- A context-qualified name (`billing.Invoice`) answers the homonym problem readably, but moving a term between contexts or renaming a context changes every reference. The alternative — opaque concept ids with `bounded_context` as an editable field — keeps identity stable but makes the context invisible at a glance; kadmos's current `term` kind is the second variant, except that frontmatter is editable while the path/slug is not.
- In kadmos's path-as-address model, the directory already acts as a namespace (home per kind + `yyyy/mm`). Adding a domain directory level would put classification into the address — the exact trade-off above.

### Gaps
- The SysML v2 specification text itself (identity and naming clauses) was not fetched; the three-identifier statement rests on tool documentation.

---

## B5. Versions and revisions in the key

### Cited Findings
- OpenFastTrace: "Incrementing the revision voids all existing links to this item so that authors linking to the item know they have to check for changes and adapt the covering items." Link statuses include *Outdated* (link points to an item that now has a higher revision) and *Predated* (lower revision) — [OFT user guide](https://github.com/itsallcode/openfasttrace/blob/main/doc/user_guide.md), [OFT design](https://github.com/itsallcode/openfasttrace/blob/main/doc/spec/design.md) [search].
- OBO: term IRIs are unversioned; *ontology* releases get version IRIs `/obo/idspace/YYYY-MM-DD/idspace.owl` — [OBO ID policy](https://github.com/OBOFoundry/OBOFoundry.github.io/blob/master/id-policy.md) [fetched].
- SNOMED RF2: every component row carries `id`, `effectiveTime`, `active`; a change is a new row with the same id and a later effectiveTime, so the full history of one id is kept — [SNOMED Release File Specification](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-release-file-specification) [prior for the row model].
- jj: change id stable across rewrites, commit id per content state — see B3 [search].
- RFC series: an RFC is immutable; changes are new RFCs with `Obsoletes:`/`Updates:` headers — [RFC 7322 §4.1.4](https://www.rfc-editor.org/rfc/rfc7322) [prior]. ADR practice (Nygard): never edit an accepted ADR, supersede it — [adr.github.io](https://adr.github.io/) [prior].
- Kadmos: supersession only; "No version travels in a link, because the lock pins every dependency once and a link in an immutable body could not follow a version anyway" — D-065 [local].
- Polarion work items keep one id with revision history and baselines; DOORS object ids are stable within a module with baselines as version sets [prior; vendor docs not fetched].

### Inferences — when a new id vs a new revision (criteria found in the sources, not a recommendation)
- *New revision, same id* when the item's **intent/referent is the same** and consumers should re-check rather than re-decide: wording fix, tightened threshold, clarified definition (OFT revision bump; SNOMED new row; GO label edit).
- *New id* when the **referent changes** so that old references would be wrong rather than outdated: a term's meaning shifts to another concept (OBO/GO: obsolete + `replaced_by`/`consider`), a split (one id cannot denote two things), a requirement replaced by a different obligation.
- *Merge*: one id survives, the other becomes alias/redirect (GO `alt_id`, Wikidata redirect).
- Under kadmos's immutability, "new revision" and "new id" are both physically a new note; the open design question is only whether successors share a key (an item id carried by all revisions, with revision = position in the chain or the note's own id) — the jj/OFT pattern — or not (today).
- A revision in the *reference* (OFT) fits code anchors and coverage links (staleness is detected mechanically); a revision-free reference fits prose citations ("see the retry requirement"). Kadmos's `stale` outcome class already gives revision-pinned semantics to every link, by path.
- Decisions this bears on: the identifier forms of `../Kadmos spec design/06_acceptance.md § 2` and `../Kadmos spec design/05_revised_candidates.md § 2.3`.

### Gaps
- No source quantifies the maintenance cost of OFT-style revision bumps (how many covering items must be touched per bump).
- Semantic versioning applied to individual requirements/terms: no primary source found.

---

## B6. Dual- and triple-identifier designs

### Cited Findings
- SysML v2: `elementId` (UUID) + short name `<'R1'>` + name; StrictDoc: `MID` + `UID` + `TITLE`; ReqIF: `IDENTIFIER` + ForeignID attribute; Kubernetes: `uid` + `name`; org-roam: `ID` + title/aliases; Dendron: frontmatter `id` + hierarchical filename; jj: change id + commit id + bookmark names — sources as in B2–B4.
- Decorative slug URLs: Stack Overflow `/questions/<id>/<slug>` and Notion `Title-<32hex>` resolve on the id alone; the slug may be stale or wrong and the server redirects to the current one [prior; observable behaviour, no spec cited]. TypeID authors recommend the type prefix for readability, with the random suffix as the key — [typeid spec](https://github.com/jetify-com/typeid/tree/main/spec) [fetched].
- Obsidian: Wikilinks resolve by note name; "Automatically update internal links" rewrites every referring file on rename; `aliases` frontmatter gives alternative names for link completion but an alias link is written as `[[Real name|alias]]` — [Obsidian Help: Internal links](https://help.obsidian.md/Linking+notes+and+files/Internal+links), [Aliases](https://help.obsidian.md/Linking+notes+and+files/Aliases) [prior].
- Kadmos: § A1.

### Inferences
- Resolution rules a dual design must fix: (a) which key is canonical in stored links; (b) whether the human handle is unique and in what scope (vault, kind, context); (c) what happens when the handle is reassigned (never, or alias list with history); (d) what a tool does with a link whose decorative part disagrees with the target (warn and normalise, as SO/Notion do, or fail).
- Tooling required by each choice: *link by opaque id* → a resolver/index for humans and editors (Obsidian cannot follow `id:` links natively; it resolves filenames, so the id must be in the filename or an alias for in-app navigation) and display-text linting; *link by handle* → uniqueness gate + alias table for migrated handles (kadmos's planned `legacy_prefixes`/`retired_handles`); *link by name/path* → rename tool that rewrites referrers, plus tolerance for rewritten history.
- Cost of rename-driven link rewriting in git: a rename touches N referring files, inflates diffs, conflicts with parallel branches that add references to the old name, breaks `git blame`/history searches for the old name, leaves old names in commit messages and code comments outside the vault, and contradicts body immutability — kadmos had to carve out D-062 for the retention case alone.
- Kadmos is one step from the "decorative path" pattern: its `renamed` outcome ("a note with the same file name exists") already treats the directory part of an address as recoverable from the basename.

### Gaps
- No survey of how requirement tools resolve a UID rename when MID is enabled (StrictDoc MID section could not be fetched; statement of purpose of MID — stable identity across UID changes and for ReqIF round-trips — is [prior], unverified here).

---

## B7. Human factors and LLM-agent factors

### Cited Findings
- BoundaryML "UUID swap" benchmark: on an aggregation task with one small model (Claude Haiku), direct UUIDs averaged ~48.5 errors over two runs versus ~6 with integer ids and ~5.5 with UUID→integer remapping; errors were "typos, truncations, and dropped identifiers"; with few unique ids (100 items / 50 classes) all approaches performed similarly; remapping suggested below ~1,000 unique ids — [boundaryml.com/blog/uuid-swap](https://boundaryml.com/blog/uuid-swap) [search summary only; host not reachable for direct fetch — figures unverified against the page].
- Practitioner reports: UUIDs "are harder for models to reproduce accurately because they're random"; constrain outputs to valid choices (enums) — [DEV: LLMs as unreliable narrators: dealing with UUID hallucination](https://dev.to/nikhilverma/llms-as-unreliable-narrators-dealing-with-uuid-hallucination-151e); gpt-4.1-mini altering GUIDs — [OpenAI community thread](https://community.openai.com/t/gpt-4-1-mini-breaks-the-guuids/1247962); "the harness should resolve identifiers from a stable, typed reference table that the model addresses by symbolic handle" — [tianpan.co, 2026-05-31](https://tianpan.co/blog/2026-05-31-the-account-number-your-llm-could-not-actually-copy); a memory library hands the LLM integer ids "to avoid hallucinating UUIDs" — [mem7-dedup IdMapping](https://docs.rs/mem7-dedup/0.1.5/mem7_dedup/struct.IdMapping.html) [all via search, blog-level evidence].
- Survey context: [LLM-based Agents Suffer from Hallucinations (arXiv 2509.18970)](https://arxiv.org/pdf/2509.18970) [search; not read — cited only as existing taxonomy work].
- Local evidence that agents fabricate ids when a template leaves a blank: `CAD-FR-30` (copied `note_id` shape), fabricated `…120000NNN` ids, and the `TASK-00080` double allocation — kadmos, A1 [local].
- Transcription-safe alphabets and check characters: Crockford base32 (no I/L/O/U), NOID (no vowels, check character), SNOMED Verhoeff — B1, B3.
- Speakability precedent: jj's reverse-hex alphabet exists to make change ids *distinguishable* from commit hashes, not shorter — B3.

### Inferences
- Token cost: digit runs and random base32 tokenise poorly (roughly one token per 2–3 characters, so a 26-char ULID/TypeID suffix is on the order of 10–15 tokens and a 36-char UUID more), while `REQ-00012` is about 3–5 tokens. A requirement id repeated in a brief, a commit trailer, three code anchors and a review record multiplies that. [Researcher's estimate; no tokenizer was run.]
- Agent-specific criteria that differ from human ones: (1) mint without reading global state (agents work in isolated worktrees — counters fail here, random/time ids pass); (2) every emitted id must be checkable offline by a linter/hook *before* commit (resolvable ids, check characters, enumerated candidates); (3) ids should be *selected* from context handed to the agent (kadmos/devbox already does this: "An agent receives one id in its brief"), never recalled; (4) a hallucinated counter id (`REQ-00013`) is likely to *exist* and resolve to the wrong note, whereas a hallucinated random id almost never resolves — sparse id spaces turn hallucinations into detectable errors, dense ones into silent mis-links; a check character does the same for dense spaces.
- Human criteria pull the other way: `D-65` is speakable, typable, greppable and sortable; `d_01h5fskfsk4fpeqwnsyz5hj55t` is none of these. Meaningful slugs are the most memorable but the longest in a code comment (kadmos's current code link `// ariadne-kadmou[kadmos://oikos/requirements/2026/10/REQ-00012-fast-search.md#Statement]` is already ~85 characters, mostly path).
- Sorting: fixed-width counters and time-ordered ids sort chronologically; variable-width counters (`D-999` → `D-1000`) and random ids do not.
- Commit trailers and code comments favour ≤ ~12-character tokens without spaces or slashes; URL-unsafe characters (`~` is safe, `/` and `#` are structural) matter for `kadmos://` links.

### Gaps
- **No peer-reviewed study** was found that measures LLM identifier-copy accuracy as a function of id length/alphabet/check digit, or that compares counter, random and meaningful ids for agent workflows. All LLM evidence here is from blogs and one small benchmark on one model.
- No published evidence was found that check digits reduce *LLM* transcription errors (they detect them; whether models reproduce a check digit correctly is unmeasured).

---

## B8. Glossary/ontology-specific identity

→ `glossary_ontology_evolution.md § 1` (concept, designation, definition), `§ 2` (SKOS, SKOS-XL), `§ 6` (obsoletion, merge, split); `fpf_patterns.md` Q1; the kadmos `term` kind: `kadmos_entity_model.md § 4`.

---

## B9. Comparison matrix

### Cited Findings
Criteria: **C1** collision-free minting on parallel branches without coordination · **C2** stable under rename / move / reclassification · **C3** human-readable and speakable · **C4** brevity in code anchors and trailers · **C5** sortable / chronological · **C6** kind and context visible at a glance · **C7** supports revisions · **C8** resolvable / validatable by a linter · **C9** cost of migrating existing kadmos ids (lower is better; `+` = cheap) · **C10** suitability for LLM agents.

Legend: `+` satisfies, `0` partly / with tooling, `−` does not. Evidence pointers in the last column.

| # | Scheme (example) | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | C10 | Evidence / notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Kind prefix + per-kind vault counter, max+1 by hand (kadmos today: `D-042`, `REQ-00012`) | − | 0 (handle stable; path/slug frozen, not opaque) | + | + | + (fixed width only) | kind + / context − | − | 0 (dense: wrong ids resolve) | + (status quo) | 0 (short tokens; cannot mint blind; hallucinated ids resolve) | `id-discipline-harvest.md` TASK-00080; log4brains reversal |
| 2 | Counter with a serialisation point: PR/issue number, merge-time assignment, two-phase mint (Rust RFC, KEP, kadmos planned) | 0 (needs forge or landing step; provisional ids on branch) | 0 | + | + | + | kind + | − | 0 | + (handles keep shape) | 0 (provisional → final rewrite on branch) | B2; kadmos planned mechanism |
| 3 | Counter with pre-partitioned ranges / ledger (OBO editor ranges, SNOMED namespace, MADR lock file) | 0 (ranges: +; ledger: conflicts by design) | 0 | + | + | 0 (order only within a range) | kind + / minter visible | − | 0 | + | 0 (agent needs its range) | B1, B2 (ranges are [prior]) |
| 4 | Timestamp id (`note_id` 14/17 digits, Zettelkasten, Denote) | 0 (second/ms granularity; agents fabricate clocks) | + | − (not speakable) | 0 (14–17 chars) | + | − | − | 0 (format only; sparse) | + (already present on every note) | 0 (long digit runs; needs a minting tool) | `.vault-spec.txtpb`; CAD-FR-30; Denote |
| 5 | Raw UUIDv4/v7, ULID, KSUID | + | + | − | − (26–36 chars) | v7/ULID/KSUID +, v4 − | − | − | + (sparse: hallucinations fail) | − | − (copy errors, token cost) | RFC 9562, ULID [prior]; BAML benchmark |
| 6 | TypeID / Stripe-style: type prefix + full random or time-ordered suffix (`req_01h5fsk…`) | + | + (unless kind changes) | 0 (prefix readable, suffix not) | − (≥ 30 chars) | + (UUIDv7 suffix) | kind + / context − | − | + | − | − / 0 (as 5, but kind checkable) | TypeID spec 0.3.0 [fetched] |
| 7 | Kind prefix + short random suffix with CI uniqueness gate, optional check char (`REQ-7K3QF`; NOID, git/jj unique-prefix style) | + (probabilistic; gate + re-mint before landing) | + | 0 (spellable, not memorable) | + (8–10 chars) | − | kind + | − | + (sparse + check char) | 0 (new grammar beside old handles) | + (blind minting, short, hallucinations detectable) — unmeasured | NOID, Crockford, jj; birthday arithmetic in B3 |
| 8 | Meaningful name / slug as id (log4brains `20201016-slug`, Sphinx-Needs manual ids, TRLC, SKOS local names, kadmos untyped notes) | 0 (distinct names: +; same concept named twice: semantic duplicate) | − (rename = identity change or lying id) | + | 0 (long) | − (date-slug: +) | 0 (by naming convention) | − | 0 (resolvable; typos may hit neighbours) | 0 (slugs already exist in basenames) | 0 (models reproduce words well, also invent plausible ones) | log4brains ADR; B1 |
| 9 | Hierarchical / context-qualified name (`billing.req.fast-search`, SysML `Pkg::Name`, Dendron, clause numbers, Johnny.Decimal) | 0 (per-namespace) | − (reclassification = new id) | + | 0/− | − (clause numbers: positional) | + | − | + | − (new axis; numeric prefixes rejected by D-003) | 0 | B4 |
| 10 | Name + explicit revision in the reference (OFT `req~fast-search~2`) | 0 (as 8) | − for rename; revision bump is deliberate | + | 0 | − | kind + | + (outdated/predated links detected) | + | − | 0 | OFT user guide/design |
| 11 | Content hash of the statement (git oid, CID) | + | − (any edit = new id) | − | − (abbreviated: 0) | − | − | + as *revision* id only | + | − | − | B3 |
| 12 | Layered: opaque stable machine id as link target + short human handle + free title (SysML v2 elementId/shortName/name; StrictDoc MID/UID; org-roam; jj change-id/bookmark; kadmos `note_id` + handle + slug *if links used `note_id`*) | + for the machine id; handle as in 1–3 or 7 | + | + (handle) | 0 (depends on which layer the anchor carries) | 0 (if machine id is time-ordered) | + (handle prefix; context as field or handle part) | 0 (add a chain/revision field; jj-style) | + (needs a resolver/index) | 0 (kadmos already stores both layers; link grammar and resolver change, old paths become aliases) | 0/+ (agent writes handle, tool resolves and verifies) | B6; A1 |

Notes on reading the matrix against kadmos constraints (local facts):
- Any scheme must coexist with more than 100 landed typed notes (about 65 decisions, 5 open questions, 8 deliberation notes, 34 requests) whose bodies and referrers cite `D-NNN`, `OQ-NNN`, `CAD-FR-NN` by basename and cannot be edited (D-064); `legacy_prefixes` / `retired_handles` in the directory descriptor are the declared alias mechanism — `decisions/.vault-spec.txtpb`, `roadmaps/identifiers/handle-width-migration.md`.
- "No numeric category prefixes" (D-003, AGENTS.md) is a standing decision that row 9 would reopen. "No letter sub-ids" (D-015) was standing when this was written; the owner has since said D-015 may be revised and extended (`../Kadmos spec design/00_owner_brief.md § 2`).

### Inferences
- Rows 2, 7 and 12 are the only ones with no `−` under C1+C2+C4 jointly; they differ in what they demand: row 2 a landing-time assigner and rewrite of provisional references; row 7 a CI uniqueness gate and acceptance of non-chronological, non-memorable handles; row 12 a resolver and a decision on which layer code anchors carry.
- C7 (revisions) is orthogonal to the id grammar in every row except 10 and 11: it can be added to any stable id as a second component (OFT `~N`), as a chain key shared by successors (jj), or left to supersession links (kadmos today).
- C6 (context visible) conflicts with C2 (stable under reclassification) in every row; the only escapes are showing context in the *human handle or display text* while keeping it out of the stable key (row 12), or declaring contexts immutable.
- C10 has the weakest evidence base of all columns (B7 Gaps); its cells are judgments.

### Gaps
- The matrix cells are qualitative; no benchmark of these schemes on a multi-agent markdown vault exists in the sources found.
- Not evaluated for lack of sources in this session: Fossil, Pijul, proquint/what3words-style handles in practice, Polarion/DOORS/Jama id+revision mechanics (vendor docs not fetched), UDC faceted notation, Jira project-key counters (central server by construction, so it fails C1 without a server).

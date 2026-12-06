# Product judgement vs specification writing: role splits in human practice and in multi-agent AI pipelines, and the responsibility inventory of `technical_product_manager`

Kind: research finding; the options matrix at the end is the researcher's inference, and no option in it is a decision. It answers "which duties of the TPM agent are product judgement and which are writing mechanics, and what do human practice and agent pipelines show about separating them" for whoever implements the chosen option or checks why a role option was rejected. Shortened; the fuller text is `git show 6800482:"research_notes/Спецификация и онтология в Kadmos/product_vs_spec_writer_roles.md"`.

Conventions. Path shorthand: `AG/` = `roles/devbox/files/dot_ai/agents/`, `SK/` = `roles/devbox/files/dot_ai/skills/`, `DC/` = `roles/devbox/files/dot_claude/`, all under `/home/user/devbox-setup`. Local citations are `file:line`.
Evidence tags: **[read]** = primary file or page fetched in this session; **[search]** = search-engine summary only, primary page not opened; **[recall]** = background knowledge, NOT verified in this session (the URL given is where the claim should be checked). Which hosts were unreachable: `../../reports/Спецификация и онтология в Kadmos.md § 8` "Что не удалось проверить".
Output formats of the three agents, line by line: `current_agents_and_artifacts.md § 1`.

## A1. What the TPM agent is responsible for today, and which parts are product judgement vs writing mechanics

### Cited Findings
Responsibility inventory (all [read], `AG/technical_product_manager.md`):

| Group | What the file says | Lines | Kind |
|---|---|---|---|
| Discovery / interviewing | Cannot talk to the user: "You run as a subagent without access to `AskUserQuestion`"; pauses and returns an "Interview Required" block the caller relays. Pause points: after research, during drafting, after drafting. Max 7 questions, batched, each with context; categories `PERSONA, GOAL, SCOPE, APPETITE, CONSTRAINT, PRIORITY, EDGE-CASE, FEEDBACK`. Step 3 question set (problem, who, goal, coping today, success, appetite, no-gos, approach, constraints). Step 5 three fixed FEEDBACK questions. | 168-221, 280-303, 410-443 | Judgement: which questions to ask and when to stop. Mechanics: the return block format, categories, resume protocol |
| Problem framing | "Capture the idea", summarise back, identify key assumptions; Problem section: who, goal as end state, how they cope today | 227-232, 316-322 | Judgement |
| Personas and goals | Goal-Directed Design: named personas, goals not tasks, requirements flow from persona goals | 42-49, 343-351 | Judgement (content); persona block format is mechanics |
| Goals and success metrics | Listed as a responsibility ("Success metrics", "Define clear, measurable success criteria") | 63, 527 | Judgement. **No section for metrics exists in the `spec.md` template (313-408)**; the only quantified items are NFR thresholds (384-387) and example rows |
| Strategy / prioritisation | Only: "Push back on scope creep", "Separate must-haves from nice-to-haves using appetite constraints", a `PRIORITY` interview category, "prioritise [questions] by impact on the spec" | 613-614, 205, 211 | Judgement, thin. No roadmap, positioning, business model, RICE/WSJF/Kano/MoSCoW, opportunity mapping |
| Scope and non-goals | Shape Up: rough / solved / bounded; appetite ("We're not estimating — we're constraining"); No-Gos ("NOT deferred, they're out of scope"); Rabbit Holes; complexity smells and three questions before adding a requirement | 25-33, 129-142, 324-330, 389-403 | Judgement |
| Research of alternatives | "MANDATORY" deep research before any specification: market research with WebSearch, alternatives per decision point with pros/cons/"Used by", recommendation with trade-offs accepted | 146-148, 234-278 | Judgement (choice, rationale); `research.md` layout is mechanics |
| Decision recording | Append-only `decisions.md` per session: context, research conducted, alternatives table, decisions made, open items; "Key Decisions & Alternatives" summary inside `spec.md`; log every interview answer | 164, 217-218, 354-361, 485-511, 615 | Mostly mechanics (log format); the decision itself is judgement. Decisions carry no ids |
| Requirement formulation | WHAT not HOW; functional requirements `FR-001` with "Goal served"; NFRs with concrete thresholds; edge cases from the user's perspective; forbidden: algorithms, architecture, schemas, API contracts, technology choices | 53-119, 363-387 | Judgement (what the requirement is, its boundary); numbering and block layout are mechanics |
| Acceptance criteria | Specification by Example: Given/When/Then table rows per FR, including edge and error rows; "Use abstract acceptance criteria" is a DON'T | 35-40, 369-375, 534 | Judgement (which examples); table form is mechanics |
| Document authoring / format mechanics | Three files in `{PROJECT_DIR}`; derives `JIRA_ISSUE`/`BRANCH_NAME` itself with `git branch`/`cut`; "Always create these files if they don't exist"; full `spec.md` template; `<!-- ASSUMPTION: ... -->` tags; user-story shorthand rule; anti-pattern table; decision-log format; British English and file-operation rules by reference to `agent-base-protocol` | 11-19, 150-164, 305-408, 447-481 | Mechanics |
| Handoff | "Produces for: Domain Expert"; completion needs "user approval obtained"; five-part completion summary; "Limitations Acknowledgement" (spec is "a starting point for conversation, not a complete handoff document") | 552-599 | Mechanics, plus one judgement (when the spec is complete) |

- What "technical" covers [read]: the frontmatter problem statement is "Ideas skip the shape-up step and reach engineers as either wireframes or vague vibes" (`AG/technical_product_manager.md:7`); the agent sets NFR thresholds (:60, :384-387), names "Technical gotcha to watch for" under Rabbit Holes (:394), researches "technical blogs, documentation, or standards" (:250), and is told to "Think like an engineer, write like a product person" (:612). Everything on the HOW side is explicitly excluded (:65-74, :539-541). Nothing in the file concerns schedules, cross-team dependencies, releases or delivery tracking, i.e. the Technical *Program* Manager meaning of the acronym is absent.

### Inferences
- Splitting by line count: lines 150-164, 182-203, 254-273, 311-408, 447-511, 552-585 (about 300 lines) are format and protocol; the judgement-bearing rules (three pillars, WHAT/HOW boundary, complexity questions, research-first, DO/DON'T) take about 200 lines. Moving mechanics out would roughly halve the agent (inference from the line ranges above).
- The product judgement the TPM actually exercises is narrow: problem framing, persona goals, scope bounding, choice among researched alternatives, and choice of examples. The owner's option (c) lists "strategy, metrics, prioritisation" — those would be **new** responsibilities, not ones the current agent already has.
- The interview is the TPM's most user-facing duty and the one it is structurally worst placed for: every round costs a subagent return, an orchestrator relay and a resume (inference from :168-221).

### Gaps
- No real `spec.md` produced by this agent was inspected, so how much of the template is used in practice is unknown.

## A2. Where the other agents overlap with the TPM and who already writes specification-like content

→ `current_agents_and_artifacts.md § 1` (what domain_expert and domain_modeller write), `§ 2` (the `config` delivery-unit table, `bdd-spec-writer`), `§ 7` (overlaps); `kadmos_entity_model.md § 3` (CAD-FR-19). The table of six other agents that write specification-like content: `git show 6800482:"research_notes/Спецификация и онтология в Kadmos/product_vs_spec_writer_roles.md"` lines 53–61.

## A3. How artefact ownership is assigned today, what precedent exists for skills carrying shared mechanics, and what the lean profile drops

### Cited Findings
- "an agent's `globs:` frontmatter declares the files it owns, and its `description` the work it covers. When a file you are about to change matches an agent's `globs`, delegate … A new agent with `globs` is picked up without editing these rules" — `DC/CLAUDE_DELEGATION.md` (section "Changes go through the agent that owns them"). [read]
- Agents declaring `globs` (grep `^globs` in `AG/`): `software_engineer_go/python/frontend`, `unit_tests_writer`, `integration_tests_writer_python`, `fuzzing_tests_writer`, `formal_model_writer`, `observability_engineer`. None of the eight agents in scope declares any. [read]
- The hook is registered in `DC/settings.json.j2:492` (`pre_edit_file_ownership_guard.py`); the delegation text says it "denies an engineer's edit" of a test file. [read]
- Direct edits are explicitly allowed for "non-code configuration … Markdown, templates, settings" — `DC/CLAUDE_DELEGATION.md`. [read]
- The dispatch brief is the handoff contract: `User's ask`, `Decisions already made`, `In scope`, `Out of scope`; "The brief carries the user's ask and the decisions already made, nothing more" — `SK/agent-communication/SKILL.md:87-100`. [read]
- A subagent "cannot reach the user"; it returns open items, and "the orchestrator holds the user's context the subagent lac[ks]" — `SK/agent-base-protocol/SKILL.md`, section "Subagents and orchestrators". [read]
- Precedents for a skill carrying shared mechanics [read]:
  - `agent-base-protocol` — `problem: "Every agent would otherwise re-inline the same file-ops, language, and clarification rules, drifting apart over time."` (`SK/agent-base-protocol/SKILL.md` frontmatter).
  - `commit-and-pr-text` — "Writes commit messages and PR/MR titles and descriptions in the repository's own convention" (frontmatter); `jira-text`, `code-comments`, `response-templates` (T1–T4 reply templates), `structured-output` (`problem: "Downstream agents re-parse markdown when a typed JSON contract alongside the primary deliverable would suffice."`), `writing-for-the-reader` (question templates, self-check).
  - `config` skill, "Agent Working Records": one table fixes path, frontmatter, body and lifecycle of vault notes (review rounds, decision logs, feedback) for **every** agent — `SK/config/SKILL.md:91-116`.
  - `config` skill delivery-unit row: decisions and open questions are written by "any agent, per kadmos's skills" — `SK/config/SKILL.md:77`.
- All eight agents list skills in frontmatter (e.g. TPM: `config, writing-for-the-reader, agent-communication, shared-utils, mcp-sequential-thinking, agent-base-protocol, diverge-synthesize-select`, `AG/technical_product_manager.md:6`), so a new skill reaches an agent by adding one name. [read]
- Lean profile: `devbox_ai_lean_exclude.agents` contains `technical_product_manager`, `implementation_planner`, `architect`, `designer`, `doc_updater` (plus engineers, builders and others); it does **not** contain `domain_expert`, `domain_modeller`, `consistency_checker` — `roles/devbox/defaults/main/core.yml:153-174`. Excluded skills include `agent-communication` (:192); `config`, `workflow`, `writing-for-the-reader`, `agent-base-protocol` are not in the list (:190-205). [read]
- In lean mode "no agent owns a file, so edit directly"; a feature goes "`brainstorming` until the user approves a design, then `writing-plans`", both Superpowers skills run in the main session — `DC/CLAUDE_DELEGATION_LEAN.md`. [read]

### Inferences
- On a lean machine the note kind the `config` skill assigns to the TPM (`REQ-NNNNN`) has no deployed writer; domain-expert and domain-modeller remain but their declared upstream is gone. Any design that binds requirement notes to one agent has to say who writes them in lean mode; a skill-borne format survives lean mode, an agent-borne one does not (inference from `core.yml:174` and `SK/config/SKILL.md:73`).
- Vault notes could get mechanical ownership by giving a writer agent `globs` over vault homes (the mechanism is generic), but the vault lives outside the repository on work machines (`SK/config/SKILL.md:39-45` per the sibling note), and the hook's behaviour for paths outside the project was not read.
- The lean profile is itself a deployed instance of "skills in the main session instead of role agents" for the specification step.

### Gaps
- `pre_edit_file_ownership_guard.py` was not read; whether it would match paths in an external vault, or allow several agents to share a glob, is unverified.

## B1. Human role models: who decides, who elicits, who writes, who curates, who owns the glossary

### Cited Findings

Cells join a [search] quotation with [recall] detail; the last column says which part is which. Kept: the rows the options matrix and the inferences below rest on. The rows for SAFe, Torres, Amazon, BABOK, Wiegers & Beatty, Volere, INCOSE / ISO 29148 and data governance: `git show 6800482:"research_notes/Спецификация и онтология в Kadmos/product_vs_spec_writer_roles.md"` lines 119–131.

| Framework | Decides what/why | Elicits | Writes | Curates / maintains | Tag and source |
|---|---|---|---|---|---|
| Scrum Guide 2020 | Product Owner, "one person, not a committee"; accountable for the Product Goal, creating and clearly communicating backlog items, ordering them, and keeping the backlog "transparent, visible and understood" | Not specified | "The Product Owner may do the above work or may delegate the responsibility to others. Regardless, the Product Owner remains accountable." | Product Owner (accountable) | [search] quote returned from [scrumguides.org](https://www.scrumguides.org/scrum-guide.html); "one person, not a committee" is [recall] |
| Scrum.org commentary | PO keeps content and ordering | — | "they may delegate the documentation of Product Backlog items to Developers on the Scrum Team" | — | [search] [scrum.org: who writes product backlog items](https://www.scrum.org/resources/blog/who-writes-product-backlog-items-scrum) |
| SVPG / Cagan | Product manager is responsible for value and business viability; designer for usability; tech lead for feasibility; discovery is done by the three together | The product team itself, in direct customer contact | Prototype rather than a requirements document carries the spec; the PM role is "definitely not about being a backlog administrator" | — | [search] [mindtheproduct: Product is Hard](https://mindtheproduct.com/product-is-hard-by-marty-cagan); the "backlog administrator" wording came from a mirror, not svpg.com; four-risk split is [recall] ([svpg.com](https://www.svpg.com/four-big-risks/)) |
| Shape Up | Betting table (small senior group) decides what gets a cycle; shapers decide the shape | Shapers | The shaper writes the pitch (problem, appetite, solution, rabbit holes, no-gos); shaping is a senior, closed-door activity combining design, technical and business sense; builders define their own tasks; no backlog is maintained | Nobody — pitches not bet on are dropped | [recall] [basecamp.com/shapeup](https://basecamp.com/shapeup); search returned nothing usable. The TPM's own template is this pitch format (`AG/technical_product_manager.md:25-33, 313-403`, [read]) |
| IREB CPRE Foundation | Stakeholders decide; conflicts resolved in negotiation | Requirements engineer | Requirements engineer (four core activities: elicitation, documentation, validation and negotiation, management); "requirements engineer" is a role, often not a job title | Requirements engineer (requirements management: attributes, traceability, versioning, change) | Core activities [search] ([IREB foundation](https://www.ireb.org/en/cpre/foundation), syllabus v3.2.0 valid since 2024-02-26 per [IREB downloads](https://www.ireb.org/en/downloads/)); details [recall] |
| DDD (Evans) | Domain experts are the authority on meaning; developers and experts build the ubiquitous language together | Modellers with domain experts | Whoever models; the language lives in the model and code, a glossary is secondary | Team | [recall]; mirrored locally: "Domain experts (the user) are the authority on language" `AG/domain_modeller.md:112` [read via sibling note] |

- IREB glossary rules (central management, one responsible person): `glossary_ontology_evolution.md § 8`.

### Inferences
- Three stable positions appear: (1) decider writes (Shape Up, Amazon, Cagan) — the writing is treated as part of the thinking; (2) decider is accountable, writing delegated but inside the same team (Scrum, SAFe); (3) a specialist elicits, writes and manages while stakeholders decide (IREB, BABOK, Wiegers, Volere). The current TPM agent is position 1 in philosophy (Shape Up pitch) with position-3 duties (elicit, document, log).
- The glossary is the one artefact for which the RE literature insists on a single named maintainer; locally that maintainer is `domain_modeller`, not the TPM.
- In every framework the role that **manages** the requirement base (traceability, change, versions) is named even where the author is not; the curation duty is treated as separable from deciding content.

### Gaps

## B2. Is "spec writer" ever separate from the product decision-maker, and what do sources say about costs and benefits; arguments for a steward distinct from authors

### Cited Findings
- Scrum allows the split but keeps accountability in one place: "may delegate the responsibility to others. Regardless, the Product Owner remains accountable." — [search] [Scrum Guide](https://www.scrumguides.org/scrum-guide.html).
- Cagan-aligned sources reject the writer-only product role ("not about being a backlog administrator") and describe value and viability as responsibilities that get "outsourced" to others as a failure — [search] [mindtheproduct](https://mindtheproduct.com/product-is-hard-by-marty-cagan).
- Scrum.org's "misunderstood stances of a Product Owner" include the **Clerk** and the **Story Writer** (a PO reduced to taking orders and writing tickets), alongside Project Manager, Subject Matter Expert, Gatekeeper, Manager — [recall] [scrum.org stances](https://www.scrum.org/resources/blog/stances-product-owner).
- "Proxy product owner" (a go-between without decision authority, often a business analyst) is listed among common product-owner mistakes because decisions are delayed and information is lost in relay — [recall] Roman Pichler, [romanpichler.com](https://www.romanpichler.com/blog/avoiding-common-product-owner-mistakes/).
- Specification by Example argues that specifications should be produced collaboratively and warns against analysts writing them alone and handing them over — [recall] Adzic, *Specification by Example* (2011). The TPM file adopts this: "Collaboration over documentation — specs are conversation starters, not handoffs" and anti-pattern "Requirements as handoff | Misunderstandings emerge late" (`AG/technical_product_manager.md:39, 481`) [read].
- Benefits claimed for a dedicated requirements role: uniform requirement form with fit criteria checked at a gateway before admission (Volere Quality Gateway) [recall]; managed attributes, traceability and change control (IREB "requirements management", BABOK "Requirements Life Cycle Management", ISO 29148 requirements management with change management [search for the clause heading]) — sources as in B1.
- IREB's glossary rules: `glossary_ontology_evolution.md § 8`.
- Steward distinct from contributors: OBO Foundry requires a named locus of authority/contact per ontology and maintenance in response to community requests; Gene Ontology separates ontology editors from annotating curators and term requesters — [recall] [obofoundry.org](https://obofoundry.org/principles/fp-000-summary.html), [geneontology.org](https://geneontology.org/docs/contributing-to-go/).

### Inferences
- The cost side attaches to **authority**, not to typing: sources criticise a writer who relays or decides by proxy, not a team member who writes down what the accountable person decided. A split in which the product role keeps the decision and a second party only applies form is the delegation Scrum explicitly permits; a split in which the writer also interviews the user is the proxy pattern the sources criticise.
- The benefit side attaches to **one gate or one maintainer**, not to one author: Volere's gateway, IREB's glossary owner, OBO editors all leave authoring distributed. That maps onto "many writers + one steward/validator" rather than "one writer".
- Kadmos's immutability rule (a note body is frozen once landed, changes are successor notes — sibling note `kadmos_entity_model.md:186-187`) reduces what a steward can do: it cannot fix a note in place, only raise successors or findings. Curation there is closer to auditing than to editing (inference).

### Gaps
- No empirical study was found (or searched for) comparing defect or rework rates with and without a separate requirements author.

## B3. Multi-agent AI software pipelines 2023–2026: role agent or skill/command for the specification step, and the published evidence

### Cited Findings
Role-agent pipelines
- MetaGPT: internally has "product managers / architects / project managers / engineers"; from one line of requirement it outputs "user stories / competitive analysis / requirements / data structures / APIs / documents"; philosophy "Code = SOP(Team)" — [read] [MetaGPT README](https://raw.githubusercontent.com/FoundationAgents/MetaGPT/main/README.md).
- MetaGPT paper (Hong et al., arXiv 2308.00352): roles communicate through structured documents rather than free dialogue, to reduce information distortion along the chain; QA Engineer is a fifth role — [recall] [arXiv 2308.00352](https://arxiv.org/abs/2308.00352).
- BMAD-METHOD v7 (current README; v6.12 is the frozen legacy line): persona agents Mary (clarifies the work), John, Sally and Winston (plan and design), Sofia (slices the work), Amelia (builds and verifies); "Built on the open Agent Skills format"; installed with `npx skills add bmad-code-org/BMAD-METHOD/skills/<module>` — [read] [BMAD README](https://raw.githubusercontent.com/bmad-code-org/BMAD-METHOD/main/README.md).
- In all three BMAD personas, create/update/validate of documents runs through one shared skill, `bmad-facilitate` — [read] same three files. This is a deployed instance of "persona keeps judgement and document types, a shared skill carries the document mechanics".

Command / workflow / skill pipelines
- GitHub Spec Kit: no roles; core commands `/speckit-constitution`, `/speckit-specify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-implement`, `/speckit-converge`; "Define what to build and why, then turn the specification into a plan, tasks, and working code"; clarification, checklists and consistency analysis are steps of the walkthrough; extensions add processes, e.g. an idea-assessment extension with `/speckit-assess-intake, -research, -define, -shape, -decide`; presets "Adapt templates, commands, terminology, or methodology" — [read] [spec-kit README](https://raw.githubusercontent.com/github/spec-kit/main/README.md). Product assessment (intake → decide) is thus an optional process in front of `specify`, separate from the spec-writing command.
- AWS Kiro: per feature `requirements.md` (user stories + acceptance criteria in EARS, "WHEN … THE SYSTEM SHALL …"), `design.md`, `tasks.md` under `.kiro/specs/`; flows Requirements → Design → Tasks or design-first; standing context in steering files `product.md`, `tech.md`, `structure.md` — [search] [kiro.dev specs](https://kiro.dev/docs/specs/), [hackernoon](https://hackernoon.com/the-lean-kiro-setup-that-keeps-ai-coding-tasks-focused). No role agents are described; product context is a steering file read by the one agent.
- OpenSpec: commands `/openspec-explore`, `/openspec-propose`, `/openspec-apply-change`, `/openspec-archive-change`; per change `proposal.md` (why/what), `specs/` (requirements and scenarios), `design.md`, `tasks.md`; live specs in `openspec/specs/`, in-flight changes in `openspec/changes/`, archive updates the specs; no roles defined; "fluid not rigid", "iterative not waterfall" — [read] [OpenSpec README](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/README.md). The "why" (proposal) and the normative spec are separate artefacts written by the same agent.
- Agent OS: "Discover Standards", "Deploy Standards", "Shape Spec", "Index Standards"; "keeps agents aligned in a lightweight system that fits how you already build" — [read] [agent-os README](https://raw.githubusercontent.com/buildermethods/agent-os/main/README.md). The README describes no subagents or roles.
- Superpowers: `brainstorming` "Activates before building anything"; "Small changes get agreed in chat; projects get a written design document a builder could plan from"; then `writing-plans`; subagents appear only for per-task implementation and review; no role agents — [read] [superpowers README](https://raw.githubusercontent.com/obra/superpowers/main/README.md). This is what the local lean profile deploys (A3).

Evidence and positions on role decomposition
- MAST (Cemri et al., "Why Do Multi-Agent LLM Systems Fail?", arXiv 2503.13657): 14 failure modes in 3 categories — (i) specification issues (renamed system design issues in v3), (ii) inter-agent misalignment, (iii) task verification; 7 frameworks (MetaGPT, ChatDev, HyperAgent, OpenManus, AppWorld, Magentic, AG2), 200 traces in later versions (v1: 5 frameworks, 150+ tasks); inter-annotator κ = 0.88 — [search] [arXiv abs](https://arxiv.org/abs/2503.13657), [v3 HTML](https://arxiv.org/html/2503.13657v3). The project repository states "over 1K annotated MAS traces" in its dataset — [read] [MAST README](https://raw.githubusercontent.com/multi-agent-systems-failure-taxonomy/MAST/main/README.md).
- Anthropic, multi-agent research system: "agents typically use about 4× more tokens than chat interactions", multi-agent "about 15× more tokens than chats"; multi-agent "outperformed single-agent Claude Opus 4 by 90.2% on our internal research eval"; "token usage by itself explains 80% of the variance"; suited to "heavy parallelization"; unsuited to "domains that require all agents to share the same context"; "most coding tasks involve fewer truly parallelizable tasks than research"; "Each subagent needs an objective, an output format, guidance on the tools and sources to use, and clear task boundaries"; "Subagents call tools to store their work in external systems, then pass lightweight references back to the coordinator" — [read] [anthropic.com](https://www.anthropic.com/engineering/multi-agent-research-system).
- Cognition, "Don't Build Multi-Agents" (Walden Yan, June 2025): Principle 1 "Share context, and share full agent traces, not just individual messages"; Principle 2 actions carry implicit decisions, and conflicting decisions carry bad results; architectures violating them should be ruled out by default — [search] [cognition.ai](https://cognition.ai/blog/dont-build-multi-agents).

### Inferences
- Pattern over time (inference from the dated sources above): role agents with document hand-offs (2023) → evidence of hand-off and role-adherence failures (MAST 2025, Cognition 2025) → spec-driven tools with one agent and commands (2025) → personas kept as thin skins over shared skills (BMAD v7, 2026). No source read here states this trajectory itself.
- None of the surveyed pipelines has a "spec writer" role that is distinct from the role deciding product content. Where two product-side roles exist (BMAD PM vs PO vs Analyst; VoltAgent product-manager vs business-analyst; Spec Kit assess extension vs specify), the cut is by **altitude or phase** (why/whether → what → slicing into tickets), not by judgement vs writing.
- The nearest thing to a separate steward is a **check** step, not an author: Spec Kit's consistency analysis and converge, OpenSpec's archive (merging deltas into live specs), BMAD's validate mode of `bmad-facilitate`, Superpowers' spec-compliance review.
- Cognition's surviving patterns ("many readers/advisers, one writer") and Anthropic's evaluator-optimizer both fit a read-only curator that reports findings better than several agents writing the same notes concurrently (inference; neither source discusses specification vaults).
- MAST's "fail to ask for clarification" and "disobey role specification" modes bear on a subagent PM that must relay its interview through an orchestrator; the local TPM is exactly such a subagent (A1). This is an analogy, not a measured result for this agent.

### Gaps
- Tessl, Devin/Factory/OpenHands planning roles, CrewAI/AutoGen/LangGraph reference crews, contains-studio/agents, OpenAI's and Google's agent design guides: not fetched; no claims made. ([recall], unverified: OpenAI's "A practical guide to building agents" advises maximising a single agent first and splitting only for complex logic or tool overload; contains-studio groups agents by department including a product department.)
- No benchmark was found that isolates "PM role agent" vs "spec command/skill in a generalist agent" on specification quality.

## B4. The agent-vs-skill criterion, applied descriptively

### Cited Findings
- "Use Skills to teach expertise that any agent can apply"; "use subagents when you need independent task execution with specific tool permissions and context isolation"; table: skills provide "Procedural knowledge", contain "Instructions + code + assets", load "Dynamically, as needed"; subagents provide "Task delegation", contain "Full agent logic", load "When invoked"; "Subagents are specialized AI assistants with their own context windows"; "In Claude Code and the Agent SDK, subagents can access and use Skills just like the main agent" — [read] [claude.com: Skills explained](https://claude.com/blog/skills-explained).
- Skills are an alternative to "fragmented, custom-designed agents for each use case"; they "transform general-purpose agents into specialized agents"; "Building a skill for an agent is like putting together an onboarding guide for a new hire"; three levels of progressive disclosure (name+description preloaded, `SKILL.md` on relevance, linked files on need) — [read] [anthropic.com: Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills).
- Subagents suit work that does not need the full project context ("running them inside the main session adds noise"); a custom subagent is worth defining when "the same kind of subagent keeps getting requested (a security reviewer, a test writer, a docs proofreader)" — [search] [claude.com: subagents in Claude Code](https://claude.com/blog/subagents-in-claude-code).
- Multi-agent pays off with "heavy parallelization", information exceeding one context window, many complex tools; it fits poorly where agents must share context — [read] [anthropic.com multi-agent](https://www.anthropic.com/engineering/multi-agent-research-system).
- Local library uses the same split: agents own artefacts and have tool lists; skills carry "rules shared by all agents" (`SK/agent-base-protocol/SKILL.md`), and the test writers are kept as separate agents precisely because they "have not seen the implementation's reasoning and so do not simply confirm it" (`DC/CLAUDE_DELEGATION_LEAN.md`) — [read].

### Inferences
Applying the published criteria (descriptive, not a recommendation):

| Criterion | "Write a specification note in the vault's format" | "Product judgement" (framing, scope, priorities, metrics) |
|---|---|---|
| Needs its own context window? | No — the content to write is in the author's context; moving it to another agent requires passing it across | Partly — market research is bulky side work that isolates well; the user's intent and answers live in the main conversation |
| Needs its own tool permissions? | No beyond Write/Edit, which most authors have (architect lacks them) | Web search; no special permissions |
| Needs independent judgement / second opinion? | No — it is a format | Yes for challenge (the local `domain_expert` exists to "challenge PM assumptions"); no for the primary decision, which belongs to the user |
| Parallelisable? | Trivially, per note | Research yes; interview no |
| Same procedure needed by several agents? | Yes — at least six writers (§ A2) | No — one stance |
| Published category it resembles | "Procedural knowledge … any agent can apply" → skill | "Specialized assistant" → agent or persona; with BMAD v7 as a precedent for persona-as-skill |

- Cross-note **validation** (ids resolve, links exist, kinds match the contract) is a third thing: deterministic, so by "Building effective agents" ("simplest solution possible") it fits a script or validator before either an agent or a skill. The sibling note records that kadmos delegates validation to a separate tool, Lynkeus (`kadmos_entity_model.md:288`) [read, local].
- Cross-note **curation that needs judgement** (duplicate requirements, contradictory decisions, glossary drift) resembles the evaluator half of evaluator-optimizer and the local `consistency_checker` pattern: read-only, independent context, reports findings.

### Gaps
- The Claude Code documentation pages for skills and subagents (code.claude.com) were not fetched; only Anthropic's blog and engineering posts were.
- No published guidance was found that addresses persona-as-skill vs persona-as-subagent explicitly; BMAD v7 is a practice example, not a rationale.

## B5. What a product-manager agent would own beyond requirement formulation, and which note kinds that implies

### Cited Findings
- The frameworks named in the table's second column (opportunity solution tree, impact mapping, Shape Up, north-star / HEART / OKR / Planguage, RICE / WSJF / MoSCoW, JTBD, assumption mapping, pre-mortem) are cited from [recall]; none was fetched. BMAD v7's analyst documents (`opportunity`, `brief`, `trigger-map`, `business-case`) precede the PM's PRD tree [read]. req42's goal and backlog linkage: `req42_and_requirements_templates.md § 1`.
- Local state [read]: personas and goals — TPM (`AG/technical_product_manager.md:343-351`); assumptions — TPM inline HTML comments (:309) and `domain_expert` table with status and evidence (`AG/domain_expert.md:255-271`); metrics — `domain_expert` Step 7 "Outcome | Why It Matters | Metric | How to Measure | Validation Needed", "Reject vanity metrics" (`AG/domain_expert.md:368-382, 624`); risks — `domain_expert` and `domain_modeller` tables; appetite/no-gos/rabbit holes — TPM; the `config` skill's delivery units name only requirement, invariant, scenario, work stream, decision, open question (`SK/config/SKILL.md:71-77`).

### Inferences
Candidate note kinds a wider PM scope would need, with their linking chain (inference from the frameworks above; kinds not present in `SK/config/SKILL.md:71-77` are marked new):

| Artefact | Framework origin | Links to | Local writer today | In `config` delivery units? |
|---|---|---|---|---|
| Goal / outcome | OST outcome, impact-map goal, OKR objective, req42 business goal | ← metric, ← opportunity/impact | TPM (persona goal, prose) | No (new) |
| Metric (success, guardrail) | north-star, HEART, key result, Planguage | → goal | `domain_expert` | No (new) |
| Persona / actor | Cooper, impact-map actor | → goal | TPM | No (new) |
| Opportunity / problem / impact | OST opportunity, impact, JTBD | → goal; ← requirement | TPM "Problem" prose | No (new) |
| Assumption | assumption mapping, Torres' five types | → opportunity or requirement; ← experiment | TPM (comment), `domain_expert` (table) | No (new) |
| Hypothesis / experiment | OST assumption test | → assumption | none | No (new) |
| Risk / rabbit hole | pre-mortem, Shape Up | → requirement or decision | TPM, DE, DM | No (new) |
| Scope boundary: appetite, no-go | Shape Up | → goal or bet | TPM | No (could be requirements of a kind, or decisions) |
| Prioritisation rationale / bet | RICE, WSJF, MoSCoW, betting table | → requirement(s) | none (TPM: must-have vs nice-to-have only) | Could be a decision note |
| Requirement, scenario, decision, open question | — | chain ends here | TPM / planner / several | Yes |

- A requirement would then carry one upward link ("serves" a goal or opportunity) — the local template already has `**Goal served**:` per FR (`AG/technical_product_manager.md:367`), which is that link in prose form.
- Kadmos decision D-007 ("3–5 cases before abstraction", sibling note `kadmos_entity_model.md:229`) cuts against introducing eight new kinds at once; the count of new kinds is itself a cost of option (c) in its wide form.

### Gaps
- Whether the owner wants strategy/roadmap artefacts in the vault at all is not stated in any file read.

## Options matrix (options from the question plus those the evidence suggests)

### Cited Findings
Local constraints the matrix relies on: § A1, § A3; `current_agents_and_artifacts.md § 3, § 7`. External evidence: § B1–§ B4, with the tags given there. What the design run did with these options: `../Kadmos spec design/05_revised_candidates.md § 3` (arrangements), `../Kadmos spec design/06_acceptance.md § 1.2` (verdicts).

### Inferences
Options (every cell is an inference from the evidence listed; "+" satisfies, "−" works against, "±" depends):

- **(a) Replace the TPM with a more general agent** (one "analyst/specifier" covering product framing, domain validation and note writing; e.g. TPM + domain-expert merged).
- **(b) Drop the TPM for a "spec writer" agent** that turns the conversation or other agents' outputs into notes, with product judgement left to the user and the main session.
- **(c1) Keep a PM agent (judgement, strategy, metrics, prioritisation) + a separate spec-writer/steward agent** that writes or admits all notes.
- **(c2) Keep a PM agent + a shared note-writing skill** loaded by every agent that writes notes.
- **(d) No role agent for specification: a command/skill workflow in the main session** (Spec Kit / OpenSpec / Superpowers style), with subagents only for bulky research.
- **(e) Shared note-writing skill for all authors + a read-only curator agent and/or validator** for cross-note consistency (evaluator pattern; "many advisers, one writer per note").
- **(f) PM as a persona skill** (BMAD v7 style): the product stance is a skill the main session adopts, sharing the note-writing skill; no PM subagent.

| Criterion | (a) general agent | (b) spec writer replaces TPM | (c1) PM + steward agent | (c2) PM + shared skill | (d) command in main session | (e) skill + read-only curator | (f) PM persona skill |
|---|---|---|---|---|---|---|---|
| Product judgement preserved | ± one agent holds framing and challenge; loses the independent "reality check" domain-expert gives today | − judgement has no owner but the user; matches the clerk/story-writer anti-pattern if the writer starts deciding by default | + explicit owner; scope can grow to metrics/priorities | + same | ± lives in the main session's prompt/skill; depth depends on that skill (Superpowers `brainstorming`, Spec Kit assess extension) | orthogonal — combine with c2, d or f | + stance kept, as instructions |
| User interview quality | − still a subagent relaying questions | − writer interviews = proxy pattern; or interview moves to main session | − PM subagent still relays; steward adds no user contact | − PM subagent still relays (unchanged from today) | + direct dialogue, full user context; no relay | orthogonal | + direct dialogue in main session |
| Consistent note form across agents | − other writers (modeller, planner, designer, architect) still need the form | + if **all** notes pass through it; − if other agents also write | + one admitting hand; costs a hop per note | + if every writer loads the skill; form drift possible without a validator | ± form in the command templates; other agents still need it | + skill for form, curator/validator catches drift | + shared skill |
| Hand-offs and information loss | ± fewer agents, larger context | − content must be relayed from whoever decided to the writer (Cognition principle 1; MetaGPT-style document relay) | − adds one hand-off per note kind on top of today's chain | + none added | + fewest | + none added on the write path; findings come back as reports | + fewest |
| Clarity of artefact ownership | + one owner for the early notes | + one writer owns all notes; but decides nothing | ± two owners per note (content vs form) need a stated rule, as Scrum does with "remains accountable" | + author owns the note, per kind (as `SK/config/SKILL.md:71-77` already tabulates) | ± main session owns everything; no per-agent ownership (as in lean mode: "no agent owns a file") | + authors own content, curator owns findings only | ± same as (d) |
| Fit with the lean profile | − unless the general agent is kept in lean | − unless the writer is kept in lean | − two agents to keep or lose | ± skill survives lean; PM agent is currently excluded | + this is what lean already does | + skill survives; `consistency_checker` is already kept in lean (its scope would have to change) | + skills survive lean |
| Tokens / latency | ± one big agent | − extra agent run per writing batch | − most agent runs | ± skill tokens loaded in each writer | + lowest (single context) | − curator runs are extra, but can be periodic | + low |
| Who curates cross-note consistency over time | − nobody, unless added | + the writer, as single curator (IREB-style single maintainer) — limited by note immutability to successors | + the steward | − nobody; needs (e) or a validator | − nobody; Spec Kit adds an analyze/converge step for this | + curator + validator, explicitly | − nobody; needs (e) |
| Migration cost from today's set | high — rewrite and merge two 600-line agents | medium — new agent, delete TPM; interview has to move | high — new agent, new routing rule, rewrite of TPM | low–medium — extract ~300 template lines into a skill, add it to 6+ agents, trim TPM | medium — new command; TPM retired or kept for research only | medium — skill extraction plus re-scoping `consistency_checker` or a new auditor | medium — convert agent to skill; decide what calls it |

- Options combine: (c2)+(e), (d)+(e) and (f)+(e) are coherent pairs; (b) and (c1) differ only in whether a PM agent remains upstream of the writer.
- A further cut the evidence suggests but the question does not list: split the product side by **phase** rather than by judgement/writing — "whether and why" (opportunity, goal, metric, bet) vs "what" (requirements, scenarios) — as BMAD v7 (Analyst / PM / PO), Spec Kit (assess extension / specify) and OpenSpec (proposal / specs) all do.
- The acceptance-criteria question is separable from the TPM question: the `config` skill has already assigned scenarios to a different writer (`bdd-spec-writer`), which does not exist yet.

### Gaps
- No measurement exists for this library of interview quality with the TPM as subagent vs main-session brainstorming; the "−" in the interview row rests on the structural relay and on general hand-off evidence, not on observed failures.
- Token and latency cells are qualitative; no run data from `tmp/behaviour-evals` or Langfuse was consulted.
- Whether kadmos will accept new note kinds (goal, metric, persona, assumption…) is undecided (CAD-FR-19 "proposed" per the sibling note), which bounds how wide a PM agent's durable output can be.

---
name: workflow
description: >
  Agent pipeline, workflow commands, and development modes for the Claude Code agent system.
  Covers slash commands, agent roles, language discussion policy, and key conventions.
  Use when determining which agent or command to use, understanding the pipeline flow,
  or looking up workflow conventions like model selection and agent routing.
problem: "Slash-command routing, agent selection, and model policy fragment without a single reference for the pipeline."
related: [config, agent-communication]
---

# Workflow Reference

This document describes the agent pipeline and workflow commands for projects using the Claude Code agent system.

## Agent Pipeline (Always On)

The agent pipeline is enforced globally for every project. A change to a file that matches an agent's `globs:` frontmatter goes through that agent via the `/techne-*` commands, however small — direct `Edit`/`Write` on such files is not allowed. A new agent that declares `globs:` is routed to without editing these rules. See `USER_AUTHORITY_PROTOCOL.md` §6 for the authoritative rule and the engine adapter for the carve-outs.

Commands do not auto-commit. The main session commits, pushes and opens a PR/MR as part of finishing the task (core §7); subagents do not touch git.

## Directory Structure

```
.claude/
├── CLAUDE.md              # User Authority Protocol (global rules)
├── settings.json          # Permissions, settings, and the `hooks` block (hard enforcement)
├── agents/                # Specialized agent definitions
│   ├── software_engineer_*.md
│   ├── unit_tests_writer_*.md
│   ├── integration_tests_writer_*.md
│   ├── code_reviewer.md            # polyglot: Go, Python, Frontend
│   ├── implementation_planner.md   # stack-agnostic (Go/Python/frontend)
│   ├── api_designer.md
│   ├── database_designer.md
│   ├── designer.md
│   ├── domain_expert.md
│   ├── domain_modeller.md
│   ├── formal_model_writer.md
│   ├── observability_engineer.md
│   ├── technical_product_manager.md
│   ├── agent_builder.md
│   ├── skill_builder.md
│   ├── meta_reviewer.md
│   ├── content_reviewer.md
│   ├── freshness_auditor.md
│   └── consistency_checker.md
├── commands/              # Workflow slash commands (all techne- prefixed)
│   ├── techne-api-design.md
│   ├── techne-audit.md
│   ├── techne-build-agent.md
│   ├── techne-build-skill.md
│   ├── techne-design.md
│   ├── techne-devcontainer.md
│   ├── techne-domain-analysis.md
│   ├── techne-focus.md
│   ├── techne-guide.md
│   ├── techne-implement.md
│   ├── techne-learn.md
│   ├── techne-next.md
│   ├── techne-options.md
│   ├── techne-plan.md
│   ├── techne-review.md
│   ├── techne-schema.md
│   ├── techne-tech-dd.md
│   ├── techne-test.md
│   ├── techne-think.md
│   ├── techne-validate-config.md
│   └── techne-verify.md
├── skills/                # Reusable knowledge modules
└── docs/                  # Historical reference documentation
```

## Workflow Commands

| Command | Description | When to Use |
|---------|-------------|-------------|
| `/techne-domain-analysis` | Validate requirements, challenge assumptions | After spec, before planning |
| `/techne-plan` | Create implementation plan from spec | Before implementation (complex tasks) |
| `/techne-api-design` | Design API contracts (REST/OpenAPI or Protobuf/gRPC) | After planning, before backend and frontend implementation (both sides build against the contract) |
| `/techne-schema` | Design database schema with migrations | After planning, before/alongside backend implementation |
| `/techne-design` | Create UI/UX design spec and design tokens | After spec/domain analysis, before frontend implementation |
| `/techne-implement` | Run SE agent for current task, then the test writer on its change | Start implementation |
| `/techne-test` | Run test writer agent | Tests for code that `/techne-implement` did not just change (it runs the test writer itself) |
| `/techne-review` | Run code reviewer agent | After tests |
| `/techne-build-agent` | Create/validate/refine agents (2-gate pipeline with meta-review) | When adding/modifying agents |
| `/techne-build-skill` | Create/validate/audit/refine skills (2-gate pipeline with meta-review) | When adding/modifying skills |
| `/techne-audit` | Run library-wide freshness and/or consistency audit | After adding agents/skills, periodic maintenance |
| `/techne-validate-config` | Check cross-references, skill existence, frontmatter integrity | After config changes |
| `/techne-verify` | Run pre-PR quality gate (build, typecheck, lint, test, debug scan) | Before `/techne-review` or PR creation |
| `/techne-options` | Generate diverse solution options via DSS (Diverge-Synthesize-Select) | Before design decisions with wide scope |
| `/techne-learn` | Extract a reusable pattern from current session | After solving non-trivial problems |
| `/techne-tech-dd` | Write or continue an initial technical due diligence from a sell-side deck plus public sources (`tech-due-diligence` skill) | When an investor, buyer or board needs to know what a deck shows about the technology and what to check first |

Each command:
- Auto-detects project stack (Go/Python/Frontend/Fullstack)
- Pauses for user confirmation between steps (per-step mode only; an autonomous run does not pause)
- Suggests next step after completion
- For fullstack projects, routes to appropriate agent(s) based on work streams

## Invocation Modes

| Mode | Trigger | Approval Model |
|------|---------|---------------|
| **Per-step** | Individual commands (`/techne-implement`, `/techne-test`, `/techne-review`) | Approve after each agent |
| **Autonomous run** | The user hands over a multi-step job ("do all of it", "report at the end", "decide yourselves") | One hand-over approval; decisions logged; one report at the end |
| **Manual** | Call agents directly by name | Maximum control |

### Autonomous run

Use it when the user hands over a multi-step job and asks not to be consulted step by step. The
reason: every check-in costs the user attention (core preamble), and fresh-context agents that
formalise, build, and verify separately catch more than one agent that does all three.

1. **Steps.** Split the job into steps (milestones). If the user stated a process, it is the
   process: apply it to every step without being reminded (core §0).
2. **Per step, three separate agents**, each launched fresh:
   - **Formaliser** (usually `implementation-planner`, or `domain-modeller` / `api-designer` for
     their artefacts) turns the step into a specification with acceptance criteria. It decides
     design questions itself and records them as decisions with reasons; it lists as blockers only
     items that pass the core's stop list.
   - **Executor** (the matching `software-engineer-*` or other specialist) implements the
     specification and runs the project's checks.
   - **Reviewer** (`code-reviewer`, or the reviewer that fits the artefact) checks the result
     against the specification and the acceptance criteria.
   - **Fix loop:** every finding goes back to a fresh executor, then to a fresh reviewer, under
     *Review–fix loop* below. A finding still open when the loop stops is recorded as an unresolved
     blocker, and the run moves on to steps that do not depend on it.
3. **Open questions are decided inside the run.** For each one the agents raise, the orchestrator:
   (a) derives it from the conversation, the repository, and the user's stated principles; if that
   settles it, records the inference; otherwise (b) generates the candidates, weighs pros and cons
   and synergies, and picks (`diverge-synthesize-select` in its own reasoning); (c) appends an
   entry — step, problem, candidates with pros and cons, comparison, choice, reason — to a decision
   log, a `decisions` working record in the vault (`config` skill, *Agent Working Records*). For a question that passes
   the core's stop list, or an approval-class action the hand-over did not cover, finish every step
   and part that does not depend on it, then stop and raise it.
4. **Report once at the end** (core §6): outcome per step, review verdicts, checks run, the decision
   log's entry titles under "Decisions I made", and — only if something is blocked on the user —
   "What I need from you". No intermediate reports beyond one status line when asked.

## Review–fix loop

The loop between engineer, test writer and reviewer, bounded as the core's section on agents sets
out. These rules make it work in practice.

- **Fix the yardstick before the first round.** Write down the acceptance criteria, what is in and
  out of scope, and the checks that will judge the work (build, tests, review checkpoints). A round
  compares against the previous one only if the checks stay the same; change them only as a logged
  decision with its reason.
- **A defect is proven before it is fixed.** The read-only reviewer gives each defect a test
  scenario and a level; the matching test writer turns it into a test and confirms it fails for the
  stated reason (`agent-communication`, *Proving a Review Finding*). A finding whose test passes
  against the current code is dropped. A test-strength finding names the behaviour or input the
  tests leave unchecked instead; the test writer adds a test for it and reports the case it now
  covers. Only confirmed defects and the non-defect findings go on, each to the owner its file path names
  (`agent-communication`, *Feedback Format*).
- **Each finding is tracked on its own**, with its severity and what closes it: for a defect, the
  confirmed failing test; otherwise the concrete condition the fix must satisfy. A finding closes
  when that test passes or that condition holds on re-review, not when the engineer says so.
- **The engineer fixes in severity order and with substance.** Must fix first, then should fix,
  then consider. A fix changes behaviour or clarity; guards, abstractions or tests added only to
  quiet the reviewer make the code worse.
- **A re-review checks; it does not hunt again.** It looks at the earlier findings and the lines the
  fixes touched. A new finding in code no fix touched needs the reason the earlier review could not
  have seen it, because reviewing unchanged code twice turns up new findings by chance.
- **Stop for the user only on what needs them.** A finding that needs a decision only the user holds
  (scope, a changed requirement, a trade-off between two findings), or two agents undoing each
  other's work, goes to the user with both positions, their evidence, what was tried, and a
  recommended choice. Work that does not depend on the answer continues.
- **Leave a record another session can resume from.** After each round, write that round's note in
  the vault (`config` skill, *Agent Working Records*), linked to the previous round's: the
  acceptance criteria, the round number, the commit reviewed, each finding still open or closed in
  this round with its status, owner and closing test, and the next action. A resuming session checks
  the record against the current tree before trusting it.

## Agent Roster

Specialist agents available via `/techne-*` commands. Each is invoked one-shot for its specific concern. See `agents/` for full definitions.

| Stage | Agent | Produces |
|-------|-------|----------|
| Requirements | `technical_product_manager` | `spec.md` |
| Domain validation | `domain_expert` | `domain_analysis.md` |
| Domain modelling | `domain_modeller` | `domain_model.md` |
| Formal model (before planning, when `tla-plus` §1 says so) | `formal_model_writer` | `model_report.md`, `model_requirements.md`, `formal_model/`, `trace_contract.md` |
| Planning | `implementation_planner` | `plan.md` |
| UI design | `designer` | `design.md` |
| Database design | `database_designer` | `schema_design.md`, migrations |
| API design | `api_designer` | `api_design.md`, `api_spec.yaml` |
| Implementation | `software_engineer_{go,python,frontend}` | source code, `se_{lang}_output.json` |
| Observability | `observability_engineer` | `observability_audit.md`, `observability_design.md` (the instrumentation specification; the engineer implements it), `observability/` (dashboards as Go, rules, promtool tests, runbooks) |
| Unit tests | `unit_tests_writer_{go,python,frontend}` | test files |
| Integration tests | `integration_tests_writer_{go,python}` | test files |
| Review | `code_reviewer` | review report (inline) |

Each stage runs independently via its `/techne-*` command. The user drives the flow by choosing which command to run next, except in an autonomous run, where the orchestrator chains the stages itself.

**Infrastructure agents** (outside the development pipeline):
- **agent_builder** — Creates, validates, and refines agent definitions
- **skill_builder** — Creates, validates, and refines skill modules
- **meta_reviewer** — Adversarial reviewer that challenges builder output against the official prompting guidance of the provider whose model reads the file
- **content_reviewer** — Content substance reviewer that verifies code examples, versions, security, and redundancy
- **freshness_auditor** — Library-wide scanner for outdated versions, deprecated APIs, and best practice drift
- **consistency_checker** — Library-wide scanner for terminology conflicts, broken handoffs, and coverage gaps

**Additional agents** (support roles, invoked by commands or other agents as needed):
- **architect** — System and solution architecture design across stacks
- **build_resolver_go** — Diagnoses and fixes Go build/compile failures
- **database_reviewer** — Reviews schema designs and migrations for correctness and safety
- **doc_updater** — Updates documentation to reflect code and config changes
- **refactor_cleaner** — Performs focused refactoring and dead-code cleanup
- **focus_coach** — Frames and paces a task into micro-steps (drives `/techne-focus`)

### Meta-Pipeline (Infrastructure)

`/techne-build-agent` and `/techne-build-skill` use a 3-gate pipeline for create/refine modes:

```
Builder → GATE 1 (user review) → Meta-Reviewer → GATE 2 (user approve) → Content Reviewer → GATE 3 (user approve)
```

- Gate 1: Builder produces artifact + self-validation + XML artifact block
- Gate 2: Meta-reviewer adversarially challenges against the official prompting guidance of the provider whose model reads the file (structural + discoverability)
- Gate 3: Content reviewer audits substance (code examples, versions, security, redundancy)
- User can `skip-review` at Gate 1 to bypass both meta-review and content review
- User can `skip-content` at Gate 2 to bypass content review only
- Validate/audit modes are single-pass (no meta-review or content review needed)

Grounding references (cached Anthropic docs) are read at the start of every builder operation:
- `skills/agent-builder/references/anthropic-agent-authoring.md`
- `skills/agent-builder/references/anthropic-prompt-engineering.md`
- `skills/skill-builder/references/anthropic-skill-authoring.md`

### Audit Pipeline

`/techne-audit` runs library-wide checks across all agents and skills:

```
/techne-audit           → [Freshness Auditor ‖ Consistency Checker] → merged report
/techne-audit freshness → Freshness Auditor only
/techne-audit consistency → Consistency Checker only
/techne-audit fix       → [Freshness Auditor ‖ Consistency Checker] → route findings to builders
```

- Freshness Auditor (Sonnet): external staleness — versions, deprecated APIs, best practice drift
- Consistency Checker (Sonnet): internal coherence — terminology, handoffs, coverage gaps, duplication
- Fix mode: batches findings per artifact, routes to agent-builder or skill-builder for remediation
- User approves each builder fix before proceeding to the next artifact

## Code Writing & Language Discussion Policy

**Core Principle:** The language skills (`go-engineer`, `python-engineer`, `frontend-engineer`) are the authoritative source for their languages. A question gets an answer; only an approved change gets an implementation (core §1).

### When to Use Language-Specific Agents

| Situation | Examples | Route |
|-----------|----------|-------|
| **Writing code** | Any approved code change, even a small fix | `software-engineer-{lang}` via `/techne-implement` |
| **Design discussions** | "When to use pointers vs values?" | Answer directly, grounded in the `{lang}-engineer` skill and the codebase |
| **Idiom questions** | "What's the Go way to do X?" | Answer directly, as above |
| **Architecture decisions** | "Where should this logic live?" | Answer with a recommendation (`architect` for system-level questions); no code |
| **Pattern selection** | "Which pattern fits?" | Answer with a recommendation; options card only when the user asked for options (core §2) |
| **Best practices** | "Should I use X or Y?" | Answer directly, as above |

A question is not a request to change code: do not dispatch `/techne-implement` for it, and stop after the answer until the user asks for the change.

### Quick Reference

| Task | Agent | Command |
|------|-------|---------|
| **Go code change** | `software-engineer-go` | `/techne-implement` |
| **Python code change** | `software-engineer-python` | `/techne-implement` |
| **Frontend code change** (React, TypeScript, Next.js) | `software-engineer-frontend` | `/techne-implement` |
| **Fullstack feature** | Backend SE + Frontend SE (sequential or parallel, both from the API contract); when run in parallel, the orchestrator reports once after both return (core §6) | `/techne-implement` |
| Unit tests (any stack) | `unit-test-writer` | `/techne-test` |

### Exceptions (Answer Directly)

- General programming concepts (not language-specific)
- Claude Code usage (features, settings)
- Clarifying user requirements that pass the core's stop list
- Trivial typo fixes in comments/strings
- Configuration files (YAML, JSON, TOML)

## Git Workflow

### Branching Model — Island Branches

```
main/master/develop            (default branch — agents never touch)
  ├── PROJ-123_backend         (feature branch — worktree A)
  ├── PROJ-123_frontend        (feature branch — worktree B)
  └── PROJ-456_dashboard       (feature branch — worktree C)
```

Each feature branch is independent. No local merge — integration happens via PR/CI.

**Default branch**: auto-detected by `.claude/bin/git-default-branch`. Override per-repo: `git config --local claude.defaultBranch develop`.

### Branch Lifecycle

1. Command creates feature branch from its base — the default branch or a release branch such as `release-1.18.0` (or uses current)
2. SE agent implements on feature branch (agent never touches git)
3. After each agent run that changed files, and after each review round's note, the main session commits that run alone with the `Agent-Run` trailer (`commit-and-pr-text`) and pushes the feature branch, unless the user said they will commit themselves
4. When the review–fix loop ends, the main session opens the PR/MR against its base, ready for review (or marks the draft ready, where the repository asks for one)
5. Merge belongs to CI and the user; the agent never merges. On a repository owned by the user's personal account it enables auto-merge (merge commit) when opening the PR, if the base branch requires status checks; elsewhere it never enables auto-merge
6. The merge must keep the branch's commits, because their `Agent-Run` trailers are mined for agent evals. On GitLab, turn squash off on the MR the agent opens, since a project that encourages squash ticks it by default: `glab api -X PUT "projects/:id/merge_requests/<iid>" -f squash=false`, then read back `glab api "projects/:id/merge_requests/<iid>" | jq .squash`, which must print `false`. Read the project's merge method too, `glab api "projects/:id" | jq -r .merge_method`: anything but `merge` (`rebase_merge`, `ff`) rewrites the branch's commit ids on merge. Say so in the report and the MR description; the vault notes still find their commits through the run ids of the `Agent-Run` trailers, but a commit id written anywhere else will not resolve on the default branch. Do not change the project's settings: they belong to its maintainers. When the project requires squash (`glab api "projects/:id" | jq -r .squash_option` prints `always`), the setting cannot be changed from the MR: say in the report that the trailers will not reach the default branch. On GitHub the repository settings allow merge commits only, so there is nothing to set on the PR

### Multi-Branch Per Ticket

One Jira ticket can span multiple branches/worktrees:

| Pattern | Example | Base Branch |
|---------|---------|-------------|
| **Independent** | backend + frontend (parallel worktrees) | Default branch |
| **Chained** | db → api → (backend ∥ frontend) | Previous branch via `--from`; backend and frontend both branch from the api branch |
| **Mixed** | api from default, backend and frontend from api | Varies |

Backend and frontend both follow the contract rather than each other, because the contract is the only synchronisation point between the two sides: neither reads or relies on the other's implementation, which changes without notice (core §7; see the `contract-boundary` skill).

### Git Safety Scripts

| Script | Purpose | Called By |
|--------|---------|----------|
| `.claude/bin/git-default-branch` | Detect project's default branch | Commands, `proj wt` |
| `.claude/bin/git_safe_merge.py` | ff-only merge with dependency check (opt-in integration branch) | User (manual) |

### Separation of Concerns

| Actor | Git Operations |
|-------|---------------|
| **Commands** | Branch creation |
| **Main session** | A commit and a push per agent run; the PR/MR at the end of the review–fix loop, with auto-merge on the user's own repositories |
| **SE Agents** | None (code only) |
| **Review Agents** | Read-only (diff, log) |
| **CI and user** | Merge; auto-merge outside the user's own repositories |

### Commit and PR text

Use the `commit-and-pr-text` skill: it reads the repository's own convention from `git log` and
keeps session history and conversation labels out.

## Worktree Parallelism

For working on multiple tasks simultaneously, use git worktrees via `proj wt`:

```bash
proj wt add PROJ-123_backend                          # branch from default branch
proj wt add PROJ-123_frontend --from PROJ-123_api      # chain from another branch
proj wt ls                                             # list worktrees
proj wt status                                         # show all with PR status
proj wt rm PROJ-123_backend                            # remove after merge
proj wt clean                                          # prune all merged worktrees
```

Directory layout: `$AION_AUTOPOIESEON/<project>/<branch-name>/` (sibling of `base/`)

Operate on a worktree from its own cwd (the Claude session is started there), or use `git -C <path>` / absolute paths. Never prepend `cd <path> &&` to a command — see *Shell discipline* in `CLAUDE.md`.

Each worktree gets its own Claude Code session. `proj wt add` automatically:
- Copies `.claude/settings.local.json` to the worktree
- Symlinks `.claude/memory/` for shared downstream knowledge
- Creates the branch from the default branch (or specified base via `--from`)
- Tracks existing remote branches when available

The `WorktreeCreate` hook in `settings.json` delegates to `proj wt`, so `claude --worktree <name>` also follows this layout.

### Parallel Workflow Example

```
Terminal 1:                          Terminal 2:
proj wt add PROJ-123_backend        proj wt add PROJ-123_frontend
claude --cwd $AION_AUTOPOIESEON/p/... claude --cwd $AION_AUTOPOIESEON/p/...
> /techne-implement backend API              > /techne-implement frontend dashboard
> /techne-review                            > /techne-review
proj wt rm PROJ-123_backend          proj wt rm PROJ-123_frontend
```

## Configuration

See `config` skill for configurable paths.

Documentation is organized by Jira issue and branch:
`{PLANS_DIR}/{JIRA_ISSUE}/{BRANCH_NAME}/`

- `spec.md` - Product specification
- `domain_analysis.md` - Domain analysis
- `domain_model.md` - DDD domain model (bounded contexts, aggregates, invariants)
- `model_report.md`, `model_requirements.md`, `trace_contract.md` - Formal model results, questions to the domain owners, trace contract
- `observability_audit.md`, `observability_design.md` - Failure-mode table and signal catalogue
- `plan.md` - Implementation plan
- `api_design.md` - API design rationale and decisions
- `api_spec.yaml` - OpenAPI specification (REST mode)
- `schema_design.md` - Database schema design rationale
- `migrations/` - Database migration files
- `design.md` - UI/UX design specification
- `design_system.tokens.json` - W3C Design Tokens
- `research.md` - Research findings
- `decisions.md` - Decision log

## Task Identification

Branch naming convention: `JIRAPRJ-123_name_of_the_branch`

- `JIRA_ISSUE`: `git branch --show-current | cut -d'_' -f1`
- `BRANCH_NAME`: `git branch --show-current | cut -d'_' -f2-`

## Model Selection Precedence

When invoking agents via commands, the model is determined by this precedence (highest wins):

| Priority | Source | Example |
|----------|--------|---------|
| 1 (highest) | User explicit argument | `/techne-implement sonnet`, `/techne-implement opus` |
| 2 | Agent frontmatter default | See table below |

**Default model philosophy**: Opus is the default for SE agents. Use `/techne-implement sonnet` for cost-sensitive tasks where quality trade-off is acceptable.

**`model` is passed explicitly:**
- The Task tool **inherits the parent conversation's model** when no `model` parameter is given
- Agent frontmatter `model` field defines the agent's **intended** model but does not override inheritance
- Therefore, every command passes `model` explicitly in the Task invocation
- Without explicit `model`, an agent with `model: opus` in frontmatter will run on the parent's model

**How it works:**
- Commands pass the `model` parameter to the `Task` tool — this is the **only reliable** way to set the agent's model
- If user specified model → use that (Priority 1)
- Otherwise → use the agent's frontmatter `model` value (Priority 2) — but you must still pass it explicitly

**Reference — agent frontmatter models:**

| Model | Agents |
|-------|--------|
| `opus` | technical-product-manager, domain-expert, domain-modeller, designer, database-designer, api-designer, architect, agent-builder, skill-builder, meta-reviewer, content-reviewer, code-reviewer, **implementation-planner**, **all software-engineer-\***, observability-engineer, formal-model-writer |
| `sonnet` | unit-test-writer-*, build-resolver-go, refactor-cleaner, doc-updater, database-reviewer, freshness-auditor, consistency-checker |
| `haiku` | Search, grep, file discovery tasks (via `model: "haiku"` in Task tool) |

**Effort parameter guidance** (pass via `max_turns` or prompt hint):

| Model | Effort | Use When |
|-------|--------|----------|
| haiku | low | Search, grep, file discovery tasks |
| sonnet | medium | Test writing, utility agents, cost-sensitive SE tasks |
| opus | high | SE implementation, planners, reviewers |

## Key Conventions

### Common Principles

- **No new dependencies** - Use stdlib and existing project dependencies
- **Follow existing patterns** - Consistency over "better" patterns
- **Comments explain WHY, not WHAT**
- **Backward compatibility** - Never break existing consumers

### Python Standards

- Type hints everywhere with `ruff format` formatting
- Boundary data follows the `schema-first-*` skill deployed on this machine; dataclasses for simple in-process data
- HTTP clients: set timeouts on calls the change makes; add retry logic only where the plan names it (`code-writing-protocols` — Production Necessity: Narrow Definition)
- Exceptions: Specific types, context preserved with `raise from`

### Go Standards

- Follow Effective Go and Go Code Review Comments
- Format with `goimports -local <module-name>` (never `go fmt`)
- Errors: Wrap with context using `fmt.Errorf("...: %w", err)`
- Use `zerolog` for logging (injected, never global)
- Nil safety: Validate at constructor boundaries
- Use testify suites with `s.Require()` assertions

### Frontend Standards (TypeScript + React + Next.js)

- TypeScript strict mode — no `any`, no `as` assertions
- Server Components by default — `'use client'` only for interactivity
- Named exports always (except Next.js page/layout conventions)
- Function declarations for components (not arrow functions)
- Semantic HTML — `<button>`, `<nav>`, `<main>`, never `<div onClick>`
- Accessibility: WCAG AA (current W3C Recommendation), `aria-label` on icon buttons, `alt` on images
- Format with Prettier, lint with ESLint
- State: URL params > Server Components > React Query > useState > Context
- No `useEffect` for derived state or data fetching
- Feature-based project organisation, kebab-case directories

## Working without the agent pipeline

This machine runs the lean set: no agent owns a file, so edit directly and do not route a change
through an implementation pipeline. The Superpowers plugin supplies the working method; follow its skills
instead of inventing a process.

- **Feature or behaviour change:** `brainstorming` until the user approves a design, then
  `writing-plans`, then implement with `test-driven-development`. A fix too small to need a design
  skips straight to the failing test.
- **Bug or unexpected behaviour:** `systematic-debugging` before any fix; the root cause comes
  first, not the first plausible patch.
- **Before saying a change is done:** `verification-before-completion`. Run the project's own
  checks and report their output, not an expectation of it.
- **Tests:** a non-trivial change gets its tests from `unit-test-writer` or
  `integration-tests-writer-go` / `integration-tests-writer-python`, which have not seen the
  implementation's reasoning and so do not simply confirm it. Say so when you skip them.
- **Specs, docs and code disagree:** do not pick a side silently. Run `consistency-checker`
  (spec against code), `statement-checker` (claims against evidence) or `freshness-auditor`
  (stale material), and report the contradictions with a proposal for each.
- **Decisions and reviews:** `adr-*` agents and `fpf-thinking` are available on request, for
  writing or reviewing an ADR; do not start them unprompted.
- **Parallel work:** dispatch subagents only for independent tasks large enough to repay their
  context cost. A change of a few files is done in the main session.
- The agents and commands that are not deployed here (engineers, planners, designers, fuzzing,
  formal models) exist in the repository. If the task truly needs one, say so and ask the user to
  switch this machine to the full set.


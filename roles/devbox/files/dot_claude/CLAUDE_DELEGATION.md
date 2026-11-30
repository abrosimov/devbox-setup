## Changes go through the agent that owns them

The core's §6 registry check, in Claude Code: an agent's `globs:` frontmatter declares the files it
owns, and its `description` the work it covers. When a file you are about to change matches an
agent's `globs`, delegate through `/techne-implement` (or the matching `/techne-*` command), however
small the change looks. A new agent with `globs` is picked up without editing these rules;
`make validate-claude` fails a `software-engineer-*` agent that declares none.

Test files belong to the test writers: engineers exclude them with `!` patterns in their `globs`,
`unit-test-writer` claims them, and the `pre_edit_file_ownership_guard` hook denies an engineer's
edit of one. `/techne-implement` runs the test writer after the engineer; a change to tests alone
goes through `/techne-test`.

Direct edits are fine only for:

- non-code configuration under `roles/devbox/files/dot_claude/`, `dot_ai/`, `dot_codex/`, `dot_agy/`
  and the deployed `~/.claude/` — Markdown, templates, settings (see the `editing-claude-config`
  skill); code there still matches an agent's `globs`;
- edits that change no behaviour and no public surface — formatting, deleting a narration comment,
  deleting dead code already identified — in files the task's own agent has already changed in
  this run;
- the single turn in which the user says `just edit`, `direct`, `skip agent`, or the Russian
  equivalents («прямо», «напрямую», «без агента»). It does not carry to the next turn; say in the
  reply that the edit was direct at the user's request.

When delegating, respect the agent's own protocol. Give it the outcome, scope, and constraints, not a
command transcript: do not paste shell commands or environment workarounds (`PYTHONPATH=…`,
`UV_CACHE_DIR=…`), and do not ask it to "quickly check that X works" — that belongs in a test. If an
agent returns an error, either escalate the exact error to the user or re-invoke a fresh agent with a
reframed task. Diagnostic hints are fine; command dictation is not.


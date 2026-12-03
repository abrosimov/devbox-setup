---
name: lint-discipline
description: Lint discipline rules — fix lint and type-checker findings instead of suppressing them with noqa, nolint, pyrefly or eslint-disable comments; the only allowed suppressions name the error code and carry a WHY or TEMP marker on the same line. Use when a linter or type checker reports a finding, when tempted to suppress one or to write Any or cast, and when configuring ruff, pyrefly, eslint or golangci-lint for a project.
triggers:
  - lint
  - linter
  - noqa
  - nolint
  - eslint-disable
  - ts-ignore
  - type: ignore
  - pyrefly
  - suppress
  - silence
problem: "Agents suppress lint diagnostics with noqa / nolint / eslint-disable rather than fixing the underlying issue."
related: [code-comments, code-writing-protocols]
---

# Lint Discipline

Fix lint and type-checker findings instead of hiding them. A suppression hides the finding from every later reader and from the checker itself, so the defect it marks stays in the code. Two narrow suppression forms are allowed, each with its reason on the same line; every other form is forbidden.

## Fix Order

1. **Fix the code** so the rule passes.
2. **Refactor** to avoid the pattern when the fix is not local.
3. **Use an allowed suppression** (below), and only for the two cases it covers: a value that is genuinely dynamic, or a false positive of the checker itself.
4. **Otherwise, report the finding** to the user with what you tried. The pre-edit guard blocks every other suppression, so an agent has no further step.

## Allowed Suppressions

A suppression is allowed only when it names the exact error code and carries a reason marker on the same line. These forms need no user approval; code review checks every `WHY:` and `TEMP:` instead.

| Case | Form |
|------|------|
| A genuinely dynamic value | `# noqa: ANN401  # WHY: <reason>` or `# pyrefly: ignore[explicit-any]  # WHY: <reason>`; for a cast, `cast(...)  # noqa: TID251  # WHY: <reason>` |
| A false positive of the checker | `# pyrefly: ignore[<code>]  # TEMP: <upstream issue URL>` |

- **`WHY:`** states why no type from the order in `python-engineer` (*Typing*) can describe the value, for example "plugin modules are chosen at run time and share no interface". "Third-party code returns untyped data" is not a reason: parse that data (`python-engineer`, *Parsing Untyped Data*).
- **`TEMP:`** links the upstream issue that reports the false positive. With pyrefly's `unused-ignore` enabled (see the recommended config below), the comment becomes an error once upstream fixes the bug, so it cannot outlive its reason. For that reason an ignore comment never lists `unused-ignore` among its codes.
- Go and TypeScript follow the same rule: name the linter rule (`//nolint:<linter>`, `eslint-disable-next-line <rule>`) and put the marker on the same line. `@ts-ignore` and `@ts-expect-error` name no rule, so they never qualify.

### Forbidden

- Any suppression without an explicit code and a `WHY:` or `TEMP:` marker of the forms above, including `// nolint`, `# noqa`, `# type: ignore`, `# pyrefly: ignore`, `@ts-ignore`, `@ts-expect-error`, `eslint-disable` and `@SuppressWarnings`.
- File- and block-level suppressions (`# pyrefly: ignore-errors`, a file-level `eslint-disable`): they cover lines nobody has reviewed.
- Tools that insert suppressions: `pyrefly suppress` and `pyrefly check --suppress-errors` rewrite every erroring line in the source tree, which produces hundreds of unreviewed suppressions in one command. Fix the errors instead.
- Import errors suppressed from the command line: `pyrefly check --replace-imports-with-any`, `--replace-untyped-imports-with-any`, `--ignore-missing-imports`. As committed `[tool.pyrefly]` keys they are legitimate, because "this dependency ships no type information" is then a reviewable statement; as ad-hoc flags they make a failing type check pass for one invocation and nobody else.
- Removing or weakening linter configuration (`.eslintrc`, `.golangci.yml`, `ruff.toml`, the lint sections of `pyproject.toml`), and `--no-verify` on commits.

**Removing a stale suppression is not suppression.** `pyrefly suppress --remove-unused` and `pyrefly check --remove-unused-ignores` delete ignore comments that no longer suppress anything; nothing blocks them.

### Existing Suppressions

- Leave suppressions you did not add in place, and change one only when you fix the issue it covers.
- When your fix makes a suppression unnecessary, remove the suppression with it.

## Hook Enforcement Chain

Six hooks enforce lint and type discipline:

1. **`pre-edit-lint-guard`** (PreToolUse) blocks an edit whose added lines contain `Any`, `dict[str, object]`, `Mapping[str, object]`, `-> object`, `cast(`, `**kwargs: object` or `**kwargs: Any`, `Callable[...,`, or a skip or xfail marker, unless the line carries a `WHY:` or `TEMP:` suppression of the allowed form. It blocks every other suppression comment, and the TypeScript and Go lazy types (`any`, `interface{}`).
2. **`pre-bash-suppression-guard`** (PreToolUse:Bash) blocks Bash commands that write suppression comments into files through `sed`, `echo`, `perl` and the like, in both spellings of the Python checker comments (with and without the space after the colon).
3. **`pre-bash-toolchain-guard`** (PreToolUse:Bash) blocks tools whose job is to suppress rather than report: `pyrefly suppress`, `pyrefly check --suppress-errors`, and the three `--*imports*` flags that turn an import into `Any`. A command that only removes unused ignores is exempt.
4. **`post-edit-lint`** (PostToolUse, synchronous) runs the linter after every edit and reports findings on the lines the edit touched. Address them before moving on.
5. **`post-edit-typecheck`** (PostToolUse, async) runs the type checker (tsc for TypeScript, pyrefly for Python) after edits.
6. **`stop-lint-gate`** (Stop) runs linters and type checkers on the files the session changed and blocks completion on any finding within 25 lines of a changed line.

Suppressions and lazy types are refused at write time, the Bash routes around that are guarded, and completion waits for clean lint and types near the change, so a suppression or a lazy type has no path into the code.

## Lazy Typing — Blocked Patterns

The `pre-edit-lint-guard` hook blocks lazy typing patterns at write time, the same way it blocks suppressions.

### Python

Which type to write instead, in order, and how to parse untyped data, is in `python-engineer` (*Typing* and *Parsing Untyped Data*). `Any` and `cast` are the last entry of that order and need a `WHY:` suppression (above).

### TypeScript — Never Use `any`

| Blocked | Use Instead |
|---------|-------------|
| `: any` | `: unknown` + type guard, or specific type/interface |
| `as any` | `as SpecificType`, fix the type mismatch |
| `<any>` | `<SpecificType>` generic parameter |

### Go — Never Use `interface{}`

| Blocked | Use Instead |
|---------|-------------|
| `interface{}` | `any` for genuine dynamic, or a concrete type/interface |

## Common Fixes (Instead of Suppressing)

| Lint Rule | Lazy Way | Correct Way |
|-----------|----------|-------------|
| unused variable | `_ = x` or `# noqa: F841` | Remove the variable, restructure logic |
| unused import | `# noqa: F401` | Remove the import; if it is kept for a side effect, report it (fix order, step 4) |
| `any` type (TS) | `// @ts-ignore` | Use `unknown` + type guard or proper typing |
| unchecked error (Go) | `//nolint:errcheck` | Handle the error or use `_ = fn()` with explicit intent |
| many type errors after a refactor | `pyrefly suppress` | Fix them; narrow the run with `pyrefly check --only <error-kind>` to work through one kind at a time |
| untyped third-party import | `pyrefly check --ignore-missing-imports <mod>` | Add the module to `replace-imports-with-any` in `[tool.pyrefly]` so the decision is committed |
| too many arguments | suppress complexity lint | Extract a config/options struct |
| line too long | `# noqa: E501` | Break the line, extract variables |
| missing return type | suppress | Add the return type annotation |

## Recommended Project-Level Linter Config

Configure the project's linters to catch lazy patterns themselves, so the rules hold for every contributor and in CI, not only in sessions that run the hooks.

### Python (`pyproject.toml`)

```toml
[tool.ruff.lint]
extend-select = ["ANN", "TID251"]  # ANN includes ANN401 (explicit Any)

[tool.ruff.lint.flake8-annotations]
allow-star-arg-any = false
suppress-none-returning = true

[tool.ruff.lint.flake8-tidy-imports.banned-api]
"typing.cast".msg = "Use TypeIs, match or a generated type."
"pytest.skip".msg = "Tests never skip; select environment-dependent tests by marker."
"pytest.importorskip".msg = "A missing dependency fails the run."
"pytest.xfail".msg = "Tests never expect failure; land the fix with the test."
"pytest.mark.skip".msg = "Tests never skip; select environment-dependent tests by marker."
"pytest.mark.skipif".msg = "Tests never skip; select environment-dependent tests by marker."
"pytest.mark.xfail".msg = "Tests never expect failure; land the fix with the test."

[tool.pyrefly]
preset = "strict"
# The sanctioned home for "this dependency ships no type information". Listed
# here it is reviewable and applies to everyone; passed as a command-line flag
# it is invisible and applies to one invocation.
replace-imports-with-any = ["untyped_dep", "untyped_dep.*"]

[tool.pyrefly.errors]
explicit-any = true
explicit-any-use = true
no-any-return = true
partially-unknown-type = true
untyped-function-decorator = true
redundant-cast = true
unused-ignore = true  # turns a TEMP suppression into an error once upstream fixes the bug
```

`banned-api` resolves imports and attribute chains, so it also catches `from pytest import mark` followed by `@mark.skip`. pyrefly documents `any-function-decorator = true` as well, but pyrefly 1.5 rejects the key as unknown and refuses the whole configuration; add it once the project's pinned pyrefly accepts it.

### TypeScript (`eslint.config.js`)

```json
{
  "rules": {
    "@typescript-eslint/no-explicit-any": "error",
    "@typescript-eslint/consistent-type-assertions": ["error", { "assertionStyle": "never" }],
    "@typescript-eslint/no-unsafe-argument": "error",
    "@typescript-eslint/no-unsafe-assignment": "error",
    "@typescript-eslint/no-unsafe-call": "error",
    "@typescript-eslint/no-unsafe-member-access": "error",
    "@typescript-eslint/no-unsafe-return": "error",
    "vitest/no-disabled-tests": "error"
  }
}
```

### Go (`.golangci.yml`, golangci-lint v2)

```yaml
version: "2"
linters:
  enable:
    - forcetypeassert
    - forbidigo
    - revive
  settings:
    govet:
      enable:
        - shadow
    revive:
      rules:
        - name: empty-block
    forbidigo:
      forbid:
        - pattern: '^t\.Skip(f|Now)?$'
          msg: "Tests never skip; select environment-dependent tests with a build tag."
```

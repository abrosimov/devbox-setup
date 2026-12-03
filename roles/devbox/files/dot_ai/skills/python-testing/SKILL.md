---
name: python-testing
description: >
  Python testing patterns with pytest, fixtures, mocking, and parametrised tests.
  Use when writing or reviewing Python tests, creating fixtures, setting up mocks,
  or structuring parametrised test cases. Also use when a test seems to need
  skip, skipif or xfail, or when typing test doubles and fixtures.
problem: "Python tests target private methods, string-match exceptions, or duplicate cases instead of parametrising through public API."
related: [python-engineer]
---

# Python Testing Patterns

Idiomatic Python testing with pytest, fixtures, and mocking.

## Structural Rules

- Use class-based test suites (`class TestXxxService`) with fixtures as methods
- Parametrize instead of duplicating test methods
- Check exception types, not string messages (`pytest.raises(SpecificError)`)
- Test through public API — never test private methods directly

## Tests That Discriminate

- When two code paths could produce the expected outcome, assert the one under test (the reason,
  the source), not only the outcome, or change the fixture so only that path can produce it.
- Each reject case in a parametrised set differs from an accepted input in exactly the one key or
  value its id names; a case that changes two things passes a check that tests only one.

## Tests Never Skip or Expect Failure

A skipped or expected-to-fail test reports green while checking nothing, so the defect it was written for ships unnoticed.

- No `pytest.skip`, `pytest.mark.skip`, `pytest.mark.skipif`, `pytest.mark.xfail`, `pytest.xfail` or `pytest.importorskip`. A missing dependency fails the run.
- A test that needs an environment (a database, a network service, a GPU) carries a registered marker and is selected by it (`pytest -m integration`); it is never skipped at run time because the environment is absent.
- A regression test lands together with its fix in the same change: red before the fix, green after it. Never commit it marked as an expected failure to fix later.

## Typed Test Doubles and Fixtures

A test double is typed like what it replaces, so the type checker catches a double that has drifted from the real interface.

- A fake that only raises is annotated `-> NoReturn`.
- Use `create_autospec(real)` rather than a bare `MagicMock`: calls with a wrong signature, and attributes the real object lacks, then fail.
- Fixtures return a `TypedDict` or a dataclass, not `dict[str, object]`.

## What NOT to Test

Do not write tests for type system guarantees:
- Verifying a TypedDict is a dict
- Verifying a dataclass field returns what was set
- Verifying Pydantic accepts valid data

## Bug-Hunting Checklist

For EVERY function, systematically test:

| Category | Test Cases |
|----------|-----------|
| Empty | `""`, `None`, `[]`, `{}` |
| Single | One element, one character |
| Boundary | Max value, exactly at limit |
| Beyond | Limit+1, negative when positive expected |

## Property-Based Tests (Hypothesis)

A rule that must hold for every input of a shape (a round trip, an invariant, a parser that never
crashes) is tested as a property with Hypothesis (`@given` and strategies). Property-based tests are
ordinary unit tests: they live in the usual `test_*.py` files and are written by the unit test
writer. Only a harness that drives a coverage-guided engine over a property (Atheris over
`.hypothesis.fuzz_one_input`) is a fuzzing artefact (`python-fuzzing`). Keep `.hypothesis/`
git-ignored; pin a found regression with `@example`.

## Time: One Clock Per Test

**Every instant in a test derives from one clock.** Either all time is frozen — `time_machine.travel(..., tick=False)` (or `freezegun.freeze_time`) around the test and its fixtures, or a clock injected into the code under test — and literal dates are then safe; or every instant is an offset from one anchor read once (`now = datetime.now(UTC)` in a fixture). The defect is the mix: a literal `datetime(2026, 11, 2, ...)` next to a fixture, TTL, expiry or "last N days" window that reads the real clock passes until the calendar moves the literal outside that window.

- Freeze or anchor in the fixture, not only in the test body, so fixtures and test share the clock.
- Instants on a boundary (minute, bucket, day) are the anchor truncated and offset, not a copied wall-clock time.
- Time-relative behaviour gets a boundary case: just inside and just outside the window or TTL.
- Use aware datetimes in UTC; never compare against naive `datetime.now()` or strings formatted in the local zone.

Ask of every test: would it pass unchanged in a month, at 23:59:59, on 31 December, under `TZ=Asia/Tokyo`?

## Project Tooling

Detect and use correct runner:

| Files Found | Run Tests With |
|-------------|----------------|
| `uv.lock` | `uv run pytest` |
| `poetry.lock` | `poetry run pytest` |
| `requirements.txt` only | `pytest` |

## Checklist Before Completion

- [ ] All public functions have tests
- [ ] All error paths are tested (every `raise`)
- [ ] Parametrized tests used where appropriate
- [ ] Mocks verify call expectations
- [ ] Edge cases covered (None, empty, boundary)
- [ ] Async code tested with `@pytest.mark.asyncio`
- [ ] No tests for type system guarantees
- [ ] Exception types tested, not string messages
- [ ] No skip, skipif, xfail or importorskip; environment-dependent tests are selected by marker
- [ ] Test doubles typed like what they replace (`create_autospec`, `-> NoReturn` for raising fakes); fixtures return TypedDicts or dataclasses
- [ ] One clock per test: no literal date next to fixtures, TTLs or windows that read the real clock; time-relative behaviour has a boundary case
- [ ] Tests pass: `[uv run] pytest`
- [ ] Coverage checked: `[uv run] pytest --cov=src`

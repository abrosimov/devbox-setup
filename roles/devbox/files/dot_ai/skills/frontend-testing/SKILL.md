---
name: frontend-testing
description: Frontend testing with React Testing Library, Vitest, user-event, and MSW. Use when writing frontend tests, mocking API calls, testing React components or hooks, choosing query strategies (getByRole vs getByTestId), or deciding unit vs e2e.
problem: "Frontend tests target implementation details, use fragile queries, or mix unit/e2e scope without a query-priority contract."
related: [frontend-engineer, playwright-e2e]
---

# Frontend Testing Reference

Test behaviour visible to users, not implementation details. Prefer integration tests (component + hooks + context + API mocking via MSW) over isolated unit tests.

Co-locate test files next to source: `user-card.tsx` / `user-card.test.tsx`.

## Tests Never Skip or Expect Failure

A skipped test reports green while proving nothing, and an expected failure hides the day the
behaviour changes. So no `test.skip`, `it.skip`, `describe.skip` or `test.fails`, and no Playwright
`test.skip()` or `test.fixme()`. A test that needs an
environment (a real backend, a browser channel) lives in a file or project the runner selects by
configuration or tag (a Vitest project, a Playwright `--grep @tag`), where it must pass; it never
skips itself at run time. A regression test goes red then green with its fix, in the same change.
ESLint `vitest/no-disabled-tests` and `playwright/no-skipped-test` reject these, and the pre-edit
hook rejects them before they are written.

---

## Unit / Integration Tests (React Testing Library + Vitest)

### Query Priority

1. **`getByRole`** — buttons, links, headings, form elements with accessible names
2. **`getByLabelText`** — form inputs associated with labels
3. **`getByPlaceholder`** — inputs without visible labels
4. **`getByText`** — non-interactive text content
5. **`getByTestId`** — structural containers, or when accessible queries are ambiguous

### When `getByTestId` Is the Right Choice

The rule "prefer accessible queries" applies to **single-instance elements**. In contexts with repeated elements, `getByTestId` on the **container** is often better:

```tsx
// Component: each row has a generic "Edit" button
<div data-testid={`user-row-${user.id}`}>
  <span>{user.name}</span>
  <button aria-label={`Edit ${user.name}`}>Edit</button>
</div>

// Test: scope to the container, then use accessible query within
const row = screen.getByTestId(`user-row-${userId}`);
const editButton = within(row).getByRole("button", { name: /edit/i });
```

### `within()` for Scoped Queries

Always scope queries when testing components that render lists or repeated sections:

```typescript
import { within } from "@testing-library/react";

// BAD: page-level query in list context
screen.getByRole("button", { name: "Delete" }); // throws if multiple

// GOOD: scope to the specific item
const card = screen.getByTestId("item-card-42");
within(card).getByRole("button", { name: "Delete" });
```

### User Events

Always use `@testing-library/user-event` over `fireEvent`:

```typescript
import userEvent from "@testing-library/user-event";
const user = userEvent.setup();

await user.click(button);
await user.type(input, "text");
await user.keyboard("{Enter}");
```

### API Mocking (MSW)

```typescript
import { http, HttpResponse } from "msw";
import { server } from "../mocks/server";

test("shows user list", async () => {
  server.use(
    http.get("/api/users", () =>
      HttpResponse.json([{ id: 1, name: "Alice" }])
    )
  );
  render(<UserList />);
  await screen.findByText("Alice");
});
```

### Time: One Clock Per Test

**Every instant in a test derives from one clock.** Either the clock is fake for the whole test — `vi.useFakeTimers()` plus `vi.setSystemTime(...)` in `beforeEach`, restored with `vi.useRealTimers()` in `afterEach` — and literal dates are then safe; or every instant is an offset from one `Date.now()` read once. The defect is the mix: a literal `new Date("2026-11-02")` in fixtures or MSW handlers next to code rendering "2 days ago", expiry badges or "last 7 days" filters against the real clock passes until the calendar moves.

- Fake timers with `userEvent` need `userEvent.setup({ advanceTimers: vi.advanceTimersByTime })`, or interactions hang.
- Assert dates rendered in a fixed zone and locale (pass `timeZone` / `locale`, or set `TZ=UTC` in the test config), never in whatever the runner's machine uses.
- Time-relative UI gets a boundary case: just inside and just outside the threshold.

### Property-Based Tests (fast-check)

A rule that must hold for every input of a shape (a parser, a formatter round trip, a reducer
invariant) is tested as a property with fast-check: `fc.assert(fc.property(...))`, or `test.prop`
from `@fast-check/vitest`. Property-based tests are ordinary unit tests: they live in the
co-located `*.test.ts(x)` files and are written by the unit test writer. A Jazzer.js `*.fuzz.js` or
`*.fuzz.ts` file is a fuzzing artefact, not a unit test.

---

## E2E Tests (Playwright)

For Playwright `.spec.ts` file patterns, see the `playwright-e2e` skill. Key differences from RTL:

| Concern | RTL (unit/integration) | Playwright (e2e) |
|---------|----------------------|-----------------|
| Scoping | `within(container)` | `locator.filter()` / `locator.getByRole()` |
| Navigation | Not applicable | Must `waitForURL` after SPA navigation |
| Strict mode | Throws on multiple matches | Throws on multiple matches |
| Fix for lists | `within()` + `getByTestId` container | Row `.filter({ hasText })` or scoped locator |
| Async | `findBy*` / `waitFor()` | Auto-wait built in; use `expect().toBeVisible()` |

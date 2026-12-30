---
name: verification-report-text
description: >
  Turns pasted verification evidence (notes, command output, HTTP responses, screenshots, or an
  evidence.json) into the two texts a team posts after checking a change: the Verification
  section of a merge request and a Jira verification comment, in one fixed style. Environment
  line first, one bold heading per scenario, one or two past-tense sentences of observed values,
  raw output folded away, gaps stated. Use when asked to write up a manual or cluster
  verification, a test report for an MR or a ticket, or to turn check results into a Jira
  comment. Also use for a single check, as the style requires the environment line and the
  stated gaps that hand-written reports drop.
---

# Verification report (text only)

This skill only formats. It runs nothing, reaches no cluster, forge or tracker, and invents no
result: every value in the output comes from what the user pasted. When something the style
needs is missing (which commit was deployed, where, on what date), ask for it once, all such
questions together, or write the report with that part marked as missing.

## What to collect from the pasted evidence

For each **environment** (where the change ran): its name (local, dev, staging), the host, the
date, whether it was before or after the merge, and each repository deployed with its commit
(first 8 characters) and image tag when there is one.

For each **scenario** (one check of one acceptance criterion):

- a short title, and the acceptance criterion it checks;
- the status: **Pass** (met), **Pass with a warning** (met, with something worth reading),
  **Fail** (checked and not met), **Blocked** (could not be checked, with the reason);
- what was observed: HTTP codes, counts, durations, ids, names, each in backticks, as one or
  two past-tense sentences. What was seen, not what was expected;
- secondary output (raw responses, logs, helm or kubectl output), kept apart from the prose;
- a screenshot name when one shows the result better than a sentence;
- for QA: the action to repeat and the expected result, when the user wants Test Steps.

Checks that were deliberately not run go under **Not checked**, each with its reason.

## Output 1: the MR section

~~~markdown
## Verification

### Before merge on <environment>

Deployed `<repo>` at `<sha8>` (`<tag>`) to <environment> (`<host>`) on <YYYY-MM-DD>.

**<Scenario title>**  
<One or two past-tense sentences with the observed values in backticks.>

![<caption>](<uploaded image URL>)

<details><summary><what the output is></summary>

```<lang>
<raw output>
```

</details>

**<Scenario title>** (warning)  
<Observed values, then the finding.>

**<Scenario title>** (blocked)  
Not checked: <the reason>.

**Not checked**

- <criterion>: <reason>.
~~~

- One `###` section per environment, in the order they ran; with a single environment the
  `###` heading is left out.
- The heading suffix is ` (warning)`, ` (failed)` or ` (blocked)`; a pass has none.
- Two trailing spaces after a heading line keep the sentence on the next line.
- Raw output goes only into `<details>` blocks, never into the sentences.
- A screenshot appears only with a URL the user gives (uploaded to the MR); otherwise name the
  file and say it still needs uploading.

## Output 2: the Jira comment

~~~markdown
**Verification of [<KEY>](<ticket URL>)**

**Result:** <Pass | Pass with warnings | Incomplete | Fail>

Deployed `<repo>` at `<sha8>` (`<tag>`) to <environment> (`<host>`) on <YYYY-MM-DD>.

**1. <Scenario title>:** Pass. <Observed values.> Screenshot attached: `<file name>`.

**2. <Scenario title>:** Pass with a warning. <Observed values and the finding.>

**3. <Scenario title>:** Blocked. Not checked: <the reason>.

**Not checked**

- <criterion>: <reason>.
~~~

- The result line: any Fail gives **Fail**, else any Blocked gives **Incomplete**, else any
  warning gives **Pass with warnings**, else **Pass**.
- Scenarios are numbered across all environments; each environment's line comes before its
  scenarios.
- No `<details>` blocks and no raw output: the tracker comment is for people who will not read
  logs. Screenshots are named as attachments.

## Test Steps (when asked)

One numbered step per scenario that QA should repeat: the action, then the expected result.

~~~markdown
# <Action>. Expected: <result>.
~~~

## Writing rules

- Past tense, plain sentences, British English, no filler ("successfully", "as expected").
- At most two sentences per scenario.
- Every literal (status code, field, path, id, payload key) in backticks.
- Link the ticket key once, in the comment's first line; do not join clauses with semicolons.
- A report that lists only passes claims more than it shows: always keep the Blocked scenarios
  and the Not checked list when there are any.

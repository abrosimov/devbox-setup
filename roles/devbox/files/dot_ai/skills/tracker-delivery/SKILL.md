---
name: tracker-delivery
description: >
  Updates the Jira ticket of a delivery run only after the user's publish word: drafts the Test
  Steps field from the verification evidence and takes the verification comment from
  verification-report, checks both with the jira-text checker, shows them, waits for the exact
  publish word from the delivery profile, then posts the screenshots, the field, the comment and
  the transition through the Atlassian MCP. A hook denies every Atlassian write to the ticket
  until the approval matches the drafts. Use when a run reaches the tracker stage, when a
  verification must be reported in Jira, or when a ticket must move to testing after delivery.
  Also use for a one-line tracker update of a run, as the publish gate blocks any write without it.
problem: "Tracker updates were posted before the user had read them, and Test Steps were left as the template."
related: [verification-report, ticket-delivery, jira-text, delivery-profile]
---

# Tracker delivery

Nothing reaches Jira before the user has seen the drafts and answered with the profile's
`publish_word`, alone, as the whole message. That is enforced, not requested: the hook
`delivery_publish_gate.py` records the approval on that exact message and denies
`addOrEditJiraIssueComment`, `editJiraIssue`, `transitionJiraIssue`, `executeWrite` and
`createJiraIssue` for the ticket until an approval newer than the drafts exists and the draft
files still match what was approved. An edit after the approval needs a new draft and a new
word. The approval is stored outside the vault, where the session cannot write it.

`<dir>` is the directory of this `SKILL.md` (`${CLAUDE_SKILL_DIR}` in Claude Code).

## Steps

1. **Evidence and report exist.** `<ticket-dir>/delivery/evidence/evidence.json` and
   `report.jira.md` rendered from it (`verification-report`). Scenarios that QA should repeat
   carry `action` and `expected`: they become the Test Steps.
2. **Draft.**
   ```bash
   uv run --script <dir>/scripts/tracker_payload.py draft KEY --session-id ${CLAUDE_SESSION_ID}
   ```
   Writes `test-steps.jira.md`, runs the `jira-text` checker on both drafts (exit 1 and nothing
   recorded when it finds anything), records them in `publish-gate.json` and prints them.
   The session id binds the approval to this session.
3. **Show the drafts** to the user in the artefact language, the chat around them in the chat
   language, and say that they are posted only after the exact publish word. Then stop and wait.
4. **After the word:** the hook answers with "Publish approval recorded for KEY". Print the
   calls and make them in order:
   ```bash
   uv run --script <dir>/scripts/tracker_payload.py payloads KEY
   ```
   - each screenshot: `executeWrite` `uploadAttachmentToJiraIssue` with `filePath`, run the
     returned `uploadCommand`, then the same call with the `fileId`;
   - `editJiraIssue` setting the profile's Test Steps field;
   - `addOrEditJiraIssueComment` with the verification comment;
   - `transitionJiraIssue` with `targetStatus` set to the profile's `publish_transition` status.
5. **Record it:** `tracker_payload.py published KEY`. The run's gate G3 then reads `published`.

`payloads --dry-run` prints the same calls without the approval, to show what would be sent.

## When the gate blocks

- "has tracker drafts ... has not approved": show the drafts and wait; never ask the user to
  type the word, and never phrase a question so the word is its natural answer.
- "draft files changed after they were recorded": run `draft` again and show the new text.
- "delivery state cannot be read": a profile or a `publish-gate.json` does not parse; fix it, do
  not work around the hook.

## Exit status

`tracker_payload.py`: 0 done, 1 checker findings in a draft, 2 missing profile, ticket folder,
evidence or report, 3 drafts not recorded or not approved.

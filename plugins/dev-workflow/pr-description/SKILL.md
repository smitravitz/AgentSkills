---
name: pr-description
description: "Write a pull request title and description from the branch's commits and diff: short bullets, no headings, optional footer, all configurable. Use when the user asks for a PR description, PR text, a PR summary or a PR title."
---

# pr-description

Write the description as text for the user to paste. Do not open, edit or comment on a pull request unless the user asks for that too.

## Settings

Defaults below. A setting given by the user, or in the repository's agent files, wins.

| Setting | Default |
|---|---|
| Bullets | 5 (fewer when the change is smaller; never pad) |
| Headings | none |
| Summary line above the bullets | none |
| Footer | none; when set, one plain-text line after a blank line |
| Issue links | `Closes #N` as the last bullet when the branch or commits name an issue |

If the repository has a pull request template (`.github/pull_request_template.md` or `.github/PULL_REQUEST_TEMPLATE/`), fill in its headings instead of the bullet format, and skip any section that asks for secrets, credentials or internal hostnames.

## Gather, cheaply

1. Find the base branch (the default branch unless the user says otherwise).
2. `git log --oneline <base>..HEAD` and `git diff --stat <base>...HEAD`.
3. Read diff hunks only where the commit messages and file names leave the change unclear.

## Write

- **Title:** imperative, at most about 60 characters, naming the change ("Add CSV export to reports").
- **Bullets:** the most important change first; then other changes, grouped by purpose rather than by file; then how it was verified (tests run, manual check); then anything a reviewer must know (breaking change, migration, follow-up). One idea per bullet, about 20 words or fewer.
- Describe what changed and why, not how the work went. No filler ("This PR…"), no praise, no emoji unless the repository uses them.
- Never include links to AI chat sessions or session ids.

## Output

The title on its own line, then the description in one fenced code block so it pastes cleanly.

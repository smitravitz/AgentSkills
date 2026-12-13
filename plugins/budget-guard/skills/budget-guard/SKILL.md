---
name: budget-guard
description: "Cut the cost of agent work: fewer model calls, a smaller conversation, the cheapest adequate model, exact changes. Use when the user wants to save tokens, credits or premium requests, or asks for a minimal or targeted fix."
---

# budget-guard

Every model call re-sends the whole conversation, so cost is roughly calls × conversation size, plus the reply. Cut calls first, then size. Loading this skill is itself a call: for every session, prefer the always-on block in `references/always-on.md`.

## Fewer calls

1. **Plan the calls before the first one.** A small fix needs about three: locate, change and verify, report.
2. **Locate in one call.** Search with line numbers and context (`grep -rn -C3 PATTERN .`) instead of listing folders and opening files one by one. Put independent searches or reads in the same step.
3. **Edit from what the search showed.** Don't open a file first when the lines to change are already in view.
4. **Change and verify in one call** when nothing between them needs judgment: for a unique one-line replacement, `sed -i 's/old/new/' FILE && python3 -m unittest tests/test_x.py`. Run the test file that covers the change, by path; don't guess test names or run slow or unrelated suites.
5. **Never repeat what succeeded.** No re-reading an edited file, re-running a passing check, or confirming twice.

## Smaller conversation

6. **Short tool output.** Quiet flags, `| tail -n 20`, `grep -m 5`. Never print a whole log or file.
7. **One task per conversation.** When a task ends or the conversation grows long, start a new one; carry state over with a handoff note (the handoff-note skill) instead of the old conversation.
8. **Refer to files by path.** Don't paste file contents or large output into the conversation.

## Cheapest adequate model

9. If the task is routine (a typo, a config value, a rename, a one-line fix) and a large model is running, say so in one line at the start: a smaller model would do. Only the user can switch.

## Scope and reply

10. Change only what the request needs; mention other problems in one line. At an ambiguous edge (over vs at-or-over, inclusive dates), take the obvious reading and ask in one line.
11. Reply with the change (file:line), how it was verified, and any decision for the user, one line each.

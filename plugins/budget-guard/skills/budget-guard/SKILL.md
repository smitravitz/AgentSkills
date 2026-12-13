---
name: budget-guard
description: "Keep agent work cheap and on target: exact changes, narrow checks, short replies. Use when the user wants a minimal or targeted fix, to save tokens or credits, or says \"just fix X\"."
---

# budget-guard

1. **Target.** Change only what the request needs. Mention other problems in one line; don't fix them. No side-effect cleanup (caches, formatting, renames).
2. **Ask at boundaries.** When the request is ambiguous at an edge (over vs at-or-over, inclusive dates, empty input), make the obvious choice and ask in one line, rather than guess silently.
3. **Calls.** Make a call only if its result can change the next step. Search, then read ranges; never re-read what was just edited; filter long output at the source (`grep`, `tail`).
4. **Verify once, narrowly.** Run the test file that covers the change, by path; don't guess test names, and don't run slow or unrelated suites.
5. **Reply.** The change (file:line), how it was verified, and any decision the user must make, each in one line. No narration, recap of the diff, or list of what was not the cause.

For the same rules in every session without loading a skill, paste `references/always-on.md` into the agent's standing instructions.

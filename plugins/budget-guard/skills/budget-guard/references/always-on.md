# Always-on budget rules

The budget-guard rules for standing instructions (an `AGENTS.md` file, a project instructions file, or a tool's personal instructions). About 120 words, with no skill load or extra read.

```markdown
## Budget
- Make exactly the change asked. Note other problems in one line; don't fix them. No side-effect cleanup.
- When the request is ambiguous at an edge (over vs at-or-over, inclusive dates, empty input), make the obvious choice and ask in one line.
- Make a tool call only if its result can change the next step. Read file ranges, not whole files. Don't re-read files just edited.
- Verify once: run the test file that covers the change, by path. Don't guess test names or run slow or unrelated suites.
- Filter noisy output at the source. Don't paste large output back.
- Reply with the change (file:line), how it was verified, and any decision the user must make. No narration or recap.
```

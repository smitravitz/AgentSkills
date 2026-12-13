# Always-on budget rules

A compact version of budget-guard for standing instructions (an `AGENTS.md` file, a project instructions file, or a tool's personal instructions). It costs a few dozen tokens per session instead of a skill load.

```markdown
## Budget
- Make exactly the change asked. Note other problems in one line at the end; don't fix them.
- Spend a tool call only if its result can change the next step. Read file ranges, not whole files. Don't re-read files just edited.
- Run the narrowest check that proves the change. Never rerun an unchanged command, poll or sleep.
- Filter noisy output at the source. Don't paste large output back.
- If two attempts on one hypothesis fail, stop and report.
- Reply with what changed, where, and how it was verified. No narration or recap.
```

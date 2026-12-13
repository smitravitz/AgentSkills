# Always-on budget rules

The budget-guard rules for standing instructions: an `AGENTS.md` file, `.github/copilot-instructions.md`, a project instructions file, or a tool's personal instructions. They cost about 180 words per call and load the skill only when its scripts would save calls.

```markdown
## Budget
Every model call re-sends the whole conversation. Let local scripts do every step that needs no judgment; the model reads only their short result.
- Something that used to work is broken and a good commit is known: load the budget-guard skill, run its bisect script with the failing check, and read only the focus pack it writes.
- Large repository (about 500 files or more): find code with the budget-guard code index (def, refs, outline, show), not repeated searches and whole-file reads.
- A loop of mechanical steps: write one script that runs it and prints at most 20 lines. Long or machine-specific runs: give the user the command.
- Short tool output (quiet flags, `tail -n 20`). Batch independent reads. Never repeat what succeeded.
- Run the test that covers the change, by path; not slow or unrelated suites.
- Change only what was asked; note other problems in one line. At an ambiguous edge, ask in one line.
- Reply: change (file:line), how verified, decisions for the user. One line each.
```

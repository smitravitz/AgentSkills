# Always-on budget rules

The budget-guard rules for standing instructions: an `AGENTS.md` file, `.github/copilot-instructions.md`, a project instructions file, or a tool's personal instructions. They cost about 150 words per call and, unlike the skill, no extra call to load.

```markdown
## Budget
Every model call re-sends the whole conversation: make fewer calls, keep the conversation small.
- Plan the calls first; a small fix needs about three: locate, change and verify, report.
- Locate in one call: `grep -rn -C3 PATTERN .`, not folder listings and file-by-file reads. Batch independent reads.
- Edit from what the search showed; don't open the file first when the lines are already in view.
- Change and verify in one call when nothing between needs judgment (`sed -i ... && <test file by path>`). No guessed test names, slow or unrelated suites.
- Never repeat what succeeded: no re-reads, re-runs or double checks.
- Short tool output (quiet flags, `tail -n 20`). Refer to files by path; never paste them.
- One task per conversation; start a new one with a handoff note when it grows long.
- Routine task on a large model: say in one line that a smaller model would do.
- Change only what was asked; note other problems in one line. At an ambiguous edge, ask in one line.
- Reply: change (file:line), how verified, decisions for the user. One line each.
```

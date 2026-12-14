# Always-on rules

Paste the block below into standing instructions (`AGENTS.md`, `.github/copilot-instructions.md`, a project instructions file, or a tool's personal instructions). It costs about 250 words per call and no extra call to load. Keep it unchanged once a session starts: editing standing instructions mid-session discards the prompt cache. The bisect lines are the benchmarked rules from bisect-and-index.

```markdown
## Budget
Each model call re-sends the whole conversation; turns, cache misses and reasoning tokens drive cost.
- Start: if `docs/agent-context/` exists, run `python3 tools/ledger_check.py docs/agent-context`, read its INDEX.md and only the files the task needs. Never retry what `ruled-out.md` lists.
- Batch independent reads and commands. Script any repeated mechanical step and print at most 20 lines. Never re-run what succeeded.
- Plan multi-step work before editing. After two failed attempts on one hypothesis, stop and re-plan.
- Regression with a known-good commit and an error that doesn't name the cause: in one call run
  `git bisect start HEAD <good> && git bisect run env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX="$(mktemp -d)" <test command> 2>&1 | grep -m1 -A12 'is the first'; git bisect reset`
  then read only `git show <sha>`. Exit 125 skips untestable commits.
- Cross-component fault: check data at the midpoint boundary of the failing path before reading more code.
- Delegate bulk searches and log triage to a cheaper sub-agent that returns a short answer; do small lookups directly.
- Record each confirmed cause, rejected approach and invariant in the ledger when reached.
- Change only what was asked; note other problems in one line. Reply: cause, fix (file:line), how verified.
```

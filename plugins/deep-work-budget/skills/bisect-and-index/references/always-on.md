# Always-on budget rules

The part of bisect-and-index that saves the most: paste the block into standing instructions (an `AGENTS.md` file, `.github/copilot-instructions.md`, a project instructions file, or a tool's personal instructions). It costs about 200 words per call and no extra call to load, which matters because each model call re-sends the whole conversation.

```markdown
## Budget
Each model call re-sends the whole conversation, so the number of calls drives cost. Let local commands do every step that needs no judgment.
- Regression with a known-good commit or tag, and an error that doesn't name the cause: don't read the commit log or open files first. In one call run
  `git bisect start HEAD <good> && git bisect run <test command> 2>&1 | grep -m1 -A12 'is the first'; git bisect reset`
  Then read `git show <sha>` (only the source files it lists, if the commit is large), and fix and re-run the test in one call.
- Python under bisect: prefix the test command with `env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX="$(mktemp -d)"`. Checkouts can leave stale bytecode that makes bisect blame the wrong commit.
- A test that doesn't exist at <good>: copy it outside the repository and run the copy. Exit 125 skips a commit that can't be tested.
- Short tool output (quiet flags, `tail -n 20`). Batch independent reads. Never repeat what succeeded.
- Change only what was asked; note other problems in one line.
- Reply: cause, fix (file:line), how verified. One line each.
```

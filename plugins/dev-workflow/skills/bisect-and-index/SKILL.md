---
name: bisect-and-index
description: "Cut agent cost on regressions and large repositories with local commands instead of model calls. For a regression with a known-good commit: run git bisect run with the failing test (Python: set PYTHONPYCACHEPREFIX to an empty temporary folder, or stale bytecode can blame the wrong commit), then read only git show of the result. Load for the always-on rules, bisect pitfalls and the optional scripts: unattended bisect with a focus pack, and a self-refreshing code index."
---

# bisect-and-index

Each model call re-sends the whole conversation, so the number of calls drives cost. A command run locally costs no tokens however long it runs. The rules below move mechanical searches out of the model loop.

## What it saves, measured

Opus 5.5, a 118-file repository, a regression 241 commits after the last good tag, 3 runs per setup, every run fixed correctly. Method, all rounds and limits: `references/benchmark.md`.

| Guilty commit | Setup | Calls | Input tokens |
|---|---|---|---|
| hidden behind an unrelated subject | no rules | 7.3 | 508k |
| | always-on block | **4.3** (−41%) | **289k** (−43%) |
| named by its subject | no rules | 6.0 | 419k |
| | always-on block | **4.0** (−33%) | **267k** (−36%) |

The always-on block in `references/always-on.md` is the main offering. Put it in standing instructions (`AGENTS.md`, `.github/copilot-instructions.md`, project instructions) so it costs no call to load. Loading this skill mid-task costs a call; in the benchmark, the loaded skill with its scripts cost more than the plain commands it describes.

## Regressions

Use bisect when a good commit, tag or release is known and the error doesn't name the cause. When a stack trace names the faulty line, fix it directly.

```bash
git bisect start HEAD v1.4.0 && git bisect run env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX="$(mktemp -d)" python3 -m pytest -q tests/test_pricing.py 2>&1 | grep -m1 -A12 'is the first'; git bisect reset
```

Then read `git show <sha>`, or only its source files when the commit is large, and fix and re-run the test in one call. n commits take about log₂(n) runs of the test, all local: 1,000 commits take about 10.

Pitfalls, each of which makes bisect blame the wrong commit or fail:

- **Stale Python bytecode.** A checkout gives files the current time; when an edit keeps a file's size, Python can reuse the old `.pyc` and pass a bad commit. Measured: plain `git bisect run` blamed a commit 6 before the real one. The `PYTHONPYCACHEPREFIX` prefix above prevents it. Other build tools that trust file times need a clean build in the check.
- **A test added after the good commit.** It fails at every old commit. Copy it outside the repository and run the copy.
- **Untestable commits.** Make the check exit 125 when a commit doesn't build; bisect skips it.
- **A dirty tree.** Commit or stash first; bisect checks out other commits.
- **A flaky test.** Run it several times in the check and fail only if any run fails.

### Optional: bisect.sh

`bash <skill>/scripts/bisect.sh GOOD BAD -- CHECK` does the same with every guard built in: it refuses a dirty tree, checks that GOOD passes and BAD fails, bypasses bytecode caches, turns git hooks off, and always returns to the starting branch. It writes a focus pack: the failing output, the changed definitions and their uses, and the diff ranked with lockfiles and generated files left out. Use it when a person runs the bisect unattended, or when the culprit commit is too large to read whole. It costs the agent more than the plain command when the commit is small.

## Large repositories: code index (optional)

`python3 <skill>/scripts/code_index.py def|refs|outline|show|find NAME` answers from a SQLite index in the git folder that re-parses only changed files at each query, uncommitted edits included. Measured on 5,660 files (2.9 million lines): first build 12 seconds, each query about 0.1 seconds. `show` printed about a seventeenth of the file it came from and `outline` about a tenth. Savings in agent runs are not benchmarked yet. Use it when searches return more than a screen. `bash <skill>/scripts/install_hooks.sh` keeps it warm from git hooks; run it only once the user agrees, since it edits their hooks.

Python is parsed exactly; JavaScript, TypeScript, Go, Rust, Java, Kotlin, C#, Scala, C, C++, Ruby, PHP, shell and Swift by line patterns. The scripts need git and Python 3.8 or later; the `.sh` scripts need bash (on Windows, Git Bash). `<skill>` is this skill's folder.

## Other loops

When work repeats one mechanical step (each file, each configuration, rerun until it passes), write one script that runs the loop and prints at most 20 lines. When a run would take more than a few minutes or needs the user's machine, give the user the command and ask only for its last lines.

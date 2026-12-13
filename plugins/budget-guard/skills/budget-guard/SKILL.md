---
name: budget-guard
description: "Cut the cost of agent work by moving mechanical steps into local scripts: git bisect plus a focus pack for regressions, a self-refreshing code index for finding code in large repositories, and scripted loops. Use when something that used to work is broken, when locating code in a large repository, when work is a loop of mechanical checks, or when the user wants to save tokens, credits or premium requests."
---

# budget-guard

Every model call re-sends the whole conversation, so cost is roughly calls × conversation size. A script run locally costs no tokens however long it runs. Let scripts do every step that needs no judgment, and give the model only their short result.

The scripts are in `scripts/` beside this file; below, `<skill>` stands for this skill's folder. Run them from inside the repository. They need git and Python 3.8 or later; the `.sh` scripts need bash (on Windows, Git Bash).

Rules alone (section 4) did not lower cost in benchmarks: a capable model already makes few calls on a small fix. The savings come from sections 1 to 3, where a script replaces a run of model calls.

## 1. Regression: something that used to work is broken

Use this when a good commit, tag or release is known and the failure does not point at its cause. When a stack trace already names the faulty line, fix it directly.

1. **Write the check.** One command that exits 0 on a good commit and 1 on a bad one: the failing test by path, or a short script. Keep a script outside the repository (in a temporary folder) so it exists at every commit. Exit 125 for a commit that cannot be tested, for example one that does not build. A test added after GOOD fails there: copy it outside the repository and run the copy.
2. **Bisect locally:**
   ```bash
   bash <skill>/scripts/bisect.sh v1.4.0 HEAD -- python3 -m pytest -q tests/test_pricing.py
   ```
   It refuses a dirty tree, checks that the check passes at GOOD and fails at BAD, bisects with git hooks off and Python bytecode caches bypassed, returns to the starting branch, and prints the first bad commit and the path of a focus pack. n commits take about log₂(n) + 2 runs of the check: 1,000 commits take about 12.
3. **Read only the focus pack, then fix.** The pack holds the check and its failing output, the definitions the commit changed and where those names are used, and the commit's diff in this order: files the check or its output names, source and configuration, tests, documentation. Lockfiles, generated and vendored files, and files past the 400-line budget are listed with the command that shows them, not pasted. Open another file only when the pack shows the cause lies outside the diff.

For a commit already known to be the culprit: `python3 <skill>/scripts/focus_pack.py COMMIT --command "CHECK" --output FAILING_OUTPUT_FILE`.

## 2. Finding code in a large repository

From about 500 files, or when a search fills more than a screen, ask the index instead of searching and opening files. Prefix each command with `python3 <skill>/scripts/`:

| Command | Answers | Instead of |
|---|---|---|
| `code_index.py def NAME` | where NAME is defined: a function, class, `Class.method` or module constant | a search across the repository |
| `code_index.py refs NAME [PATH...]` | every use, each tagged with the definition it sits in | a search, then opening each hit |
| `code_index.py outline PATH` | a file's definitions with line ranges | reading the file |
| `code_index.py show NAME` | the source of one definition | reading the whole file |
| `code_index.py find TEXT` | definitions whose name contains TEXT | guessing names |

`--limit N` caps results (default 30). The index is a SQLite file in the git folder: never committed and never pasted into a prompt. Each query first re-parses only the files whose size or modification time changed, uncommitted edits included, so answers match the working tree. Measured on 5,660 files (2.9 million lines): first build 12 seconds, each query about 0.1 seconds. On a copy of the Python standard library, `show` printed about a seventeenth of the file it came from and `outline` about a tenth.

Python is parsed exactly. JavaScript, TypeScript, Go, Rust, Java, Kotlin, C#, Scala, C, C++, Ruby, PHP, shell and Swift are matched by line patterns: reliable for where a definition starts, approximate for where it ends. Dependency, build and generated folders, files over 1 MB and binary files are skipped.

To keep the first query after a pull or branch switch fast, offer the user `bash <skill>/scripts/install_hooks.sh`, and run it only once they agree: it refreshes the index in the background after commits, checkouts, merges and rebases. It appends to existing hooks without replacing them, and only prints the lines to add when the repository shares its hooks through `core.hooksPath`.

## 3. Any other loop: script it and run it once

When work repeats one mechanical step (each file, each commit, each configuration, rerun until it passes, scan a log), write one script that runs the whole loop and prints a summary of at most 20 lines: counts, failures, `file:line`. That is one call to write it and one to run it, instead of a call per step. When a run would take more than a few minutes, or needs the user's machine, credentials or hardware, give the user the command and ask only for its last lines or the path of its output.

## 4. Every call

- Keep tool output short: quiet flags, `| tail -n 20`, `grep -m 5`. Never print a whole log or file.
- Batch independent searches and reads in one step. Edit from what a search showed. Never repeat what succeeded.
- Run the test that covers the change, by path; not slow or unrelated suites.
- Change only what was asked and mention other problems in one line. At an ambiguous edge (over or at-or-over, inclusive dates), take the obvious reading and ask in one line.
- On a routine task (a typo, a config value, a rename), say in one line at the start that a smaller model would do. Only the user can switch.
- One task per conversation: carry state into a new one with a handoff note (the handoff-note skill).
- Reply with the change (`file:line`), how it was verified and any decision for the user, one line each.

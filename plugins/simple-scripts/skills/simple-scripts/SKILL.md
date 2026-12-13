---
name: "simple-scripts"
description: "Run the whole simple-scripts toolkit in one command: load the shared rules once, then the Bash, Python and HTML rules a task needs. Use only when the user invokes /simple-scripts, or asks for all the simple-scripts skills or for a task that spans more than one of Bash, Python and offline HTML."
---

# Simple Scripts

Load the plugin's rules once, then do the user's task with all of them in force. Run every
load in the first turn, before writing any code.

## 1. Load the rules

1. Read `../../shared/simple-core.md` (relative to this skill's base directory). It holds the
   rules every language shares. Read it once here: when a language skill below asks for it
   again, it is already loaded, so skip that read.
2. Load each language skill the task needs, with the Skill tool:
   - `simple-scripts:bash-simple` for shell (`.sh`) scripts, cron jobs and one-liners;
   - `simple-scripts:python-simple` for Python scripts;
   - `simple-scripts:html-simple` for a self-contained page that opens offline.
   If the task names no language, pick the one that clearly fits best, say which in one line,
   and load only that one.

If the plugin-prefixed names are not available, call the skills by their bare names
(`bash-simple`, `python-simple`, `html-simple`).

## 2. Say what loaded

In one line before starting work, list the skills that loaded and any that were skipped with
the reason, e.g. "Loaded simple-core, python-simple and html-simple. Skipped bash-simple (no
shell script in this task)."

## 3. Work

Each language skill governs its own file. Where a language skill and `simple-core.md`
disagree, the language skill wins for that file. When one task produces several files (a
Python script that writes the data an HTML page draws), keep names and units the same across
them, so a reader can follow a value from one file to the next.

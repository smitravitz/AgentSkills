---
name: python-simple
description: Write Python scripts that are simple to read - plain top-to-bottom flow, clear human-readable names, no clever one-liners, and short plain-language comments that explain each section right where it happens. For a new script, keep the scope to the core logic. When simplifying or rewriting an existing script, keep every behavior and simplify only how it's written. Use whenever the user asks for a quick, rough, simple, minimal, bare-bones, throwaway, or "just the logic" Python script, a prototype or sketch, says they'll handle the polish themselves, or asks to rewrite, simplify, clean up, or make an existing Python script more readable or easier to follow.
---

# Python Simple Scripts

**Load the shared rules first.** Read `../../shared/simple-core.md` (relative to this skill's base directory) before writing anything, unless it is already loaded in this session (for example by `/simple-scripts`): then skip the second read. It holds the rules every simple-scripts skill shares: explaining as you go, readable names, nothing clever, shape, new vs rewrite, pre-flight and response format. This file adds only the Python specifics and wins where the two differ. If the shared file is missing, tell the user the plugin install is incomplete and continue with this file.

## Comments

Use plain `#` comments. Skip docstrings and type hints.

## Names, the Python way

- `prices` not `df`, `company` not `r`, `log_writer` not `w`.
- Constants carry their unit in uppercase: `BASE_WAIT_SECONDS`, `MAX_FAILURES_IN_A_ROW`.
- Booleans read as questions: `is_window_update`, `out_of_retries`.

## Nothing clever, in Python

- No lambdas. Pass a named function, or pass the function and its arguments separately.
- No conditional expressions that *do* something (`build() if fast else report()`) or that unpack several values at once; write an `if`/`else`. A single-value one such as `end_date = parse(text) if text else None` is fine.
- No conditions packed inside `all(...)` / `any(...)` generators or nested comprehensions; write the loop.

Before and after, from a real rewrite:

```python
# Before: the reader has to know what lambda *_ means and why it's there
signal.signal(signal.SIGINT, lambda *_: stop("Stopped."))

# After
def stop_on_ctrl_c(signal_number, stack_frame):
    # Python calls this when you press Ctrl+C, instead of crashing wherever it happens to be.
    # It always passes these two arguments; we don't need either of them.
    stop_and_save("Stopped. Finished work is saved; run again to continue.")

signal.signal(signal.SIGINT, stop_on_ctrl_c)   # from here on, Ctrl+C runs stop_on_ctrl_c
```

## Python shape

- No classes, no `main()`, no `if __name__ == "__main__":` (unless other code imports the file; see the rewrite section).
- Settings instead of `argparse`, environment variables or config files.
- Standard library first. Use a third-party library only when it's the obvious tool (`requests` for HTTP, `pandas` for heavy tables).
- `print()` the results.

## New script from scratch

- Aim for roughly 5–30 lines of actual code (comments don't count toward that).
- The safety net: when the script opens an input file (or lists a folder), wrap that step in `try/except FileNotFoundError` that prints a one-line `File not found: <path>` and exits.

## Rewriting or simplifying an existing script

- **Inventory** every option or flag, every input and output file (with its format and columns), waits and retries, error paths and their messages, resume or skip behavior, exit codes, anything it calls afterwards.
- Flags can become settings variables. Keep anything other code depends on: imported function names, and an `if __name__ == "__main__":` guard if the file is imported elsewhere.
- **Check it:** if the original calls a network service, substitute a fake one so both versions see identical responses.

## Example (new script)

Request: "script that prints every line with ERROR in a log file"

```python
# Prints every line containing "ERROR" from a log file.
# Run: python find_errors.py

log_path = "app.log"   # the log to search

# Read the whole log. A wrong path is the most likely first-run mistake, so say so plainly.
try:
    log_lines = open(log_path).readlines()
except FileNotFoundError:
    print(f"File not found: {log_path}")
    exit()

# Show only the lines that mention ERROR, without their trailing newline.
for line in log_lines:
    if "ERROR" in line:
        print(line.strip())
```

Change `log_path` to your file.

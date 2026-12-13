---
name: bash-simple
description: Write Bash scripts that are simple to read - plain top-to-bottom flow, clear human-readable names, quoted variables, no clever one-liners, no &&/|| chains or dense pipelines, and short plain-language comments that explain each section right where it happens. Scripts target Ubuntu first and must also run unchanged on macOS. For a new script, keep the scope to the core logic. When simplifying or rewriting an existing script, keep every behavior and simplify only how it's written. Use whenever the user asks for a quick, rough, simple, minimal, bare-bones, throwaway, or "just the logic" Bash or shell (.sh) script, a prototype or sketch, says they'll handle the polish themselves, or asks to rewrite, simplify, clean up, or make an existing shell script, cron script or long one-liner more readable or easier to follow.
---

# Bash Simple Scripts

**Load the shared rules first.** Read `../../shared/simple-core.md` (relative to this skill's base directory) before writing anything, unless it is already loaded in this session (for example by `/simple-scripts`): then skip the second read. It holds the rules every simple-scripts skill shares: explaining as you go, readable names, nothing clever, shape, new vs rewrite, pre-flight and response format. This file adds only the Bash specifics and wins where the two differ. If the shared file is missing, tell the user the plugin install is incomplete and continue with this file.

Bash makes simple-to-read harder than most languages because its shortest way to write something is usually the hardest to read, and often subtly wrong. So this skill leans hard on writing things out.

**Is Bash the right tool?** Bash is good at running commands and moving files around; it is poor at data. If the job needs decimal math, JSON, real CSV parsing (quoted commas), nested data, or a lot of branching, offer a Python version instead.

## Comments: flags are Bash's clever expressions

Add a brief inline comment where a line's purpose isn't obvious. In Bash that mostly means **flags**: `read -r`, `find -print0`, `IFS=`, `2>/dev/null`, `>&2`. A flag is Bash's version of a clever expression; the reader can't work it out from the code. Comment each one the first time it appears. The top of the file is the shebang plus 2–4 comment lines; use plain `#` comments.

## Names, the Bash way

- Use `lowercase_with_underscores` for every variable you create, settings included. Uppercase names belong to the environment (`PATH`, `HOME`, `USER`), and reusing one by accident breaks things in confusing ways: set `PATH` to a folder and every command after it is "not found".
- Bash has no booleans. Store the words `true`/`false` in a question-shaped name and compare explicitly: `if [[ "$is_dry_run" == "true" ]]`. Avoid `if $is_dry_run`, which runs the variable's contents as a command.
- Give positional arguments names on the first lines of a function: `local source_file="$1"`. A bare `$2` in the middle of a function body is Bash's single-letter variable.
- Copy special variables into names the moment you read them: `exit_code=$?`, `server_pid=$!`. They change after the next command, and the name records what they meant.
- Loop over globs with a singular name: `for log_file in "${log_files[@]}"`, `for photo in "$photos_folder"/*.jpg`.

## Quote every variable

Double-quote every variable and command substitution: `"$file"`, `"$(date +%F)"`, `"${files[@]}"`. Unquoted, Bash splits the value at spaces and expands any `*` in it, so a file named `Q3 sales.csv` becomes two arguments. This is the most common Bash bug and it bites on the first real filename. When you need a list of arguments (a set of `rsync` options, say), use an array rather than a space-separated string.

## Nothing clever, in Bash

- No `&&` / `||` chains standing in for if/else. `[[ -f "$report" ]] && cp "$report" "$backup_folder" || echo "Missing"` also prints "Missing" when the copy fails. Write `if`/`else`; even a single `[[ ... ]] && do_something` reads better as an `if`.
- `trap` handlers get a named function with a comment saying when Bash runs it, never a quoted string of commands.
- Pipelines of two or three familiar commands are fine on one line. Longer ones go one stage per line, each line ending in `|` followed by a short comment on that stage (Bash allows comments there). If a stage needs a long explanation, save its result in a named variable or file first.
- `awk` and `sed` only for one simple action (`awk '{print $3}'`, `sed 's/old/new/'`). Anything with conditions, arrays or several statements becomes a commented `while read` loop, or a sign that Python fits better.
- Parameter-expansion tricks (`${path##*/}`, `${name%.*}`, `${value:-default}`) only when assigned to a variable whose name says the result, with a short comment. For paths, prefer `basename` and `dirname`, which say what they do.
- Break long conditions into named yes/no steps first (`is_old_enough`, `is_too_big`), then test those.
- Use `[[ ... ]]` for tests, `$(...)` for command output and `$(( ))` for whole-number math. No backticks, `let`, `eval`, or `$(...)` nested inside `$(...)`.
- Don't parse `ls`. Loop over a glob (`for report in "$reports_folder"/*.csv`) or use `find`; `ls` output breaks on spaces in names. When looping over a glob, put `shopt -s nullglob` near the top with a comment: without it, a pattern that matches nothing runs the loop once with the literal text `*.csv`.
- Read a file line by line with `while IFS= read -r line; do ... done < "$input_file"`, and say once in a comment what `IFS=` and `-r` do (keep spaces at the ends of the line, and keep backslashes as they are).

Before and after:

```bash
# Before: the reader has to decode the quoting and know when EXIT fires
trap 'rm -f "$tmp"' EXIT

# After
remove_temporary_file() {
  # Bash runs this when the script ends for any reason: finished, failed, or stopped with Ctrl+C.
  # It deletes the half-written file so a failed run never leaves junk behind.
  rm -f "$temporary_file"
}
trap remove_temporary_file EXIT   # from here on, leaving the script runs remove_temporary_file
```

```bash
# Before: the reader has to know what each stage does and why sort appears twice
cut -d, -f2 sales.csv | tail -n +2 | sort | uniq -c | sort -rn | head -5

# After
# Count the sales in each region and show the five busiest.
cut -d, -f2 "$sales_file" |   # column 2 is the region
  tail -n +2 |                # skip the header row
  sort |                      # uniq only counts repeats that sit next to each other
  uniq -c |                   # count each region
  sort -rn |                  # biggest count first
  head -n 5
```

## Stop at the first error, and the traps that come with it

Every new script starts with `set -euo pipefail` and a comment. By default Bash carries on after a failed command, so a failed `cd` followed by an `rm` deletes files in the wrong folder. This line makes Bash stop at the first failure, the way Python stops at an exception; `-u` also stops on a misspelled variable name, and `pipefail` makes a failure anywhere in a pipeline count.

It has a few surprises. Write around them:

- `((count++))` stops the script when `count` is 0, because the expression's value is 0 and Bash treats that as failure. Write `count=$((count + 1))`.
- Commands that report "nothing found" as a failure (`grep` with no match, `diff` with differences) stop the script. When finding nothing is a normal outcome, put the command in an `if` condition, where failure simply means "no".
- `big_command | head` can stop the script at random: `head` quits early, the command before it is cut off mid-write, and `pipefail` counts that as a failure. Give `head` the file directly (`head -n 5 "$file"`). After a pipeline with lots of output, use `sed -n '1,5p'` with a comment saying it reads everything, so nothing upstream is cut off. Small outputs (a few dozen lines) are fine with `head`.
- Inside a function, declare and assign separately (`local file_count` then `file_count=$(...)`). `local file_count=$(...)` hides the command's failure, because `local` itself succeeded.

## Bash shape

- `#!/usr/bin/env bash` (finds Bash wherever it's installed), the header comment, `set -euo pipefail`, then settings, then helpers, then numbered steps (`# Step 1: ...`) in the order they run. No `main` function and no argument parsing in a new script.
- Declare every variable inside a function with `local`; without it, the function silently overwrites a script variable with the same name.
- Settings are plain lowercase variables instead of command-line arguments, `getopts` or environment variables.
- Standard tools first: coreutils, `grep`, `sed`, `awk`, `find`. Use another tool only when it's the obvious one (`curl` for HTTP, `jq` for JSON).
- `echo` the results. Send error messages to stderr with `>&2` (comment it the first time).

## Ubuntu first, cross-platform always

The user works on Ubuntu, and every script must also run unchanged on macOS (and on other Linux systems). Ubuntu decides what the script should do when systems differ; portability decides how it's written. A script that only works on the machine it was written on is a script the user has to rewrite later.

- **Bash 3.2, always.** macOS's built-in `/bin/bash` is 3.2, and `#!/usr/bin/env bash` finds it. That rules out `declare -A`, `mapfile`/`readarray`, `${value,,}` and `**` globs, which are mostly the clever features anyway.
- **Check for the tool, then fall back, rather than assume.** When the right answer differs by system, check for the Ubuntu tool with `command -v` and fall back to the portable default, as a plain `if`/`else` with a comment saying which system each branch is for. Checking for the tool you need works on every distro and doesn't break on a Mac that has GNU tools installed, so prefer it over branching on `uname`. Example, finding the Desktop folder:

  ```bash
  # On Ubuntu, xdg-user-dir knows if the Desktop was renamed or translated (e.g. ~/Bureau).
  # Macs don't have that tool and always use ~/Desktop.
  if command -v xdg-user-dir >/dev/null; then   # command -v checks the tool is installed; >/dev/null hides its location
    desktop_folder=$(xdg-user-dir DESKTOP)
  else
    desktop_folder="$HOME/Desktop"
  fi
  ```

- **Use commands that behave the same on both.** Ubuntu ships the GNU versions of the standard tools and macOS ships the BSD versions, and some common flags differ. Reach for the portable form:

  | Avoid | Why | Use instead |
  |---|---|---|
  | `sed -i 's/old/new/' file` | macOS needs `sed -i ''`; each form breaks on the other system | write the result to a temporary file, then `mv` it over the original |
  | `date -d "yesterday"` | GNU only; macOS uses `date -v-1d` | branch on `if date --version >/dev/null 2>&1` (only GNU `date` has `--version`), or use Python for date math |
  | `stat -c %s "$file"` | macOS uses `stat -f %z` | `wc -c < "$file"` for a size in bytes (macOS pads it with spaces; `$(( ))` ignores them) |
  | `grep -P` | macOS's grep has no Perl-style regex at all | `grep -E` |
  | `find ... -printf` | GNU only | loop over the found paths and use `basename` / `dirname` |
  | `readlink -f` | needs macOS 12.3 or later | `realpath` reads more plainly; it needs macOS 13 or later, which is fine for current Macs |

- **Jobs that only exist on one system stay on that system.** Some tasks have no equivalent elsewhere: `apt`, `snap`, `systemctl`, `gsettings` on Ubuntu; `launchctl`, `osascript`, `defaults` on macOS. Write those for the system the job belongs to (Ubuntu, when it's a general Linux job) and say in one line that the script is Ubuntu-only and why. Don't invent a macOS branch that only pretends to do the same thing.
- **Setup and install lines: Ubuntu first, then macOS.** When the response tells the user where to put an alias or PATH change, give `~/.bash_aliases` for Ubuntu (Ubuntu's default `~/.bashrc` loads it) and `~/.zshrc` for macOS (zsh is the Mac's default shell). When a script needs a tool that may be missing, name both installs: `sudo apt install jq`, then `brew install jq`. Run instructions use `bash script.sh`, which works on both.

## Check it, when you can run code

Run `bash -n script.sh` for syntax and `shellcheck script.sh`, and fix what ShellCheck reports; its warnings are mostly the quoting and word-splitting bugs above. If it isn't installed and you can install packages, `pip install shellcheck-py` provides it. Then run the script on a few sample files in a temporary folder, including one with a space in its name. Never test a script that deletes or moves files against the user's real folders.

When a script branches on whether a tool exists, run both branches: once with a fake version of the tool placed first on `PATH` (a tiny script that prints what the real one would, standing in for Ubuntu), and once without it (standing in for macOS). Otherwise the branch for the system you're not on never runs before the user does.

## New script from scratch

- Aim for roughly 5–30 lines of actual code (comments and blank lines don't count). If it keeps growing, cut scope or switch to Python, not readability.
- `set -euo pipefail` at the top. It's the baseline, not extra error handling.
- The safety net: before reading an input file or looping over a folder, check it exists (`[[ -f "$input_file" ]]` / `[[ -d "$input_folder" ]]`), and if not, print a one-line `File not found: <path>` or `Folder not found: <path>` to stderr and `exit 1`. A glob over a missing folder doesn't fail at all on its own, so the plain message saves real confusion.
- No colors either.

## Rewriting or simplifying an existing script

- **Inventory** every argument and option (each `getopts` letter), environment variables it reads, input and output files with their formats, what goes to stdout and what to stderr, exit codes, traps and cleanup, temporary files, the `set` options in effect, commands it calls, files it `source`s, and who calls it (cron, CI, other scripts).
- Some things stay exactly as they are:
  - **Command-line arguments.** Shell scripts are usually called by cron, CI or other scripts with exactly those arguments. Parse them in one commented block near the top and copy each into a named variable right away. A `while getopts` loop with a `case` is fine when each option has a comment.
  - **`set` options.** Adding `set -euo pipefail` to a script that never had it changes what it does: commands that used to fail quietly would now stop it. If you think it's needed, say so in one line.
  - **Deliberate word splitting.** If the original relies on an unquoted variable splitting into several arguments (`rsync $rsync_options ...`), turn it into an array so quoting it passes the same arguments.
  - File names, output text, exit codes, and function names that other scripts `source`.
  - **GNU-only flags.** If the original uses flags from the "Ubuntu first, cross-platform always" table, swap in the portable form. It does the same thing on Ubuntu and now also works on a Mac. List each swap in one line. Leave platform-only jobs (`apt`, `systemctl`) as they are.
- **Bugs you uncover.** Untangling `&&`/`||` chains often exposes a dry run that still writes a file, a path with spaces breaking the script, or an exit code leaking out. That last one is easy to miss: a script without an explicit `exit` returns the status of its last command, so an original ending in `[ ... ] && action` usually exits 1, while the `if` you replace it with exits 0.
- **Check it:** run both versions in a temporary folder on the same inputs and compare stdout, stderr, the files they write and their exit codes. Replace anything that reaches outside that folder (network calls, `ssh`, `mail`, deleting real paths) with a fake: a tiny script of the same name in a folder placed first on `PATH`, which just prints what it was called with. Then run ShellCheck on the new version.

## Response format

Save it as a `.sh` file when the conversation has file tools and it runs past a few dozen lines. Otherwise follow the shared response format.

## Example (new script)

Request: "script that prints every line with ERROR in a log file"

```bash
#!/usr/bin/env bash
# Prints every line containing "ERROR" from a log file.
# Run: bash find_errors.sh

set -euo pipefail   # stop at the first failed command instead of carrying on

log_file="app.log"   # the log to search

# Make sure the log exists. A wrong path is the most likely first-run mistake, so say so plainly.
if [[ ! -f "$log_file" ]]; then
  echo "File not found: $log_file" >&2   # >&2 sends the message to the error stream
  exit 1
fi

# Show only the lines that mention ERROR.
# grep counts "no matches" as a failure, which would stop the script, so handle that case here.
if ! grep "ERROR" "$log_file"; then
  echo "No ERROR lines in $log_file"
fi
```

Change `log_file` to your file.

#!/usr/bin/env python3
"""Write a focus pack for one commit: the smallest context a model needs to fix a regression.

The pack holds the failing check (its command, its script when small, and the tail of
its output), the definitions the commit changed and where those names are used, and the
commit's diff file by file, most relevant first, within a line budget. Files left out
are listed with the command that shows them.

Usage:
  focus_pack.py COMMIT [--command "CMD"] [--output FILE] [--max-lines 400] > pack.md

Order of files:
  1. named by the failing check or its output: its path, module or one of its definitions
  2. source and configuration
  3. tests
  4. documentation
Never included: lockfiles, generated or vendored files, binary files.
"""

import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from code_index import parse_text, supported  # noqa: E402  (same folder)

LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Pipfile.lock",
             "Cargo.lock", "go.sum", "composer.lock", "Gemfile.lock", "uv.lock", "bun.lockb"}
GENERATED_PARTS = {"dist", "build", "vendor", "node_modules", "third_party", "generated", "__generated__"}
DOC_EXTENSIONS = {".md", ".rst", ".txt", ".adoc"}
OUTPUT_TAIL = 40
SCRIPT_MAX_BYTES = 8000
USES_PER_NAME = 8
NAMES_WITH_USES = 5
# Names too common to say anything when they appear in a check's output.
COMMON_NAMES = {"main", "test", "init", "setup", "run", "get", "set", "data", "self", "name", "value"}


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True)
    return result.stdout.decode("utf-8", "replace")


def defined_names(commit, path):
    # Top-level names defined in the file at this commit, for matching against the check.
    if not supported(path):
        return []
    source = subprocess.run(["git", "show", f"{commit}:{path}"], capture_output=True)
    if source.returncode != 0:
        return []
    symbols = parse_text(source.stdout.decode("utf-8", "replace"), path)
    return [name for name, qualname, *_ in symbols if "." not in qualname]


def named_by_check(commit, path, check_text):
    if not check_text:
        return False
    module = os.path.splitext(path)[0]
    candidates = [path, module.replace("/", "."), os.path.basename(path)]
    candidates += [name for name in defined_names(commit, path)
                   if len(name) >= 4 and not name.startswith("__") and name.lower() not in COMMON_NAMES]
    for candidate in candidates:
        if len(candidate) > 3 and re.search(r"(?<![\w.])" + re.escape(candidate) + r"(?![\w])", check_text):
            return True
    return False


def classify(commit, path, check_text):
    name = os.path.basename(path)
    parts = path.split("/")
    extension = os.path.splitext(path)[1].lower()
    if name in LOCKFILES:
        return None, "lockfile"
    if GENERATED_PARTS.intersection(parts[:-1]) or name.endswith((".min.js", ".min.css", ".map")):
        return None, "generated or vendored"
    if named_by_check(commit, path, check_text):
        return 0, "named by the failing check"
    if re.search(r"(^|/)(tests?|spec|__tests__)/|(^|/)test_[^/]*$|_test\.\w+$|\.(test|spec)\.\w+$", path):
        return 2, "test"
    if extension in DOC_EXTENSIONS or "docs" in parts[:-1]:
        return 3, "documentation"
    return 1, "source or configuration"


def changed_lines(diff_text):
    # Line numbers the diff adds (new side) and removes (old side); context lines don't count.
    added, removed = [], []
    old_line = new_line = 0
    for line in diff_text.splitlines():
        hunk = re.match(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
        if hunk:
            old_line, new_line = int(hunk.group(1)), int(hunk.group(2))
        elif not old_line and not new_line:
            continue  # still in the file header
        elif line.startswith("+"):
            added.append(new_line)
            new_line += 1
        elif line.startswith("-"):
            removed.append(old_line)
            old_line += 1
        elif not line.startswith("\\"):
            old_line += 1
            new_line += 1
    return added, removed


def innermost(symbols, line):
    best = None
    for name, qualname, kind, start, end in symbols:
        if start <= line <= end and (best is None or start >= best[3]):
            best = (name, qualname, kind, start, end)
    return best


def changed_definitions(commit, path, diff_text):
    # Each changed line belongs to its innermost definition: added lines at this commit,
    # removed lines at its parent. Lines outside every definition count as top level.
    if not supported(path):
        return []
    added, removed = changed_lines(diff_text)
    found, top_level = [], []
    for revision, lines in ((commit, added), (commit + "^", removed)):
        if not lines:
            continue
        source = subprocess.run(["git", "show", f"{revision}:{path}"], capture_output=True)
        if source.returncode != 0:
            continue  # the file is new, or deleted, in this commit
        symbols = parse_text(source.stdout.decode("utf-8", "replace"), path)
        for line in lines:
            symbol = innermost(symbols, line)
            if symbol is None:
                top_level.append(line)
            elif (symbol[0], symbol[1]) not in found:
                found.append((symbol[0], symbol[1]))
    if top_level:
        found.append((None, "top level, lines " + compact_ranges(sorted(set(top_level)))))
    return found


def compact_ranges(numbers):
    ranges, start, previous = [], None, None
    for number in numbers:
        if start is None:
            start = previous = number
        elif number == previous + 1:
            previous = number
        else:
            ranges.append((start, previous))
            start = previous = number
    if start is not None:
        ranges.append((start, previous))
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in ranges)


def uses(commit, name):
    # Lines that use the name at this commit, so the model sees what depends on it.
    result = subprocess.run(["git", "grep", "-n", "-I", "-w", "-F", "-e", name, commit, "--"],
                            capture_output=True)
    hits = []
    for row in result.stdout.decode("utf-8", "replace").splitlines():
        row = row.split(":", 1)[1] if row.startswith(commit + ":") else row
        path, line, text = (row.split(":", 2) + ["", ""])[:3]
        hits.append(f"{path}:{line}: {text.strip()[:160]}")
    return hits


def main():
    parser = argparse.ArgumentParser(description="Write the smallest context for fixing a regression.")
    parser.add_argument("commit")
    parser.add_argument("--command", default="", help="the failing check, as run")
    parser.add_argument("--output", help="file holding the check's output at the bad commit")
    parser.add_argument("--max-lines", type=int, default=400, help="diff line budget (default 400)")
    args = parser.parse_args()

    sha = git("rev-parse", "--short=12", args.commit).strip()
    subject = git("log", "-1", "--format=%s (%ad)", "--date=short", args.commit).strip()
    failing_text = ""
    if args.output and os.path.isfile(args.output):
        with open(args.output, encoding="utf-8", errors="replace") as handle:
            failing_text = handle.read()

    # The check's own script (when small) helps rank files and goes into the pack.
    scripts = []
    for word in args.command.split():
        if os.path.isfile(word) and os.path.getsize(word) <= SCRIPT_MAX_BYTES and not word.endswith((".pyc", ".so")):
            with open(word, encoding="utf-8", errors="replace") as handle:
                scripts.append((word, handle.read().rstrip()))
    check_text = "\n".join([args.command, failing_text] + [text for _, text in scripts])

    print(f"# Focus pack: {sha} {subject}\n")
    print("Fix the regression from this pack alone. Open other files only if the pack shows "
          "the cause lies outside this diff.\n")

    # --- The failing check ---
    if args.command:
        print(f"## Failing check\n\n`{args.command}` fails at {sha} and passes at its parent.\n")
        for word, text in scripts:
            print(f"### {word}\n\n```\n{text}\n```\n")
    if failing_text:
        tail = "\n".join(failing_text.rstrip().splitlines()[-OUTPUT_TAIL:])
        print(f"## Failing output (last {OUTPUT_TAIL} lines)\n\n```\n{tail}\n```\n")

    # --- Rank the commit's files ---
    numstat = git("show", "--numstat", "--format=", args.commit).strip().splitlines()
    ranked, left_out = [], []
    for row in numstat:
        added, deleted, path = row.split("\t", 2)
        if " => " in path:  # a rename: keep the new name
            path = re.sub(r"\{[^{}]* => ([^{}]*)\}", r"\1", path).split(" => ")[-1].replace("//", "/")
        if added == "-":
            left_out.append((path, "binary"))
            continue
        rank, reason = classify(args.commit, path, check_text)
        if rank is None:
            left_out.append((path, reason))
        else:
            ranked.append((rank, int(added) + int(deleted), path, reason))
    ranked.sort()

    # --- Diffs, within the line budget ---
    budget = args.max_lines
    included, definitions = [], []
    for rank, size, path, reason in ranked:
        diff = git("show", "--format=", "--unified=3", args.commit, "--", path)
        diff_lines = diff.count("\n")
        if diff_lines > budget and included:
            left_out.append((path, f"over the line budget ({diff_lines} lines)"))
            continue
        budget -= diff_lines
        included.append((path, reason, diff))
        definitions += [(path, name, label) for name, label in changed_definitions(args.commit, path, diff)]

    if definitions:
        print("## Changed definitions\n")
        for path, name, label in definitions:
            print(f"- {path}: " + (f"`{label}`" if name else label))
        print()
        named = []
        for _, name, _ in definitions:
            if name and name not in named and len(name) >= 3:
                named.append(name)
        sections = []
        for name in named[:NAMES_WITH_USES]:
            hits = uses(args.commit, name)
            if len(hits) <= 1:
                continue  # only the definition itself
            more = len(hits) - USES_PER_NAME
            lines = hits[:USES_PER_NAME] + ([f"({more} more: git grep -n -w {name} {sha})"] if more > 0 else [])
            sections.append(f"### {name}\n\n```\n" + "\n".join(lines) + "\n```\n")
        if sections:
            print("## Where the changed names are used\n")
            print("\n".join(sections))
    print("## Diff, most relevant first\n")
    for path, reason, diff in included:
        print(f"### {path} ({reason})\n\n```diff\n{diff.rstrip()}\n```\n")
    if left_out:
        print("## Not included\n")
        for path, reason in left_out:
            print(f"- {path} ({reason}): `git show {sha} -- {path}`")


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        # The reader stopped early (for example "| head"): not an error.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(0)

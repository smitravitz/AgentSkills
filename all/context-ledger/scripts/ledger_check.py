"""Check a context ledger: which files are stale, oversized, malformed or missing from the index.

Run from inside the project's git repository:
    python3 ledger_check.py docs/agent-context
    python3 ledger_check.py docs/agent-context --max-tokens 2000

A file is stale when any of its `sources` changed between its `verified_at`
commit and the current commit. Exits with status 1 if any problem is found.
"""

import argparse
import subprocess
import sys
from pathlib import Path

# Rough size estimate: about four characters per token for English and code.
CHARACTERS_PER_TOKEN = 4


def git(*arguments):
    """Run a git command and return (succeeded, output)."""
    result = subprocess.run(["git", *arguments], capture_output=True, text=True)
    return result.returncode == 0, result.stdout.strip()


def read_frontmatter(text):
    """Return the frontmatter fields as a dict, or None when there is none.

    Only the simple `key: value` form the ledger uses is understood;
    `sources` is written as an inline list: [path, path].
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None

    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    # The closing --- was never found.
    return None


def parse_sources(value):
    """Turn "[src/a.py, src/b/]" into ["src/a.py", "src/b/"]."""
    inner = value.strip().strip("[]")
    return [part.strip().strip("'\"") for part in inner.split(",") if part.strip()]


def check_file(path, max_tokens, repository_root):
    """Return a list of problem messages for one ledger file."""
    problems = []
    text = path.read_text(encoding="utf-8")

    # Size: a ledger file too long to read selectively saves nothing.
    estimated_tokens = len(text) // CHARACTERS_PER_TOKEN
    if estimated_tokens > max_tokens:
        problems.append(f"about {estimated_tokens} tokens, over the {max_tokens} limit: split or trim it")

    # Frontmatter: needed to know what the facts depend on.
    fields = read_frontmatter(text)
    if fields is None:
        problems.append("no frontmatter (covers, sources, verified_at)")
        return problems
    for key in ("covers", "sources", "verified_at"):
        if not fields.get(key):
            problems.append(f"frontmatter is missing {key}")
    if not fields.get("sources") or not fields.get("verified_at"):
        return problems

    # Staleness: did any source change since the facts were last checked?
    commit = fields["verified_at"]
    known, _ = git("cat-file", "-e", f"{commit}^{{commit}}")
    if not known:
        problems.append(f"verified_at {commit} is not a commit in this repository")
        return problems

    sources = parse_sources(fields["sources"])
    _, changed = git("diff", "--name-only", f"{commit}..HEAD", "--", *sources)
    changed_files = [line for line in changed.splitlines() if line]
    if changed_files:
        shown = ", ".join(changed_files[:5])
        more = f" and {len(changed_files) - 5} more" if len(changed_files) > 5 else ""
        problems.append(f"stale since {commit}: {shown}{more} changed")

    # Sources that no longer exist point at facts about deleted code.
    for source in sources:
        if not (repository_root / source).exists():
            problems.append(f"source {source} no longer exists")

    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ledger", help="the ledger folder, e.g. docs/agent-context")
    parser.add_argument("--max-tokens", type=int, default=1500, help="size limit per file (default 1500)")
    options = parser.parse_args()

    ledger = Path(options.ledger)
    if not ledger.is_dir():
        sys.exit(f"{ledger} is not a folder")

    inside_repository, top_level = git("rev-parse", "--show-toplevel")
    if not inside_repository:
        sys.exit("run this from inside the project's git repository")
    repository_root = Path(top_level)

    files = sorted(ledger.glob("*.md"))
    index = ledger / "INDEX.md"
    report = {}

    # The index is read every session, so it must exist and stay short.
    if not index.exists():
        report["INDEX.md"] = ["missing: create it so sessions know which files to read"]
    else:
        index_text = index.read_text(encoding="utf-8")
        index_tokens = len(index_text) // CHARACTERS_PER_TOKEN
        if index_tokens > options.max_tokens:
            report["INDEX.md"] = [f"about {index_tokens} tokens, over the {options.max_tokens} limit"]
        for path in files:
            if path.name != "INDEX.md" and path.name not in index_text:
                report.setdefault(path.name, []).append("not listed in INDEX.md")

    # Every topic file: size, frontmatter, staleness.
    for path in files:
        if path.name == "INDEX.md":
            continue
        problems = check_file(path, options.max_tokens, repository_root)
        if problems:
            report.setdefault(path.name, []).extend(problems)

    if not report:
        print(f"{ledger}: {len(files)} files, all current")
        return

    for name in sorted(report):
        for problem in report[name]:
            print(f"{ledger / name}: {problem}")
    sys.exit(1)


if __name__ == "__main__":
    main()

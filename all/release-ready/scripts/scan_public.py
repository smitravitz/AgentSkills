#!/usr/bin/env python3
"""Scan a repository for things that should not be published.

Checks every tracked file (or every file, outside git) for:
  - home-folder paths (/home/<name>, /Users/<name>, C:\\Users\\<name>)
  - email addresses, except noreply and example addresses
  - links to AI chat sessions and session trailers
  - common secret formats (cloud keys, tokens, private key blocks)
  - any term given with --deny (names, handles, client names), case-insensitive
  - SKILL.md frontmatter: name format and folder match, description length
With --history, also scans commit messages for chat links and denied terms.

A line containing "scan-public: ignore" is skipped.

Usage:
  python3 scan_public.py [ROOT] [--deny TERM ...] [--history]
Exits 1 if anything is found.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

# --- What to look for ---
CHECKS = {
    "home path": re.compile(r"(/home/(?!user\b|runner\b)[a-z_][\w.-]*/|/Users/(?!Shared\b)[\w.-]+/|[A-Za-z]:\\Users\\[\w.-]+)"),
    "email": re.compile(r"\b[\w.+-]+@(?!example\.(?:com|org)\b)(?![\w.-]*noreply)[\w-]+(?:\.[\w-]+)+\b"),
    "chat link": re.compile(
        r"(claude\.ai/(?:code|chat|share|project)/\S+|chatgpt\.com/(?:share|c)/\S+"
        r"|gemini\.google\.com/(?:share|app)/\S+|g\.co/gemini/share/\S+"
        r"|claude-session\s*:\s*https?://)", re.I),
    "secret": re.compile(
        r"(AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{36,}|github_pat_\w{22,}|sk-[A-Za-z0-9_-]{20,}"
        r"|xox[abpr]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"),
}
SKILL_NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
IGNORE_MARK = "scan-public: ignore"

parser = argparse.ArgumentParser(description="Find what should not be published.")
parser.add_argument("root", nargs="?", default=".")
parser.add_argument("--deny", action="append", default=[], help="term that must not appear (repeatable)")
parser.add_argument("--history", action="store_true", help="also scan commit messages")
args = parser.parse_args()

root = Path(args.root).resolve()
deny = [re.compile(re.escape(term), re.I) for term in args.deny if term.strip()]
findings = []


def report(where, kind, text):
    findings.append(f"{where}: {kind}: {text.strip()[:100]}")


# --- Which files to scan: tracked files in git, otherwise everything ---
listed = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True)
if listed.returncode == 0:
    files = [root / name for name in listed.stdout.splitlines()]
else:
    files = [path for path in root.rglob("*") if path.is_file() and ".git" not in path.parts]

for path in files:
    if not path.is_file():
        continue
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue  # binary or unreadable
    where_file = path.relative_to(root)

    # --- Line checks ---
    for number, line in enumerate(text.splitlines(), start=1):
        if IGNORE_MARK in line:
            continue
        for kind, pattern in CHECKS.items():
            match = pattern.search(line)
            if match:
                report(f"{where_file}:{number}", kind, match.group(0))
        for pattern in deny:
            if pattern.search(line):
                report(f"{where_file}:{number}", "denied term", line)

    # --- SKILL.md frontmatter ---
    if path.name == "SKILL.md":
        head = re.match(r"^---\n(.*?)\n---", text, re.S)
        if not head:
            report(where_file, "frontmatter", "missing --- block")
            continue
        fields = dict(re.findall(r'^(\w+):\s*"?(.*?)"?\s*$', head.group(1), re.M))
        name, description = fields.get("name", ""), fields.get("description", "")
        if not SKILL_NAME.match(name) or len(name) > 64:
            report(where_file, "frontmatter", f"bad name '{name}'")
        elif name != path.parent.name:
            report(where_file, "frontmatter", f"name '{name}' does not match folder '{path.parent.name}'")
        if not description or len(description) > 1024:
            report(where_file, "frontmatter", f"description is empty or over 1024 characters ({len(description)})")

# --- Commit messages ---
if args.history:
    log = subprocess.run(["git", "-C", str(root), "log", "--all", "--format=%h%x00%B%x01"],
                         capture_output=True, text=True).stdout
    for entry in log.split("\x01"):
        if "\x00" not in entry:
            continue
        commit, message = entry.strip().split("\x00", 1)
        for pattern in [CHECKS["chat link"]] + deny:
            match = pattern.search(message)
            if match:
                report(f"commit {commit}", "message", match.group(0))

for line in findings:
    print(line)
print(f"{len(findings)} finding(s)")
sys.exit(1 if findings else 0)

#!/usr/bin/env bash
# Shared by the hooks in this folder: fails (exit 1) if a piece of text matches any pattern in
# .github/never-publish.txt. Prints only line numbers, so the matched text isn't repeated.
# Usage: check-text.sh <file with the text to check> <what it is, for the message>

set -euo pipefail

text_file="$1"
what="$2"

# The pattern list, found from this script's folder
repo_root="$(cd "$(dirname "$0")/.." && pwd)"
list="$repo_root/.github/never-publish.txt"
if [[ ! -f "$list" ]]; then
  echo "Blocked: $list is missing, so the $what can't be checked." >&2
  exit 1
fi

# Keep only the pattern lines (skip comments and blank lines)
patterns="$(mktemp)"
trap 'rm -f "$patterns"' EXIT
grep -v -E '^(#|[[:space:]]*$)' "$list" > "$patterns"

# Look for matches, and report where
found="$(grep -n -i -E -f "$patterns" "$text_file" | cut -d: -f1 | paste -sd, - || true)"
if [[ -n "$found" ]]; then
  echo "Blocked: the $what has text that must not be published (line $found). See .github/never-publish.txt." >&2
  exit 1
fi

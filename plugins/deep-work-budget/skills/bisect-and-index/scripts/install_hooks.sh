#!/usr/bin/env bash
# Keep the code index warm: refresh it in the background after commits, checkouts,
# merges and rebases. Queries refresh the index anyway, so this only makes the first
# query after a large change fast. Run from inside the repository.
#
# Appends a marked line to existing hooks and never replaces them; running it again
# changes nothing. Refreshes are skipped while a bisect, rebase or merge is in progress.
set -eu

script_dir="$(cd "$(dirname "$0")" && pwd)"
git rev-parse --show-toplevel >/dev/null 2>&1 || { echo "Not inside a git repository."; exit 1; }

# The hooks call a copy of the indexer kept in the git folder, so they work wherever
# this skill is installed. Run this script again after updating the skill.
common_dir="$(cd "$(git rev-parse --git-common-dir)" && pwd)"
mkdir -p "$common_dir/code-index"
cp "$script_dir/code_index.py" "$common_dir/code-index/code_index.py"
marker="# code-index: background refresh"
line="python3 \"$common_dir/code-index/code_index.py\" build --quiet --from-hook >/dev/null 2>&1 &"

# Versioned hooks are shared through the repository: print the lines instead of editing them.
hooks_path="$(git config --get core.hooksPath || true)"
if [ -n "$hooks_path" ]; then
  echo "This repository keeps its hooks in '$hooks_path' (core.hooksPath), which may be shared."
  echo "To refresh the index automatically, add these lines to its post-commit, post-checkout,"
  echo "post-merge and post-rewrite hooks:"
  echo "  $marker"
  echo "  $line"
  exit 0
fi

hooks_dir="$common_dir/hooks"
mkdir -p "$hooks_dir"
for hook in post-commit post-checkout post-merge post-rewrite; do
  file="$hooks_dir/$hook"
  if [ ! -f "$file" ]; then
    printf '#!/bin/sh\n' >"$file"
  fi
  if grep -qF "$marker" "$file"; then
    echo "$hook: already set up"
  else
    if grep -qE '^[[:space:]]*exit([[:space:]]|$)' "$file"; then
      echo "$hook: contains an 'exit' line, so the appended refresh may never run; move it above the exit."
    fi
    printf '%s\n%s\n' "$marker" "$line" >>"$file"
    echo "$hook: refresh added"
  fi
  chmod +x "$file"
done

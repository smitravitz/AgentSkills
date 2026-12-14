#!/usr/bin/env bash
# One-time setup per clone: turns on this repository's git hooks and records which email
# commits must use. Safe to run again.
# Usage: bash .githooks/setup.sh [allowed-email]

set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

# 1. Use the hooks in .githooks/ instead of .git/hooks/
git config core.hooksPath .githooks
chmod +x .githooks/commit-msg .githooks/pre-push

# 2. The email commits must use (your GitHub noreply address)
allowed="${1:-$(git config --get hooks.allowedEmail || true)}"
if [[ -z "$allowed" ]]; then
  echo "Which email should commits use? Find your noreply address under GitHub → Settings → Emails."
  read -r -p "Email: " allowed
fi
git config hooks.allowedEmail "$allowed"
git config user.email "$allowed"

echo "Hooks on (core.hooksPath = $(git config core.hooksPath)); commits must use $allowed."

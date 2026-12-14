#!/usr/bin/env bash
# Removes text that must never be published (chat links, session IDs, keys...) from every
# commit and annotated tag message of a GitHub repository, then force-pushes the result.
# Run it yourself, in a terminal on your own machine. It rewrites published history, so an
# agent should hand it to you and never run it.
#
# Usage: bash scrub_messages.sh OWNER/REPO [pattern-file]
#   pattern-file: one extended regular expression per line. Default: the repository's
#   .github/never-publish.txt, or this skill's assets/never-publish.txt if it has none.
# Needs: git, git-filter-repo 2.47 or later, gh (signed in). Works on Ubuntu and macOS.
#
# What it does, asking before anything changes and again before anything is pushed:
#   1. Mirror-clones the repository into a temporary folder.
#   2. Lists the commits and tags whose messages match a pattern, by line number.
#   3. Deletes the matching lines (the rest of each message stays) with git filter-repo.
#   4. Checks that nothing matches any more.
#   5. Pauses the repository's workflows, so re-pushed tags don't start new releases.
#   6. Force-pushes every branch and tag, then turns the workflows back on.
# Commits after the first changed one get new hashes. Signed commits and tags lose their
# signatures (filter-repo strips them all), so in a signed history every hash changes.

set -euo pipefail

repo="${1:-}"
pattern_arg="${2:-}"
skill_dir="$(cd "$(dirname "$0")/.." && pwd)"

if [ -z "$repo" ]; then
  echo "Usage: bash scrub_messages.sh OWNER/REPO [pattern-file]" >&2
  exit 1
fi

# --- 1. A person at a terminal, and the tools ---
# Answers typed into a terminal are the go-ahead; piped answers don't count.
if [ ! -t 0 ]; then
  echo "Run this yourself in a terminal: it asks you to confirm before rewriting and pushing." >&2
  exit 1
fi
filter_repo_help="$(git filter-repo -h 2>&1 || true)"
case "$filter_repo_help" in
  *--sensitive-data-removal*) ;;
  *)
    echo "Needs git-filter-repo 2.47 or later: brew install git-filter-repo (or pip install git-filter-repo)" >&2
    exit 1
    ;;
esac
if ! gh auth status > /dev/null 2>&1; then
  echo "Needs gh, signed in: gh auth login" >&2
  exit 1
fi

# --- 2. A fresh mirror clone, so every branch and tag is included ---
work="$(mktemp -d)"
clone="$work/repo.git"
echo "Cloning $repo into $work ..."
gh repo clone "$repo" "$clone" -- --mirror --quiet

# --- 3. The patterns (comments and blank lines dropped) ---
patterns="$work/patterns.txt"
if [ -n "$pattern_arg" ]; then
  list_name="$pattern_arg"
  cp "$pattern_arg" "$work/list.txt"
elif git -C "$clone" show HEAD:.github/never-publish.txt > "$work/list.txt" 2> /dev/null; then
  list_name="the repository's .github/never-publish.txt"
else
  list_name="this skill's assets/never-publish.txt"
  cp "$skill_dir/assets/never-publish.txt" "$work/list.txt"
fi
grep -v -E '^(#|[[:space:]]*$)' "$work/list.txt" > "$patterns" || true
if [ ! -s "$patterns" ]; then
  echo "No patterns found in $list_name." >&2
  exit 1
fi

# One --grep per pattern: git log then lists commits matching any of them
grep_args=()
while IFS= read -r pattern; do
  grep_args+=("--grep=$pattern")
done < "$patterns"

# Lists each branch or tag commit, and each annotated tag, whose message matches, with the
# line numbers only (the matched text isn't repeated). Sets match_count.
# Lightweight tags are skipped: they have no message of their own.
show_matches() {
  match_count=0
  for commit in $(git -C "$clone" log --branches --tags -i -E "${grep_args[@]}" --format=%h); do
    line_numbers="$(git -C "$clone" log -1 --format=%B "$commit" | grep -n -i -E -f "$patterns" | cut -d: -f1 | paste -sd, - || true)"
    echo "  commit $commit, line $line_numbers"
    match_count=$((match_count + 1))
  done
  while read -r object_type tag_name; do
    if [ "$object_type" != "tag" ]; then
      continue
    fi
    line_numbers="$(git -C "$clone" for-each-ref --format='%(contents)' "refs/tags/$tag_name" | grep -n -i -E -f "$patterns" | cut -d: -f1 | paste -sd, - || true)"
    if [ -n "$line_numbers" ]; then
      echo "  tag $tag_name, line $line_numbers"
      match_count=$((match_count + 1))
    fi
  done << EOF
$(git -C "$clone" for-each-ref refs/tags --format='%(objecttype) %(refname:short)')
EOF
}

# --- 4. What matches now ---
echo "Messages with lines matching $list_name:"
show_matches
if [ "$match_count" -eq 0 ]; then
  echo "  none. Nothing to clean."
  rm -rf "$work"
  exit 0
fi
echo "$match_count commits and tags have lines that will be deleted. To see one in full:"
echo "  git -C $clone log -1 COMMIT    or    git -C $clone tag -n99 -l TAG"
echo "Rewriting gives new hashes from the first changed commit on, and strips every commit"
echo "and tag signature, so a signed history gets new hashes throughout."
echo
read -r -p "Type $repo to rewrite these messages in the local clone (nothing is pushed yet): " answer
if [ "$answer" != "$repo" ]; then
  echo "Stopped. Nothing changed on GitHub. The clone is in $work."
  exit 1
fi

# --- 5. Delete the matching lines ---
# git filter-repo runs this Python on every commit and tag message. A message with no
# match comes back untouched. Patterns must mean the same in Python as in grep: plain
# classes like [a-z] are fine, POSIX ones like [[:space:]] aren't (step 6 would catch it).
callback='
import os, re
with open(os.environ["SCRUB_PATTERNS"], encoding="utf-8") as pattern_file:
    patterns = [p for p in pattern_file.read().splitlines() if p]
matches = re.compile("|".join("(?:" + p + ")" for p in patterns).encode(), re.IGNORECASE)
lines = message.split(b"\n")
kept = [line for line in lines if not matches.search(line)]
if len(kept) == len(lines):
    return message
return b"\n".join(kept).rstrip(b"\n") + b"\n"
'
SCRUB_PATTERNS="$patterns" git -C "$clone" filter-repo --sensitive-data-removal --message-callback "$callback"

# --- 6. Check ---
echo
echo "Checking the rewritten history:"
show_matches
if [ "$match_count" -ne 0 ]; then
  echo "Stopped: $match_count commits or tags still match, so nothing was pushed." >&2
  echo "A pattern probably uses grep-only syntax. The rewritten clone is in $clone." >&2
  exit 1
fi
echo "  clean: no commit or tag message matches."
echo
read -r -p "Type $repo again to force-push every branch and tag to GitHub: " answer
if [ "$answer" != "$repo" ]; then
  echo "Stopped. Nothing pushed. The rewritten clone is in $clone."
  exit 1
fi

# --- 7. Pause workflows, push, turn them back on ---
# Force-pushing tags would start any workflow that runs on tag pushes, like a release.
paused=""
resume_workflows() {
  for workflow_id in $paused; do
    gh workflow enable "$workflow_id" --repo "$repo" > /dev/null
  done
  if [ -n "$paused" ]; then
    echo "Workflows turned back on."
  fi
}
trap resume_workflows EXIT

active="$(gh workflow list --repo "$repo" --json id,state --jq '.[] | select(.state == "active") | .id')"
for workflow_id in $active; do
  gh workflow disable "$workflow_id" --repo "$repo" > /dev/null
  paused="$paused $workflow_id"
done
echo "Paused workflows:${paused:- none}"

# A mirror clone pushes everything, pull request refs included, which GitHub rejects.
# So push just the branches and tags.
git -C "$clone" config remote.origin.mirror false
while true; do
  if git -C "$clone" push --force origin 'refs/heads/*:refs/heads/*' 'refs/tags/*:refs/tags/*'; then
    break
  fi
  echo
  echo "GitHub refused part of the push. Usually a ruleset blocks force-pushes to main or to tags."
  echo "Add yourself to its bypass list: Settings → Rules → Rulesets → (the ruleset) → Bypass list"
  echo "→ Add bypass → Repository admin → Save. The workflows stay paused meanwhile."
  read -r -p "Press Enter to push again, or Ctrl-C to stop: " _
done

# --- 8. What's left for you ---
cat << EOF

Done: the branches and tags on GitHub no longer have those lines.
Next:
  1. Re-clone. Every old clone still holds the old history, and pushing from one would
     bring it back. Delete your old clone, then:
       gh repo clone $repo
       bash .githooks/setup.sh     (inside the new clone, if the repo has hooks)
  2. Remove any ruleset bypass you added.
  3. This cleaned git history only. Check release notes, pull request descriptions and
     issues on GitHub by hand.
  4. GitHub can still serve the old commits by their hash. To have them purged, contact
     GitHub Support with the "First Changed Commit(s)" filter-repo printed above.
  5. When you're happy, delete the work folder: rm -rf $work
EOF

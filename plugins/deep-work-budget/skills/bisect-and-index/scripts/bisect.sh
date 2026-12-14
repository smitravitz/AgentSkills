#!/usr/bin/env bash
# Find the commit that broke something, with no model in the loop.
#
# Usage: bisect.sh GOOD BAD -- COMMAND [ARGS...]
#   GOOD     a commit, tag or branch where COMMAND passes
#   BAD      a commit where COMMAND fails, often HEAD
#   COMMAND  exits 0 when a commit is good, 1-127 (not 125) when it is bad,
#            and 125 when a commit cannot be tested, for example it does not build
#
# Keep COMMAND's script outside the repository so it exists at every commit.
# Prints the first bad commit and the path of a focus pack: the failing check, its
# output and the commit's diff, most relevant files first. The full log stays in a file.
set -u

# --- Arguments ---
if [ $# -lt 4 ] || [ "$3" != "--" ]; then
  sed -n '4,13p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
fi
good="$1"
bad="$2"
shift 3
cmd=("$@")
script_dir="$(cd "$(dirname "$0")" && pwd)"

# --- Preconditions: a repository, a clean tree, no bisect already running ---
root="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "Not inside a git repository."; exit 2; }
cd "$root" || exit 2
if ! git diff --quiet || ! git diff --cached --quiet; then
  echo "Uncommitted changes: commit or stash them first."
  exit 2
fi
if [ -e "$(git rev-parse --git-path BISECT_LOG)" ]; then
  echo "A bisect is already in progress: end it with 'git bisect reset'."
  exit 2
fi
# Pin both ends to commit ids now: a relative name such as HEAD~50 would move
# once the checks below check out other commits.
good_id="$(git rev-parse --verify --quiet "$good^{commit}")" || { echo "Unknown commit: $good"; exit 2; }
bad_id="$(git rev-parse --verify --quiet "$bad^{commit}")" || { echo "Unknown commit: $bad"; exit 2; }

# --- Always return to the starting checkout; hooks stay off while commits flip ---
original="$(git symbolic-ref --quiet --short HEAD || git rev-parse HEAD)"
quiet_git() { git -c core.hooksPath=/dev/null -c advice.detachedHead=false "$@"; }
pycache=""
bad_output=""
finish() {
  quiet_git bisect reset >/dev/null 2>&1
  quiet_git checkout --quiet "$original" >/dev/null 2>&1
  rm -rf "$pycache" "$bad_output"
}
trap finish EXIT

# Checkouts set file times to now, so a cached build can look up to date when it
# is not. Python's bytecode cache is the common case: point it at an empty folder
# and write nothing, so every commit runs from source.
export PYTHONDONTWRITEBYTECODE=1
pycache="$(mktemp -d "${TMPDIR:-/tmp}/bisect-pycache.XXXXXX")"
export PYTHONPYCACHEPREFIX="$pycache"
log="$(mktemp "${TMPDIR:-/tmp}/bisect-log.XXXXXX")"
bad_output="$(mktemp "${TMPDIR:-/tmp}/bisect-bad-output.XXXXXX")"
started=$(date +%s)

# --- Check both ends first: a wrong GOOD or BAD would send bisect astray ---
quiet_git checkout --quiet "$bad_id" >>"$log" 2>&1 || { echo "Could not check out $bad. Log: $log"; exit 1; }
"${cmd[@]}" >"$bad_output" 2>&1
status=$?
cat "$bad_output" >>"$log"
if [ $status -eq 0 ]; then
  echo "COMMAND passes at BAD ($bad): nothing to find. Log: $log"
  exit 1
fi
quiet_git checkout --quiet "$good_id" >>"$log" 2>&1 || { echo "Could not check out $good. Log: $log"; exit 1; }
"${cmd[@]}" >>"$log" 2>&1
status=$?
if [ $status -ne 0 ]; then
  echo "COMMAND fails at GOOD ($good, exit $status): choose an older GOOD or fix COMMAND. Log: $log"
  exit 1
fi

# --- Bisect ---
quiet_git bisect start "$bad_id" "$good_id" >>"$log" 2>&1 || { echo "git bisect start failed. Log: $log"; exit 1; }
quiet_git bisect run "${cmd[@]}" >>"$log" 2>&1
# Each good, bad or skip verdict in the bisect log is one run of the check; add the two
# end checks above. Newer git quotes the term: "is the first 'bad' commit".
steps="$(quiet_git bisect log 2>/dev/null | grep -cE '^git bisect (good|bad|skip) ')"
tested=$(( steps + 2 ))
first_bad="$(grep -oE "^[0-9a-f]{40,64} is the first '?bad'? commit" "$log" | head -n 1 | cut -d' ' -f1)"
if [ -z "$first_bad" ]; then
  echo "Bisect did not narrow it to one commit (untestable commits skipped?). Last lines of $log:"
  tail -n 15 "$log"
  exit 1
fi
elapsed=$(( $(date +%s) - started ))

# --- Report, and the focus pack for the model ---
pack="$(mktemp "${TMPDIR:-/tmp}/focus-pack.XXXXXX")"
mv "$pack" "$pack.md"
pack="$pack.md"
python3 "$script_dir/focus_pack.py" "$first_bad" --command "${cmd[*]}" --output "$bad_output" >"$pack"
# Details first, the three lines that matter last: output is often cut with "| tail".
definitions="$(awk '/^## /{show = ($0 == "## Changed definitions")} show && /^- /' "$pack")"
count=$(printf '%s\n' "$definitions" | grep -c .)
echo "Changed definitions ($count):"
printf '%s\n' "$definitions" | head -n 8
[ "$count" -gt 8 ] && echo "  ... $((count - 8)) more in the pack"
sed -n 's/^- \(.*\): `git show.*$/Left out of the pack: \1/p' "$pack"
echo "Ran the check $tested times in ${elapsed}s. Full log: $log"
echo "First bad commit: $(git log -1 --format='%h %s (%ad)' --date=short "$first_bad")"
echo "Focus pack ($(wc -l <"$pack" | tr -d ' ') lines), read it next: $pack"

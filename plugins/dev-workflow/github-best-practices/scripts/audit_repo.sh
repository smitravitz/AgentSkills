#!/usr/bin/env bash
# Read-only audit of a GitHub repository's setup: hooks, agent files, workflow safety,
# secrets placement and history. Changes nothing.
# Run from inside the repository: bash audit_repo.sh
# Works on Ubuntu and macOS (bash 3.2+). Uses `gh` for GitHub settings if it's signed in.

set -uo pipefail

ok()   { echo "  [ok]   $1"; }
warn() { echo "  [warn] $1"; }
fix()  { echo "  [fix]  $1"; }

# --- Where we are ---
# This skill's folder, found before moving, for its default never-publish list
skill_dir="$(cd "$(dirname "$0")/.." && pwd)"
if ! root="$(git rev-parse --show-toplevel 2> /dev/null)"; then
  echo "Not inside a git repository." >&2
  exit 1
fi
cd "$root"
echo "Repository: $root"

# --- 1. Git hooks ---
echo
echo "Git hooks"
hooks_path="$(git config --get core.hooksPath || true)"
if [ -z "$hooks_path" ]; then
  if [ -d .githooks ] || [ -d .husky ]; then
    fix "Hook scripts are in the repo but not turned on in this clone. Run: git config core.hooksPath .githooks (or the hook manager's install command)"
  else
    warn "No versioned git hooks. Templates: assets/githooks/ in this skill"
  fi
elif [ -d "$hooks_path" ]; then
  ok "core.hooksPath = $hooks_path"
  for hook in commit-msg pre-push pre-commit; do
    if [ -f "$hooks_path/$hook" ] && [ ! -x "$hooks_path/$hook" ]; then
      fix "$hooks_path/$hook isn't executable, so git skips it. Run: chmod +x $hooks_path/$hook"
    fi
  done
else
  fix "core.hooksPath points at $hooks_path, which doesn't exist"
fi
allowed_email="$(git config --get hooks.allowedEmail || true)"
user_email="$(git config --get user.email || true)"
case "$user_email" in
  *@users.noreply.github.com) ok "Commits use a GitHub noreply address" ;;
  "") warn "No user.email set for this repository" ;;
  *) warn "Commits here use $user_email, not a GitHub noreply address" ;;
esac
if [ -n "$allowed_email" ] && [ "$allowed_email" != "$user_email" ]; then
  warn "user.email differs from hooks.allowedEmail ($allowed_email)"
fi

# --- 2. Agent files ---
echo
echo "Agent files"
if [ -f AGENTS.md ]; then ok "AGENTS.md"; else warn "No AGENTS.md (template: assets/AGENTS.md)"; fi
# Tool adapters are optional: a tool that reads AGENTS.md itself needs none.
# Claude Code's adapter, when present, should only import AGENTS.md.
if [ -f CLAUDE.md ] && [ "$(tr -d '[:space:]' < CLAUDE.md)" != "@AGENTS.md" ]; then
  warn "  CLAUDE.md isn't just @AGENTS.md: the rules can drift, and \"See AGENTS.md\" may not be followed"
fi
# Agent permission settings (Claude Code's format) may only take permissions away.
if [ -f .claude/settings.json ]; then
  ok ".claude/settings.json"
  if grep -q '"deny"' .claude/settings.json; then ok "  has deny rules"; else warn "  no permission deny rules"; fi
  if grep -q '"hooks"' .claude/settings.json; then fix "  has hooks: they run on their own. Keep agent files to deny rules"; else ok "  no hooks"; fi
  if grep -q -E '"(allow|env|apiKeyHelper|enableAllProjectMcpServers|enabledPlugins|extraKnownMarketplaces)"' .claude/settings.json; then
    fix "  grants something (allow, env, MCP or plugin settings): agent files should only take permissions away"
  fi
elif [ -d .claude ]; then
  warn "A .claude/ folder without settings.json: add deny rules (template: assets/claude-settings.json)"
fi
# MCP server files make the repository extend an agent's reach on its own.
for config in .mcp.json .vscode/mcp.json; do
  if [ -e "$config" ]; then fix "$config adds MCP servers: remove it, or say why it's needed"; fi
done
# Other tools' instruction files should point at AGENTS.md, not hold a second rule set.
for config in .cursorrules .cursor/rules GEMINI.md .gemini .codex .continue .github/copilot-instructions.md; do
  if [ -e "$config" ]; then warn "$config: check it only points to AGENTS.md or takes permissions away"; fi
done
if [ -d .claude/hooks ]; then fix ".claude/hooks/ holds agent hooks: move the checks into git hooks and tests"; fi
if [ -f .claude/settings.local.json ] && ! git check-ignore -q .claude/settings.local.json; then
  fix ".claude/settings.local.json is personal but not git-ignored"
fi
list=""
for candidate in .github/never-publish.txt .github/chat-traces.txt; do
  if [ -f "$candidate" ]; then list="$candidate"; fi
done
if [ -n "$list" ]; then ok "Never-publish pattern list: $list"; else warn "No never-publish pattern list (template: assets/never-publish.txt)"; fi

# --- 3. Workflows ---
echo
echo "GitHub Actions workflows"
if [ ! -d .github/workflows ]; then
  warn "No workflows: nothing runs tests on pull requests"
else
  for wf in .github/workflows/*.yml .github/workflows/*.yaml; do
    [ -f "$wf" ] || continue
    name="$(basename "$wf")"

    # Top-level permissions (a line starting at column 0)
    if grep -q -E '^permissions:' "$wf"; then
      ok "$name sets top-level permissions"
    else
      fix "$name has no top-level 'permissions:' block, so it gets the repository default"
    fi

    # Actions pinned by tag or branch instead of a 40-character SHA (local ./ actions are fine)
    unpinned="$(grep -E '^[[:space:]-]*uses:' "$wf" | grep -v -E 'uses:[[:space:]]*\./' | grep -v -E '@[0-9a-f]{40}' | sed -E 's/.*uses:[[:space:]]*//' | sort -u | paste -sd' ' - || true)"
    if [ -n "$unpinned" ]; then
      warn "$name: actions not pinned to a commit SHA: $unpinned"
    fi

    # Secrets used in a workflow with no environment
    if grep -q 'secrets\.' "$wf" && ! grep -q -E '^[[:space:]]+environment:' "$wf"; then
      secret_names="$(grep -o -E 'secrets\.[A-Za-z0-9_]+' "$wf" | sed 's/secrets\.//' | grep -v '^GITHUB_TOKEN$' | sort -u | paste -sd' ' - || true)"
      if [ -n "$secret_names" ]; then
        fix "$name uses repository secrets ($secret_names) with no environment: any workflow on any branch could read them"
      fi
    fi

    # Risky triggers
    if grep -q -E 'pull_request_target|workflow_run' "$wf"; then
      warn "$name uses pull_request_target or workflow_run: these run with secrets; check they never run code from forks"
    fi

    # Free text from an event (titles, bodies, branch names, messages) dropped straight into a
    # line, rather than handed over as a `NAME: ${{ ... }}` value (an env: or with: entry)
    free_text='\$\{\{[^}]*(github\.head_ref|\.title|\.body|\.message|\.head\.ref|\.label\.name|\.head\.label)'
    inlined="$(grep -n -E "$free_text" "$wf" | grep -v -E '^[0-9]+:[[:space:]]+[A-Za-z_][A-Za-z0-9_-]*:[[:space:]]*["'"'"']?\$\{\{' | cut -d: -f1 | paste -sd, - || true)"
    if [ -n "$inlined" ]; then
      fix "$name puts event text (titles, bodies, branch names) straight into a command (line $inlined): pass it through env: and quote it"
    fi
  done
  if [ -f .github/dependabot.yml ] && grep -q 'github-actions' .github/dependabot.yml; then
    ok "Dependabot updates actions"
  else
    warn "Dependabot isn't set to update actions (.github/dependabot.yml)"
  fi
fi

# --- 4. Files and history ---
echo
echo "Files and history"
if [ -f .gitignore ] && grep -q -E '^\.env' .gitignore; then ok ".env is git-ignored"; else warn ".env isn't in .gitignore"; fi
key_files="$(git log --all --name-only --format= | sort -u | grep -i -E '\.(p12|pfx|jks|keystore|pem|key)$|(^|/)\.env$|release-password' || true)"
if [ -n "$key_files" ]; then
  fix "Key-like files have been committed at some point (check and rotate if real):"
  echo "$key_files" | sed 's/^/           /'
else
  ok "No key-like files anywhere in history"
fi
# Commit and tag messages against the never-publish list: the repository's, or this
# skill's own when the repository has none yet
history_list="$list"
if [ -z "$history_list" ]; then
  history_list="$skill_dir/assets/never-publish.txt"
fi
patterns="$(mktemp)"
trap 'rm -f "$patterns"' EXIT
grep -v -E '^(#|[[:space:]]*$)' "$history_list" > "$patterns" 2> /dev/null
if [ -s "$patterns" ]; then
  # Commits: one --grep per pattern, so each matching commit counts once
  grep_args=()
  while IFS= read -r pattern; do
    grep_args+=("--grep=$pattern")
  done < "$patterns"
  commit_hits="$(git log --all -i -E "${grep_args[@]}" --format=%h | wc -l | tr -d ' ')"

  # Annotated tags only: a lightweight tag has no message, and reading one prints the
  # message of the commit it points at, which was already counted
  tag_hits=0
  while read -r object_type tag_name; do
    if [ "$object_type" != "tag" ]; then
      continue
    fi
    matching_lines="$(git for-each-ref --format='%(contents)' "refs/tags/$tag_name" | grep -c -i -E -f "$patterns")"
    if [ "$matching_lines" -gt 0 ]; then
      tag_hits=$((tag_hits + 1))
    fi
  done << EOF
$(git for-each-ref refs/tags --format='%(objecttype) %(refname:short)')
EOF

  if [ "$commit_hits" -gt 0 ] || [ "$tag_hits" -gt 0 ]; then
    fix "$commit_hits commits and $tag_hits annotated tags have messages matching $history_list. To clean them, the user runs scripts/scrub_messages.sh OWNER/REPO from this skill"
  else
    ok "No commit or annotated tag message matches $history_list"
  fi
fi

# --- 5. GitHub settings (needs gh) ---
echo
echo "GitHub settings"
if ! command -v gh > /dev/null || ! gh auth status > /dev/null 2>&1; then
  warn "gh isn't installed or signed in: check rulesets and environments by hand (references/settings-map.md)"
  exit 0
fi
repo="$(gh repo view --json nameWithOwner --jq .nameWithOwner 2> /dev/null || true)"
default_branch="$(gh repo view --json defaultBranchRef --jq .defaultBranchRef.name 2> /dev/null || true)"
if [ -z "$repo" ]; then
  warn "Couldn't read the repository from GitHub"
  exit 0
fi
rules="$(gh api "repos/$repo/rules/branches/$default_branch" --jq '.[].type' 2> /dev/null | sort -u | paste -sd' ' - || true)"
private="$(gh repo view --json isPrivate --jq .isPrivate 2> /dev/null || true)"
if [ -z "$rules" ] && [ "$private" = "true" ]; then
  fix "Nothing on GitHub protects $default_branch: private repositories on the free plan get no rulesets. Keep the pre-push main guard, and add a ruleset once it's public"
elif [ -z "$rules" ]; then
  fix "No ruleset protects $default_branch (Settings → Rules → Rulesets)"
else
  ok "Rules on $default_branch: $rules"
  case " $rules " in *" pull_request "*) ;; *) warn "  pull requests aren't required on $default_branch" ;; esac
  case " $rules " in *" required_status_checks "*) ;; *) warn "  CI checks aren't required on $default_branch" ;; esac
  case " $rules " in *" non_fast_forward "*) ;; *) warn "  force pushes to $default_branch aren't blocked" ;; esac
fi
envs="$(gh api "repos/$repo/environments" --jq '.environments[].name' 2> /dev/null | paste -sd' ' - || true)"
if [ -n "$envs" ]; then ok "Environments: $envs"; else warn "No environments: release secrets can't be limited to tags"; fi
repo_secrets="$(gh secret list --repo "$repo" 2> /dev/null | cut -f1 | paste -sd' ' - || true)"
if [ -n "$repo_secrets" ]; then
  warn "Repository-level secrets (readable by every workflow): $repo_secrets"
fi

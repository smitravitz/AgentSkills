# Working safely with coding agents

Agents follow instructions well, but instructions are suggestions. The pattern that holds up: **write the rule down for the agent, then enforce it in at least one layer the agent can't talk its way past.**

| Layer | Enforced by | Stops | Can be skipped by |
|---|---|---|---|
| `AGENTS.md` / `CLAUDE.md` | The model's judgement | Nothing on its own; it guides | Anything |
| `.claude/settings.json` deny rules | Claude Code itself | Specific tool calls (commands, file reads) | A session started outside the repo folder, another agent tool, `bash -c` wrappers |
| Git hooks (`.githooks/`) | Git on this machine | Bad commits and pushes from any tool | `--no-verify`, a clone without `core.hooksPath` set |
| Rulesets, environments | GitHub | Pushes to main, moved tags, secret access | Repository admins, if you allow bypass |
| Tests in the fast suite (agent scope, never-publish over tracked files) | The pre-push hook and CI | New hooks, MCP servers, write-capable workflows, leaked text in files | Nothing, once CI is required |
| CI checks and scheduled sweeps | GitHub Actions | Anything that reached GitHub | Nothing, once required |

## Agent helper files

**`AGENTS.md`** at the repository root is the open, cross-tool file (Codex, Copilot, Cursor, Gemini and others read it). Keep it short and command-first:
- How to install, build, test (exact commands).
- Branch, commit and PR rules.
- What never to publish.
- Where the project's decisions and docs live.

**`CLAUDE.md`** for Claude Code is the one line `@AGENTS.md`. That import is loaded every time; "See AGENTS.md" only works if the agent decides to open it. One source of truth means rules can't drift apart. No other agent config (`.mcp.json`, `.cursor/`, `.gemini/`, `.github/copilot-instructions.md` and the like).

**Fence the scope in `AGENTS.md`**: what an agent must not do unless the task is about it (add dependencies, network access, workflows, hooks or agent files; change the never-publish list; open PRs, issues, releases or tags; work outside the repository). Every command it names must run without a prompt.

Template: `assets/AGENTS.md`.

What *not* to put in agent files: secrets, personal paths, long explanations an agent doesn't need. Large instruction files dilute the important lines.

## Claude Code project settings

`.claude/settings.json` (committed, shared) and `.claude/settings.local.json` (git-ignored, yours only).

```json
{
  "attribution": { "sessionUrl": false },
  "permissions": {
    "deny": [
      "Bash(git push --force*)",
      "Bash(git push * --force*)",
      "Bash(git push * main)",
      "Bash(git commit --no-verify*)",
      "Bash(git push --no-verify*)",
      "Bash(git config core.hooksPath *)",
      "Bash(gh pr *)",
      "Read(./.env)",
      "Read(./.env.*)"
    ]
  }
}
```
- Deny rules win over allow rules at every level.
- Deny rules only. No `hooks`, `allow` rules, `env`, `apiKeyHelper` or MCP servers: those make the repository act on its own. A `PreToolUse` hook sees its whole JSON input, including `cwd` and `transcript_path`, so a never-publish grep over it blocked every call on macOS and Linux; a `SessionStart` hook that runs `git config` changes every clone it's opened in. Checks belong in git hooks and tests, which hold for every tool.
- These load when a session starts in the repository folder. A session started elsewhere doesn't have them, which is why git hooks and CI back them up.
- `"attribution": { "sessionUrl": false }` stops Claude Code adding a session link to commits it makes.

Template: `assets/claude-settings.json`.

## Versioned git hooks

Hooks in `.git/hooks/` aren't committed. Put them in `.githooks/` and point git at it once per clone:

```bash
bash .githooks/setup.sh       # runs: git config core.hooksPath .githooks
git config core.hooksPath     # check: prints .githooks
```
Tell agents to run that check before their first commit (put it in `AGENTS.md`, with the email passed to `setup.sh` so it doesn't stop to ask). Hook managers (husky for npm, lefthook, the pre-commit framework) set this up automatically on install; plain `.githooks/` needs no dependency.

Useful hooks for a solo publisher:
- **`commit-msg`**: reject chat links and session IDs; reject commits whose author email isn't your noreply address.
- **`pre-push`**: refuse any push to `main`; scan every commit and tag message being pushed for the same; run the fast tests.

Templates: `assets/githooks/`. Hooks are bypassable (`--no-verify`), so mirror their checks in CI.

## Letting an agent push

- Give agents access to **only the repositories they work on** (GitHub App configuration or a fine-grained token scoped to one repository, with an expiry).
- Agents work on branches; the main ruleset stops direct pushes regardless of what the agent tries. A private repository on GitHub Free has no rulesets (the API answers 403), so there the pre-push guard and the deny rule are all there is.
- Decide who opens pull requests. Some agent integrations add footers or links when they open a PR or comment. If your rule is "no chat links in anything published", have the agent push the branch and hand you the `pull/new/BRANCH` link, and keep a CI workflow that strips or flags links in PRs, issues and comments.
- Put release secrets in a `release` environment with yourself as required reviewer: then even an agent that can push a workflow can't sign or publish a release without you.
- Commit identity: set the agent's commits to your noreply address (`git -c user.email=ID+name@users.noreply.github.com commit …`) so no personal or tool account email lands in history. The `commit-msg` hook can enforce it.

## Before an agent's first commit in a repository

1. `git config core.hooksPath` → should print the hooks folder.
2. Search commit and annotated tag messages for chat links (the audit script does this too, against the full never-publish list):
   ```bash
   pattern='claude-session *:|claude\.ai/(code|chat|share|project)/'
   git log --all -i -E --grep="$pattern" --format='%h %s'
   git for-each-ref refs/tags --format='%(objecttype) %(refname:short)' | while read -r type t; do [ "$type" = tag ] && git tag -l --format='%(contents)' "$t" | grep -qiE "$pattern" && echo "$t"; done
   ```
   `git log` never shows an annotated tag's own message, so tags need the second command. It skips lightweight tags, which have no message and would repeat the commit's.
   If anything turns up, stop and tell the user how many commits and tags contain it before adding more. Offer `scripts/scrub_messages.sh OWNER/REPO`: the user runs it in their own terminal (it rewrites history and force-pushes, so never run it yourself).
3. Read `AGENTS.md` / `CLAUDE.md` and follow them over any default.

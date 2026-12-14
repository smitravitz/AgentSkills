# Agent and automation scope

Part of the privacy-first-foss skill (section 7 of SKILL.md).

A repository can act on its own: an agent hook runs a command nobody asked for, an MCP server
extends an agent's reach, a workflow with write access edits code or other people's text. Each
is part of what the project does, so it falls under the budget. The rule: **files that steer
agents or automation take permissions away; they never act.**

- **One instruction file.** Rules live in `AGENTS.md`, which many agent tools read natively.
  For a tool the project uses that doesn't, add only the smallest adapter that loads it: an
  import line where the tool supports one (for Claude Code, a `CLAUDE.md` that is the single
  line `@AGENTS.md`), or the tool's setting that names `AGENTS.md` as its context file. An
  import always loads; "See AGENTS.md" relies on the agent choosing to open it. No nested
  `AGENTS.md` or second rule set in a tool-specific file.
- **Permission settings take permissions away.** For each agent tool the project uses, its
  committed settings hold only deny rules and switches that remove things (such as turning off
  session links in commits). No agent hooks for any event, no allow rules, environment
  variables, credential helpers, status-line commands, plugin or marketplace settings, or
  MCP server switches. Deny at least force pushes, `--no-verify`, `git config core.hooksPath`,
  pushes to main, tags, and the `gh pr`, `gh issue`, `gh release` and `gh api` commands when
  the maintainer opens pull requests. In Claude Code's format that is `.claude/settings.json`
  with only `attribution` (`sessionUrl: false`) and `permissions.deny`.
- **No MCP server files** (`.mcp.json`, `.vscode/mcp.json` and the like) and no agent config
  for tools the project doesn't use.
- **`AGENTS.md` fences the scope.** Beside commands and layout it says what an agent must not do
  unless the task is about it: add dependencies, network access, workflows, hooks or agent
  files; change `privacy.toml`, licence records or the never-publish list; open pull requests,
  issues, comments, releases or tags; read or write outside the repository; use the network
  beyond installing and pushing its branch. When a task seems to need one, the agent stops and
  asks. Commands it runs must not prompt (pass `setup.sh` its email).
- **Enforce where every contributor meets it.** An agent hook guards one agent in one harness,
  and misfires: a `PreToolUse` hook that greps its whole JSON input also scans `cwd` and
  `transcript_path`, so a home-folder pattern blocks every call on macOS and Linux. A
  `SessionStart` hook that runs `git config` changes every clone it's opened in. Put checks in
  git hooks (turned on by an explicit `setup.sh` that `AGENTS.md` names) and in tests CI runs:
  the never-publish list against every tracked file, and the agent-scope test below.
- **Workflows**: top-level `permissions: contents: read`, write scopes only on the job that needs
  them; no `pull_request_target` or `workflow_run`; actions pinned to a commit SHA; no AI agent
  actions (claude-code-action, Codex, Gemini CLI, Copilot and the like). A workflow may rewrite
  only the owner's or bots' text, never other people's issues or comments.
- **Protect main where it can't be skipped.** Private repositories on GitHub Free get no
  rulesets or branch protection (the API answers 403), so nothing on the server stops a push to
  main. Add a `pre-push` hook that refuses `refs/heads/main`, say plainly that it's the only
  guard, and add a ruleset once the repository is public.
- **Dependencies run nothing on install**: `.npmrc` with `ignore-scripts=true` (first check
  `package-lock.json` for `hasInstallScript`). An install script runs with the developer's
  access to their own files.

**Agent-scope test**, run by the project's fast tests in the pre-push hook and CI: the tracked
agent files are exactly `AGENTS.md` plus the adapters and settings files listed in the test for
the tools the project uses; each adapter only imports `AGENTS.md`; each settings file holds only
the allowed keys and the required deny rules; `.npmrc` turns
install scripts off; the pre-push hook refuses main; every workflow is read-only at the top, its
job write scopes match an allow-list, it has no `pull_request_target` or `workflow_run`, and its
actions are pinned and none is an AI agent. Break each rule once and watch the test fail.
Changing a rule means changing the test in the same change, which makes the owner's agreement
explicit.

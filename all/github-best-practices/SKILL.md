---
name: github-best-practices
description: Beginner-proof GitHub workflow for solo publishers working with AI agents. Gives simple, click-by-click steps for where GitHub settings live, protecting main with rulesets, setting up versioned git hooks, writing agent helper files (AGENTS.md, tool adapters, deny-only permission settings), keeping secrets in protected environments, hardening GitHub Actions, planning tests and CI, and using short-lived branches and release tags. Use this whenever the user sets up or audits a repository, asks where a GitHub setting is, adds CI or tests, plans branches or a release, lets an agent commit or push, worries about leaked secrets or chat links, or says they're new to publishing on GitHub, even if they never say "best practices".
---

# GitHub best practices for new publishers

The reader is a capable developer who is new to running public repositories, and who works alongside coding agents. Two things matter most to them: nothing private ever gets published, and the workflow they practise is the one experienced maintainers use. So every answer should:

- **Give the click path or the exact command**, not a description of the idea. "Settings → Rules → Rulesets → New branch ruleset" beats "configure branch protection".
- **Say why in one line.** A rule they understand is a rule they keep.
- **Enforce, don't ask.** An instruction in an agent file shapes what an agent tries; only a git hook, a CI check, a ruleset, an environment rule or a deny rule actually stops it. Prefer the layer that enforces for everyone, and keep agent files to restrictions: they may take permissions away, never act.
- **Teach the habit while doing the task.** When you fix something, name the habit that would have prevented it.

## Start by finding out where the repository stands

Before recommending anything, look. Guessing what someone has set up leads to advice that's wrong or redundant.

1. Run the read-only audit from the repository root:
   ```bash
   bash <skill-dir>/scripts/audit_repo.sh
   ```
   It checks hooks, agent files, workflow permissions, unpinned actions, secrets outside environments, risky triggers, key-like files in history, and commit and annotated tag messages against the never-publish list (the repository's, or this skill's if it has none). It changes nothing.
2. If `gh` is signed in, it also reads the ruleset on the default branch and the repository's environments. If those calls fail, ask the user to check the pages listed in `references/settings-map.md` instead of assuming.
3. Read the repository's own agent files (`AGENTS.md` and any tool-specific adapter or settings) before acting. A repository's rules beat this skill's defaults.

Report findings ranked by what could leak or break first, then what slows them down, then polish.

## The everyday loop

This is the workflow to model in every task, and to explain when the user asks "what should I do now?". Details: `references/branching.md`.

```
main (always releasable, protected)
 └─ one branch per change, named for the change   e.g. download-progress-bar
     ├─ small commits, tests run by hooks before each push
     ├─ push → open a pull request → CI runs the required checks
     ├─ merge when green (squash or merge commit, the repo's choice)
     └─ delete the branch
 tag vX.Y.Z on a green main commit → release workflow builds and publishes
```

- **One change per branch, merged within a day or two.** Short branches rarely conflict and are easy to review. If a change is big, split it into several small branches that each leave main working.
- **Name the branch for the change, not the tool.** `fix-place-on-kill`, not `agent/patch-3`.
- **Never commit to main directly.** The ruleset should make this impossible, not merely discouraged. A private repository on GitHub Free gets no rulesets, so there the pre-push hook's main guard is the only stop: say so, and add the ruleset when the repository goes public.
- **Tag only commits whose checks passed on main.** Look at the commit's checks first; a tag starts a release that users will install.

## Where things go

| Need | Put it in | Why that layer |
|---|---|---|
| Block pushes to main, require CI | Ruleset on the default branch | GitHub enforces it for everyone, agents included |
| Signing keys, store tokens | Environment secrets (`release`) limited to `v*` tags | Repository secrets are readable by any workflow on any branch |
| Stop bad commits locally | `.githooks/` + `git config core.hooksPath .githooks` | Fast feedback before anything leaves the machine |
| Stop an agent's dangerous commands | Each agent tool's permission settings, deny rules only (no hooks, allow rules or MCP servers) | Enforced by the agent tool; a hook would act on its own instead |
| Tell agents how the project works, and what they must not touch | `AGENTS.md`, plus a one-line adapter only for a tool that doesn't read it (e.g. Claude Code's `CLAUDE.md` = `@AGENTS.md`) | One source every agent reads |
| Hold agent files and workflows to those rules | An agent-scope test in the fast tests (see `privacy-first-foss` section 7) | Runs for every contributor in the pre-push hook and CI |
| Catch what slipped through | A scheduled CI workflow | Hooks can be skipped; CI on GitHub can't |

Click paths for every setting: `references/settings-map.md`.

## Procedures

Pick the reference that matches the task and follow it. Each is self-contained.

| Task | Read |
|---|---|
| "Where is the setting for…", first-time repository setup, the settings checklist | `references/settings-map.md` |
| Branch naming, keeping branches short, stacking, hotfixes, tags and versions | `references/branching.md` |
| What to test, where each check runs (hook, PR, release), required checks, flaky tests | `references/testing-ci.md` |
| Workflow permissions, pinning actions, environments, injection, secrets in logs | `references/actions-security.md` |
| Git hooks, AGENTS.md and tool adapters, agent permissions, letting agents push safely | `references/agents.md` |
| Where this guidance comes from, and other skills worth installing | `references/sources.md` |
| Chat links or other never-publish text already in commit or tag messages | Hand the user `scripts/scrub_messages.sh OWNER/REPO` to run in their own terminal (it rewrites history and force-pushes, so never run it yourself) |

Templates you can copy into a repository live in `assets/`:

| Template | Copy to |
|---|---|
| `assets/never-publish.txt` (patterns for chat links, keys, tokens, home paths) | `.github/never-publish.txt` |
| `assets/githooks/` (check-text.sh, commit-msg, pre-push, setup.sh) | `.githooks/`, then `bash .githooks/setup.sh` |
| `assets/claude-settings.json` (Claude Code format; translate the deny rules for other tools) | `.claude/settings.json`, only if the project uses Claude Code |
| `assets/AGENTS.md` | `AGENTS.md` (edit the commands), plus an adapter for each tool in use that doesn't read it |

Adapt the copies to the project (its test command, its email) rather than pasting blindly, and keep every never-publish checker (git hooks, the CI workflow, a test over tracked files) reading the one list.

## Lessons worth repeating

These come from real mistakes. Mention the matching one when it applies.

- **A test must be able to fail.** After fixing a bug, take the fix out and confirm the new test fails, then put it back. A test that passes either way protects nothing.
- **Check a test's setup matches what it assumes.** A test that waits for a first-run tour fails in a project whose test config marks the tour as done. When one test fails in some CI jobs but not others, compare their configs before touching the code.
- **Secrets belong to the job that needs them, and only that job.** Pass secrets in the one step that uses them (`env:` on the step), delete any file made from them with a `trap`, and keep them in an environment so other workflows can't read them.
- **Pins beat tags.** `actions/checkout@v6` can be moved by whoever controls that tag; a 40-character commit SHA can't.
- **Agents open pull requests through integrations that may add links or footers.** If the user forbids chat links in published text, let them open the PR from the pushed branch, and back the rule with a git hook and a CI check.
- **Agent hooks act on their own, and misfire.** A `PreToolUse` hook that grepped its whole JSON input also scanned `cwd` and `transcript_path`, so its home-folder pattern blocked every tool call on macOS and Linux; a `SessionStart` hook ran `git config` in every clone. Use deny rules, git hooks and tests instead.
- **A workflow edits only its owner's text.** Rewriting a stranger's issue (say, deleting the paths in their stack trace) is the repository acting beyond its scope.
- **Rewriting history doesn't unpublish.** Once something private is pushed, GitHub may keep serving it by commit hash. Rotate the secret first, then clean up (`references/actions-security.md`, "If a secret leaks").

## When you're unsure

- GitHub's interface changes. If a click path doesn't match what the user sees, search docs.github.com for the setting's name rather than guessing.
- If a change touches settings the agent can't reach (rulesets, environments, secrets), write the exact steps for the user and stop; don't look for a workaround.
- If a request would weaken an enforcement layer (`--no-verify`, deleting a hook, bypassing a ruleset), say what it would expose and offer the safe route instead.

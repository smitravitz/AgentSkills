# Sources and skills worth knowing

What this skill drew on, and other agent skills you can install alongside it. Install third-party skills only after reading their SKILL.md: a skill is instructions your agent will follow.

## Agent skills

| Skill | What to take from it | Install |
|---|---|---|
| obra/superpowers: `finishing-a-development-branch` | Verify tests → present options (merge, PR, keep, discard) → execute → clean up. Refuses to proceed on failing tests | `npx skills add obra/superpowers --skill finishing-a-development-branch` |
| obra/superpowers: `using-git-worktrees`, `test-driven-development` | Isolated workspaces per branch; red-green-refactor | same repository |
| trailofbits/skills: `agentic-actions-auditor` | Audits workflows that run AI agents in CI for prompt-injection paths from issues and PRs | `/plugin marketplace add trailofbits/skills` |
| basecamp `harden-github-actions` | Fix-or-suppress guide for zizmor findings; SHA pinning with pinact | via skills registries |
| `zizmor` skill (platform-skills) | Pinning policy choices (hash-pin vs ref-pin) and a zizmor CI gate | via skills registries |
| netresearch/git-workflow-skill | Branching, commit conventions, PR workflow, CI patterns in separate references | `npx skills add https://github.com/netresearch/git-workflow-skill --skill git-workflow` |
| affaan-m/everything-claude-code: `git-workflow` | Branching-strategy comparison, Conventional Commits, PR template | `npx skills add https://github.com/affaan-m/everything-claude-code --skill git-workflow` |

## Official documentation

- GitHub: Secure use reference for Actions — https://docs.github.com/en/actions/reference/security/secure-use
- GitHub: Deployments and environments — https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments
- GitHub: About rulesets — https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets
- Git: githooks and `core.hooksPath` — https://git-scm.com/docs/githooks
- Claude Code: permissions — https://code.claude.com/docs/en/permissions
- Claude Code: hooks — https://code.claude.com/docs/en/hooks
- AGENTS.md — https://agents.md
- DORA: trunk-based development — https://dora.dev/capabilities/trunk-based-development/

## Tools

- zizmor — static analysis for GitHub Actions workflows
- pinact — pins `uses:` lines to commit SHAs
- gitleaks / betterleaks — secret scanning in hooks and CI
- git filter-repo — rewriting history to remove leaked data

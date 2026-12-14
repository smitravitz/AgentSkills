# Notes for coding agents

<!-- Copy to the repository root as AGENTS.md. For an agent tool that doesn't read AGENTS.md, add a one-line adapter that imports it (for Claude Code: a CLAUDE.md holding @AGENTS.md). -->

## Commands
- Install: `npm ci`
- Fast tests (run before every push): `npm test`
- Type check: `npm run typecheck`
- Full checks (what CI runs): `npm run test:e2e`

## Agent scope
Do the task you were given, inside this repository, and nothing else.
- Don't add or change dependencies, network access, GitHub workflows, git hooks, agent files
  (`AGENTS.md`, tool adapters, agent permission settings), `.npmrc` or `.github/never-publish.txt` unless the
  task is about them. If the task seems to need one of these, stop and ask.
- No agent hooks, MCP servers or allow rules: agent permission settings may only take
  permissions away.
- Don't open pull requests, issues, comments, releases or tags, and don't post anywhere.
- Don't read or write outside this folder. The only network use is installing dependencies and
  `git push` of your branch.

## Branches and commits
- Never commit to `main` (the pre-push hook refuses pushes to it). One branch per change, named for the change (`fix-search-focus`), no tool or agent names.
- Commit as `ID+USER@users.noreply.github.com` only.
- Before the first commit in a session: `git config core.hooksPath` must print `.githooks`. If not, run `bash .githooks/setup.sh ID+USER@users.noreply.github.com`.
- Never use `--no-verify`, never edit the hooks to get past them. If a hook blocks you, fix what it found.
- Push the branch and give the maintainer the link `https://github.com/OWNER/REPO/pull/new/BRANCH`. The maintainer opens pull requests and merges.

## Never publish
Anything matching `.github/never-publish.txt`: links to AI chat sessions, keys, tokens, local home-folder paths, personal email addresses. Not in commits, tags, PRs, issues, comments, release notes, code or docs.

## Tests
- A bug fix comes with a test that fails without the fix. Check that by removing the fix once.
- If a test fails in some CI jobs but not others, compare the jobs' configs before changing code.

## Releases
- Tags (`vX.Y.Z`, annotated) go only on `main` commits whose checks all passed. The maintainer decides when to release.

## Where things are
- Architecture decisions: `docs/adr/`
- Release process: `docs/development.md`

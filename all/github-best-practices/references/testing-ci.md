# Tests and CI that pull their weight

## Run each check at the cheapest place that catches it

| Stage | Time budget | Run | Why here |
|---|---|---|---|
| Editor / on save | seconds | Formatter, type checker | Instant feedback |
| `pre-commit` hook | < 5 s | Format check, secrets scan of staged files, commit message rules | Stops mistakes before they're in history |
| `pre-push` hook | < 1 min | Unit tests, lint, chat-link/secret scan of the commits being pushed | Nothing broken or private leaves the machine |
| Pull request CI | < 15 min | Full unit + integration tests, end-to-end tests, build, privacy/licence audits | The gate main relies on; can't be skipped locally |
| Release (tag) | as long as needed | Signed build, checks against real data, smoke tests of the built artefact | Only what ships gets the slow, expensive checks |
| Scheduled (daily) | any | Sweep of everything published, dependency audit | Catches what slipped through or what changed outside the repo |

Hooks are a convenience for you; CI is the enforcement. Anything that must hold, check in CI too.

## What to test

- **Most tests: small and fast.** Pure functions, parsers, data formats. Run in milliseconds, so they can run on every push.
- **Some: integration.** A real module talking to a real file or worker, no network.
- **Few: end-to-end.** A real browser or device doing what a person does. Slow and brittle, so test the journeys people rely on, not every pixel.
- **Test behaviour, not implementation.** Name the test for what the person experiences ("comes back to where the person left the list"), so it survives refactors.
- **Bug fix → test first.** Write the test that reproduces the bug, watch it fail, fix, watch it pass. Then remove the fix once more and confirm the test fails: a test that passes either way protects nothing.

## Making CI reliable

- **Required checks = the jobs that guard main.** Add them in the main ruleset. Keep job names unique across workflows, or the ruleset can't tell them apart.
- **Fail fast, then thorough.** Put quick jobs (types, unit tests) first; they report in a minute while the slow ones run.
- **Matrix only what users run.** Two Node versions you support, desktop and phone browsers. Each extra cell costs time on every push.
- **Cache dependencies** (`actions/setup-node` with `cache: npm`, Gradle cache) and use `npm ci`, not `npm install`, so CI installs exactly the lockfile.
- **Pin tool versions** (Node, Playwright container tag) so CI doesn't change under you.
- **Retries hide problems.** One retry in CI is fine for flaky end-to-end tests; if a test needs it often, fix the test.
- **When a test fails in some jobs but not others, diff the configs first.** Different projects can start from different state (a stored setting, a first-run flag, a viewport). The test may be right and its setup wrong.
- **Upload reports on failure only** (`if: failure()`), with a short retention, so artefacts don't pile up or leak data.

## Reading a red check

```bash
gh run list --limit 5
gh run view RUN_ID --log-failed            # just the failing steps
gh api repos/OWNER/REPO/commits/SHA/check-runs --jq '.check_runs[] | "\(.name): \(.conclusion)"'
```
Read the first error, not the last; later failures are often fallout.

## Minimal CI to start from

```yaml
name: CI
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read            # least privilege by default
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true  # a new push cancels the old run
jobs:
  test:
    name: Tests
    runs-on: ubuntu-24.04
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@<full-sha> # vX.Y.Z
        with:
          persist-credentials: false
      - uses: actions/setup-node@<full-sha> # vX.Y.Z
        with:
          node-version: 22
          cache: npm
      - run: npm ci
      - run: npm run typecheck
      - run: npm test
```
Replace `<full-sha>` with real commit SHAs (see `actions-security.md`).

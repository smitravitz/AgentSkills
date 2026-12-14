# GitHub Actions without leaks

A workflow is code that runs with your secrets and a token that can write to your repository. Treat changes to `.github/workflows/` with the same care as changes to the release signing key.

## The checklist

1. **Least privilege by default.** At the top of every workflow:
   ```yaml
   permissions:
     contents: read
   ```
   Grant more per job, only what it needs (`contents: write` to publish a release, `pages: write` to deploy Pages).
2. **Secrets live in an environment, not the repository.** Anyone, or any agent, who can push a workflow file to any branch can read repository secrets. Environment secrets only reach jobs that name the environment, and the environment decides which branches or tags may use it:
   ```yaml
   jobs:
     android:
       environment: release        # secrets come from here; allowed only for v* tags
   ```
   Settings → Environments → `release` → Deployment branches and tags → Selected → tag `v*`. Add yourself as a required reviewer if you want to approve each release.
3. **Give secrets to one step.** Use `env:` on the step that needs them, never on the job or workflow.
4. **Clean up files made from secrets, even on failure.**
   ```bash
   keystore="$RUNNER_TEMP/release.p12"
   trap 'rm -f "$keystore"' EXIT
   echo "$ANDROID_KEYSTORE_BASE64" | base64 --decode > "$keystore"
   ```
5. **Non-secrets aren't secrets.** A key alias or app ID belongs in a repository **variable** (`vars.NAME`). Stored as a secret, it gets masked as `***` everywhere it appears in logs, including unrelated words.
6. **Pin third-party actions to a full commit SHA**, with the version as a comment, and let Dependabot update them:
   ```yaml
   - uses: actions/checkout@<40-character commit SHA of the release> # vX.Y.Z
   ```
   Look up the SHA of a release tag rather than copying one from an example: `gh api repos/actions/checkout/commits/vX.Y.Z --jq .sha`.
   Tools that do the pinning for you: `pinact run`, or `zizmor --fix`. Local actions (`uses: ./.github/actions/x`) are already pinned to your commit.
7. **Never put `${{ github.event.* }}` text straight into `run:`.** Titles, branch names and comment bodies are attacker-controlled. Pass them through `env:` and quote the variable. Validate anything that becomes a command argument (a tag name matched against `^v[0-9]+\.[0-9]+\.[0-9]+$`).
8. **Avoid `pull_request_target` and `workflow_run`** unless you know exactly why. They run with secrets on code from forks.
9. **`persist-credentials: false` on checkout** unless a later step pushes, so the token isn't left in `.git/config` for every later step to read.
10. **Scan workflows.** `zizmor .github/workflows` finds most of the above; run it in CI when workflow files change.

## Dependabot for actions and packages

`.github/dependabot.yml`:
```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule: { interval: weekly }
  - package-ecosystem: npm
    directory: /
    schedule: { interval: weekly }
```
Each update arrives as a pull request, so it goes through CI like any other change.

## Checking a release for leaks

```bash
# Names of secrets each workflow uses, and whether the job names an environment
grep -n -E 'secrets\.|environment:' .github/workflows/*.yml
# Scan the latest release run's log for anything key-shaped
gh run list --workflow release.yml --limit 1
gh run view RUN_ID --log | grep -nE 'BEGIN .*PRIVATE KEY|MII[A-Za-z0-9+/]{40}' || echo "nothing key-shaped"
# Key-like files anywhere in history
git log --all --name-only --format= | sort -u | grep -iE '\.(p12|pfx|jks|keystore|pem|key)$|\.env$'
```
Masking (`***`) hides exact secret values in logs. It doesn't catch a secret that was transformed (base64-decoded, split, URL-encoded) before printing, so never print secrets at all.

## If a secret leaks

Order matters: make the leaked thing useless first, then clean up.
1. **Rotate or revoke** the secret (new token, new password). For an Android signing key, you can't swap the key without breaking updates, so this is why it must never leak: contact the store about key upgrade options.
2. Delete the CI runs whose logs show it (Actions → run → ··· → Delete workflow run).
3. Remove it from the files and, if it was committed, rewrite history (`git filter-repo --sensitive-data-removal`) and force-push every branch and tag. When it's in commit or tag messages (a chat link, a token pasted into a message), the user runs `scripts/scrub_messages.sh OWNER/REPO`, which does this step and pauses workflows during the push.
4. GitHub may still serve old commits by their hash: ask GitHub Support to purge them.
5. For text edited on GitHub (PR descriptions, comments), delete the old revisions from the "edited" menu.

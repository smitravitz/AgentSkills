# Settings map: where everything lives

GitHub renames pages now and then. If a path below doesn't match, search the setting's name in the Settings sidebar's filter box or on docs.github.com.

Two different "Settings" exist:
- **Repository settings:** the ⚙️ **Settings** tab on the repository page. Applies to that repository.
- **Account settings:** your avatar (top right) → **Settings**. Applies to everything you own.

## First-time setup checklist (a new public repository)

Do these in order. Each line says what it prevents.

| # | Where | Set | Prevents |
|---|---|---|---|
| 1 | Account → **Emails** | Tick **Keep my email addresses private** and **Block command line pushes that expose my email** | Your real email appearing in public commits |
| 2 | Repo → **General** → Pull Requests | Allow the merge style you use; tick **Automatically delete head branches** | Piles of stale branches |
| 3 | Repo → **Rules** → **Rulesets** → **New branch ruleset** | Target: default branch. Rules: Restrict deletions, Block force pushes, Require a pull request before merging, Require status checks to pass (pick your CI jobs) | Direct or forced pushes to main, merging red builds |
| 4 | Repo → **Rules** → **Rulesets** → **New tag ruleset** | Target: `v*`. Rules: Restrict updates, Restrict deletions | A release tag being moved to different code after people installed it |
| 5 | Repo → **Actions** → **General** | Workflow permissions: **Read repository contents and packages permissions**. Untick "Allow GitHub Actions to create and approve pull requests" unless you need it. Fork pull request workflows: require approval for outside contributors | Workflows with more power than they need |
| 6 | Repo → **Environments** → **New environment** `release` | Deployment branches and tags: **Selected branches and tags** → add tag rule `v*`. Optionally add yourself as a required reviewer | Any workflow except a tagged release reading release secrets |
| 7 | Repo → **Environments** → `release` → **Environment secrets** | Move signing keys and store tokens here; delete the repository-level copies | Same as above |
| 8 | Repo → **Advanced Security** (older name: Code security and analysis) | Turn on Dependabot alerts, Dependabot security updates, Secret scanning, Push protection, Private vulnerability reporting | Known-vulnerable dependencies, pushed tokens, public bug reports of security holes |
| 9 | Repo → **Integrations** → **GitHub Apps**, and Account → **Applications** | Check which apps can write to the repository; limit agent apps to the repositories they need | An integration with wider access than you meant |

After step 3, open a test pull request and confirm the required checks appear and block merging until green. A required check that never reports (wrong job name) blocks merging forever; the fix is to pick the job name exactly as it appears on a pull request's checks list.

## Find-it table

| I want to… | Go to |
|---|---|
| Protect main | Repo → Rules → Rulesets (preferred) or Repo → Branches (classic rules) |
| Make CI required | The ruleset above → Require status checks to pass → Add checks |
| Stop release tags being moved | Repo → Rules → Rulesets → New tag ruleset |
| Store a secret for one workflow job | Repo → Environments → (name) → Environment secrets |
| Store a secret for all workflows | Repo → Secrets and variables → Actions (avoid for signing keys) |
| Store a non-secret value (like a key alias) | Repo → Secrets and variables → Actions → **Variables** tab |
| See or re-run CI | Repo → Actions tab |
| Delete an old CI run (e.g. one that logged something) | Actions tab → the run → ··· → Delete workflow run |
| Turn on GitHub Pages from a workflow | Repo → Pages → Source: GitHub Actions |
| See who and what can push | Repo → Collaborators and teams; Repo → Integrations → GitHub Apps; Repo → Deploy keys |
| Revoke an agent's or app's access | Account → Applications → Installed GitHub Apps → Configure |
| Create a narrow token for a script | Account → Developer settings → Personal access tokens → **Fine-grained tokens** (one repository, only the permissions needed, an expiry date) |
| Delete an old version of an edited PR description or comment | Open the text → the "edited" label → pick the revision → Delete revision |

## Setting things from the terminal

`gh` can do many of these; it's handy for checking, but click through the UI the first time so you know what each option means.

```bash
gh api repos/OWNER/REPO/rulesets                       # list rulesets
gh api repos/OWNER/REPO/environments                   # list environments
gh secret list --repo OWNER/REPO                       # repository secrets (names only)
gh secret list --repo OWNER/REPO --env release         # environment secrets
gh secret set NAME --repo OWNER/REPO --env release < file
gh variable set ANDROID_KEY_ALIAS --repo OWNER/REPO --body my-app-release
```

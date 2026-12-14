# Branches, pull requests and releases

## The model: GitHub Flow with short branches

For a solo publisher or a small team, use one long-lived branch, `main`, and short-lived branches for every change. This is GitHub Flow kept close to trunk-based development: branches live hours to a couple of days, not weeks. Skip Git Flow (`develop`, `release/*`, `hotfix/*` branches); it adds ceremony a small project doesn't need.

Why short: the longer a branch lives, the further it drifts from main, and the merge becomes a project of its own. Small branches merge cleanly and are easy to review, including by you a week later.

## Naming

- Name it for **what changes**, in kebab-case: `download-progress-bar`, `fix-place-on-kill`, `relicense-mpl`.
- Leave tool and agent names out (`claude/…`, `copilot-…`). The name lands in merge commits and the PR list forever.
- Prefixes like `fix-` or `docs-` are optional; consistency matters more than the scheme.

## Lifecycle of one change

```bash
git switch main && git pull                 # start from the latest main
git switch -c fix-place-on-kill             # one branch, one change
# …edit, run the fast tests, commit small steps…
git push -u origin fix-place-on-kill        # hooks run here (pre-push)
```
Then open the pull request from the link `git push` prints (or `https://github.com/OWNER/REPO/pull/new/BRANCH`). CI runs. Merge when green. The branch is deleted automatically if you ticked that setting.

Write the PR description for your future self: what changed, why, how you tested it, and anything a reviewer should look at first.

## When main moves while your branch is open

```bash
git fetch origin
git merge origin/main        # simplest, safe on shared branches
# or, on a branch only you use:
git rebase origin/main && git push --force-with-lease
```
`--force-with-lease` refuses to overwrite work you haven't seen; never use plain `--force` on a pushed branch.

## A change too big for one branch

Split it so each branch leaves main working:
1. Preparatory refactor (no behaviour change) → merge.
2. The new code, switched off or not yet reachable → merge.
3. Switch it on → merge.

If step 2 needs step 1 unmerged, branch from step 1's branch ("stacking") and retarget the PR to main after step 1 merges.

## Merge styles

| Style | History looks like | Good for |
|---|---|---|
| Squash | One commit per PR on main | Messy work-in-progress commits; easiest history to read |
| Merge commit | Every commit plus a merge commit | Branches whose individual commits are meaningful |
| Rebase | Every commit, no merge commit | Linear history fans |

Pick one per repository and disable the others in Settings → General, so nobody (or no agent) picks differently.

## Releases and versions

- Use semantic versions `vMAJOR.MINOR.PATCH`: patch for fixes, minor for new features, major for breaking changes. Before 1.0, minor can break things.
- Tag only a commit on main whose checks are green:
  ```bash
  git switch main && git pull
  gh api repos/OWNER/REPO/commits/main/check-runs --jq '.check_runs[] | "\(.name): \(.conclusion)"'
  git tag -a v0.7.5 -m "Short summary; another change; a third"
  git push origin v0.7.5
  ```
- Use an **annotated** tag (`-a`): it carries a message, a date and an author, and many release workflows use its message as release notes. A plain tag has none of those.
- Never move or delete a published tag; make a new patch version instead. A tag ruleset enforces this.
- Releases already published keep the licence and contents they shipped with; changing course later applies to new releases.

## Hotfixes

Same loop, just faster: branch from main, fix, add the test that would have caught it, merge, tag a patch version. No special branch type needed.

## Cleaning up

```bash
git fetch --prune                                  # forget branches deleted on GitHub
git branch --merged main | grep -v '^\*\| main$'   # local branches already merged
git branch -d BRANCH                               # delete one (refuses if unmerged)
```

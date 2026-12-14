---
name: "dev-workflow"
description: "Run the whole dev-workflow toolkit on one coding task in a single command: safe GitHub workflow, a survey of the code it touches, test-first changes, isolate-first debugging, PR text and release prep. Use only when the user invokes /dev-workflow, or asks for the whole dev workflow or all the dev-workflow skills."
---

# Dev Workflow

Load the skills below (with the agent tool's skill loader, or by reading each skill's
`SKILL.md` where there is none), then do the user's task with them in force. Each skill's own
rules govern its part of the work. Load only the ones the task needs, each when its step in the
work order starts, so skills for later steps cost nothing if the task ends early.

## 1. Load the skills

1. `github-best-practices`: always, when the task is in a git repository. It governs branches,
   commits, hooks, CI, secrets and what may be published.
2. `improve-project`: in its survey mode when the task changes code; in its own modes when the
   request is a review ("review my branch" → `review`, "what's next" → `next`, "architecture"
   → `architecture`).
3. `tdd`: when the task adds or changes behaviour.
4. `isolate-first-debugging`: when the task starts from a bug, an error, a failing test or a
   broken build.
5. `bisect-and-index` (deep-work-budget plugin, where installed): when a bug is a regression
   with a known-good commit or tag, or a search in a large repository returns more than a screen.
6. `pr-description`: when the task ends in a pull request, at the ship step.
7. `release-ready`: when the task is a release, a version bump, a tag, or making a repository
   public.

Where a tool namespaces skills by plugin, use the prefixed names (`dev-workflow:tdd` and so on).

## 2. Say what loaded

In one line before starting work, list the skills that loaded and any that were skipped with
the reason, e.g. "Loaded github-best-practices, isolate-first-debugging and tdd. Skipped
improve-project (a one-line fix with a known cause)."

## 3. Work order

1. Ready the repository: github-best-practices' checks before a first commit, then a branch
   named for the change.
2. Survey: improve-project's recon of the parts the task touches.
3. For a bug, find the one cause with isolate-first-debugging before changing anything; for a
   regression with a known-good commit, bisect-and-index's `git bisect run` finds it without
   reading history. The regression test becomes tdd's first red test.
4. Build test-first with tdd.
5. Ship: github-best-practices' loop: commit, push the branch, check CI, hand over the
   pull-request link with pr-description's text.
6. Release, when asked: release-ready's scan, then the version bump, changelog and tag.

When two skills disagree, the more specific one wins for its own area: tdd for how tests are
written, isolate-first-debugging for how a bug is diagnosed, github-best-practices for
branches, CI and releases. The repository's own agent files win over all of them.

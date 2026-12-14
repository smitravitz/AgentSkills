# Plan template and plan-writing rules

Read when: about to write, refresh or tighten a plan (any mode's picks, `plan`, `review-plan`).

## Before writing

Record `git rev-parse --short HEAD` first. Plans go in `plans/NNN-slug.md` with an index `plans/README.md`. If `plans/` exists from an earlier run, reconcile: monotonic numbering, skip planned or rejected findings, mark superseded plans stale. **Excerpts come from your own reads, never from a subagent's report.**

## Plan skeleton

Each plan, for the weakest plausible executor:

```markdown
# Plan NNN: <what will be true after this plan>

> Executor: follow step by step; run every verification and confirm its result before moving on;
> on any STOP condition, stop and report. Update this plan's row in plans/README.md when done
> (unless a reviewer dispatched you).
> Drift check first: `git diff --stat <SHA>..HEAD -- <in-scope paths>`; if in-scope files changed,
> compare the excerpts below with the live code; a mismatch is a STOP condition.

## Status
Priority P1|P2|P3 · Effort S|M|L · Risk LOW|MED|HIGH · Depends on <plans or none> ·
Category · Project type · Planned at `<SHA>`, <date> · Issue <url, only with --issues>

## Why this matters
2–5 sentences: the problem, its cost, what improves.

## Current state
Files with one line each on their role; short excerpts with file:line; the conventions to match
with one exemplar file; the CONTEXT.md terms, DESIGN.md tokens/components and ADR constraints
that apply, quoting the specific lines (the executor hasn't read those docs).

## Commands
| Purpose | Command | Expected on success |  (install, typecheck, tests, lint: verified in recon, not guessed)

## Suggested executor toolkit (only when relevant)
Skills the executor should use if available, and for what step; docs worth reading first.

## Scope
In scope (the only files to modify). Out of scope (tempting neighbours not to touch), each with why.

## Git workflow
Branch `advisor/NNN-<slug>` (or the repo's convention), a commit per step or logical unit, message style matching an example from `git log`. Don't push or open a PR unless told to.

## Steps
### Step 1: <imperative>
Exact files and symbols; what to change. Verify: `<command>` → <expected result>.

## Test plan
New tests (file, cases: happy path, the regression, named edge cases), modelled on <existing test>.

## Done criteria
Machine-checkable boxes: typecheck exits 0, tests pass including N new ones, a grep for the old
pattern returns nothing, `git status` shows only in-scope files, index row updated.

## STOP conditions
Specific to this plan's risks: excerpts don't match; a verification fails twice; an out-of-scope
file would need touching; <key assumption> turns out false.

## Maintenance notes
What future changes interact with this, what a reviewer should scrutinize, what was deferred.
```

## Index

Index `plans/README.md`: generated date and project profile; an execution-order table (Plan, Title, Priority, Effort, Depends on, Status: TODO | IN PROGRESS | DONE | BLOCKED (reason) | REJECTED (reason)); dependency notes; findings considered and rejected.

## Before finishing each plan

Before finishing each plan, check: executable from the plan and repo alone; every verification a command with an expected result; exact files and symbols everywhere; STOP conditions specific, not boilerplate; "Why this matters" plus "Done criteria" enough for a reviewer; no secret values; SHA filled in and the drift-check paths match Scope.

# Closing the loop: execute, reconcile, issues

Read when: `execute <plan>`, `reconcile`, or the `--issues` modifier. Read only the section for the invocation in hand.

## execute

Preconditions: a git repo; the plan exists and its dependencies are DONE; its drift check passes (otherwise reconcile it first). Spawn one general-purpose subagent with worktree isolation (default a cheaper model such as sonnet, or the one the user names, e.g. `execute 003 haiku`). If the host can't spawn subagents in an isolated worktree, say so and hand the plan over for manual execution. Inline the full plan text (the worktree has only committed files) and this preamble: follow it step by step; run every verification; touch only in-scope files; stop on any STOP condition; commit in the worktree per the plan; skip updating `plans/README.md` (the reviewer does); report only what tool results prove. Report format: `STATUS: COMPLETE | STOPPED`, per-step results, `STOPPED BECAUSE`, `FILES CHANGED`, `NOTES`.

Review like a tech lead, never fixing anything yourself: re-run every done criterion in the worktree (expect a dependency install first); check the diff against the in-scope list (anything outside fails); read the whole diff against "Why this matters" and the conventions; read what the new tests actually assert. Documented, minimal, in-scope deviations are judged on merit; undocumented ones fail. Verdict: **APPROVE** (mark DONE; show the user the diff summary, worktree and branch; merging is their call), **REVISE** (specific feedback to the same executor, at most 2 rounds), or **BLOCK** (mark BLOCKED with the reason, rewrite the plan with what was learned, tell the user).

## reconcile

DONE: spot-check cheap done criteria on HEAD. BLOCKED: investigate, then rewrite or mark REJECTED. Stale IN PROGRESS: flag it and check any worktree. TODO: run the drift check; refresh excerpts and SHA, or mark REJECTED if the finding is gone. Report what's verified, refreshed, rejected and ready.

## --issues

Only with the flag. Check `gh auth status` and a GitHub remote (else write plans and say why issues were skipped). Check `gh repo view --json visibility`: if public, warn and get explicit confirmation before publishing anything about a vulnerability or credential location. Confirm the titles once, then `gh issue create --title <title> --body-file <plan>`, with labels only if they exist or can be created without error. Record each URL in the plan and the index.

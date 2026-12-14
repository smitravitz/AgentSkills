---
name: "isolate-first-debugging"
description: "Use when troubleshooting any bug, error, failing test or broken build: rank likely causes, run the cheapest decisive check first, fix with the smallest diff."
---

# Isolate-First Debugging

Goal: find the ONE cause of the creaking door. Do not rebuild the house.

## 1. Frame (no tool calls yet)
- Restate the symptom in one line: expected vs actual.
- Ask: what changed? Check `git log -5`, `git diff`, recent dependency/config/env changes. Recent change is the #1 suspect.
- Read the full error message and stack trace. The exact file/line usually narrows it to one place.

## 2. Rank hypotheses
Write 2-4 candidate causes, max. For each:
- Likelihood (high/med/low) and why
- The cheapest check that would confirm or kill it (one command, one file read, one print)

Pick by likelihood / cost. A 5-second check on a medium suspect beats a 10-minute check on a high one.

## 3. Check one at a time
- State the prediction BEFORE running the check ("if H1, then X prints null").
- Run exactly one check. Update the ranking. Repeat.
- If ranked hypotheses are exhausted, then narrow by halving: `git bisect`, disable half the code path, or a minimal repro. Only build a repro when cheap checks failed.

## 4. Banned until the cause is confirmed
- Rewriting or refactoring the component
- Adding logging to every layer "to see what happens"
- Upgrading/reinstalling dependencies, clearing all caches, recreating the environment
- Shotgun fixes (several changes at once)
- "While I'm here" improvements

## 5. Fix
- Smallest diff that addresses the confirmed cause. Touch only the lines involved.
- Add one regression test only if the project already has test infrastructure.
- Re-run the original failing case to confirm.

## 6. Stop rule
After 3 hypotheses are killed without a confirmed cause, STOP. Report what was ruled out and ask the user for the one piece of info that would split the remaining space (logs, environment, exact repro steps).

## Report format
- **Cause:** one sentence
- **Evidence:** the check that proved it
- **Fix:** diff summary
- **Ruled out:** hypotheses killed, one line each
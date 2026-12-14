---
name: architecture-debugging
description: "Debug faults that span components (services, queues, caches, threads, data pipelines, build systems) at the lowest reasoning cost: map the path, bisect it in space and time with local checks, test invariants at the boundaries, and record every conclusion. Use when a bug crosses module or service boundaries, is intermittent, depends on ordering or configuration, or has resisted a single-file fix."
---

# architecture-debugging

Cross-component bugs are expensive because the model reasons over many files at once, and each wrong theory costs several turns. The method below spends reasoning only where a measurement cannot decide, and leaves every conclusion in the context ledger so it is never paid for twice.

## 1. Start from what is already known

- Run the ledger check and read the ledger's `INDEX.md`, `invariants.md` and `ruled-out.md` (see context-ledger). Do not test a theory the ledger has already ruled out unless its sources changed.
- Restate the fault as one line: input, expected output, actual output, and where it was observed.

## 2. Draw the path, not the system

Write, in at most ten lines, the path one failing request or record takes: each component, the boundary it crosses (call, queue, file, cache, thread), and the data or contract at that boundary. Read only the code on that path. If the path is not known, find it from logs, traces or a single instrumented run, not by reading the codebase.

## 3. Split the path with measurements

Treat the path as a line to bisect:

- **In space**: check the data at the midpoint boundary (log line, captured message, database row, a debugger break, a one-off print). Correct there means the fault is downstream; wrong means upstream. Repeat. A path of 16 boundaries takes about 4 checks.
- **In time**: if a known-good version exists, `git bisect run` with an automated check is cheaper than any reading (see bisect-and-index). Configuration and dependency versions can be bisected the same way by hand.
- **In conditions**: for intermittent faults, vary one condition at a time (load, ordering, timing, data size, configuration) in a script that runs many trials and prints a single pass or fail count.

Each check should be a command whose output fits in a few lines and decides between hypotheses. Batch independent checks into one step.

## 4. Test invariants at the boundaries

Most cross-component faults are an invariant one side assumes and the other breaks: units, encodings, ordering, idempotency, nullability, time zones, retries, schema versions. At the boundary where the data first goes wrong, list the assumptions each side makes and check them against the actual data. Record any invariant found in `invariants.md`.

## 5. Fix at the boundary that broke the contract

- Fix where the contract was broken, not where the symptom appeared, and add a test at that boundary that fails without the fix.
- Change one boundary per fix. If the fix needs changes on both sides, say so and ask before widening it.

## 6. Record as you go

After each decisive check, add one bullet to the ledger: confirmed causes to the relevant topic file, disproved theories to `ruled-out.md` with the evidence, unknowns to `open-questions.md`. Writing it costs a few lines; rediscovering it costs a session.

## Stop rule

If three splits have not narrowed the fault, the path in step 2 is probably wrong: redraw it from fresh evidence (an end-to-end trace or log of one failing case) instead of trying more theories. If that fails too, report what was measured and ruled out, and ask the user.

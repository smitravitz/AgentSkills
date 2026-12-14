---
name: cost-levers
description: "Cut the cost of agent sessions on a high-reasoning model without losing quality: fewer turns, a cache-friendly session, the right model and effort for each step, lean tool overhead, and cost measured per solved problem. Use when planning long or complex agent work, when the user asks to reduce token, credit or API spend, or when choosing models, effort levels or sub-agents."
---

# cost-levers

On a capable model, three things drive the bill, in this order:

1. **Turns.** Each model call re-sends the whole conversation. With prompt caching most of that is billed at a small fraction of the input price, so the number of calls and the size of the context they carry matter more than the size of any single tool result.
2. **Cache misses.** Anything that changes the start of the prompt (instructions, tool list, model) makes the next call pay full price for everything after it.
3. **Reasoning and output tokens.** They cost several times as much as input, and high effort produces many of them.

The levers below act on these. Evidence and figures: `references/evidence.md`.

## 1. Spend fewer turns

- Batch independent reads, searches and commands into one step.
- Write one script for any loop of mechanical steps (each file, each configuration, retry until pass) and run it once; print at most about 20 lines.
- Let local tools do searches that need no judgment: `git bisect run` for regressions, a code index or `grep` for definitions (see bisect-and-index).
- Plan before acting on multi-step work: a short plan costs one turn and prevents several turns of wrong-direction edits.
- Never re-run a command that succeeded, or re-read a file just written.
- When two attempts on the same hypothesis fail, stop and re-plan instead of trying a third variant.

## 2. Keep the cache warm

- Keep the start of the session stable: do not edit standing instructions, add or remove tools, or switch the session's model mid-task. Each one discards the cached prefix.
- Put changing state (progress, notes, timestamps) in messages, not in standing instructions.
- Prefer one long focused session per task over many short ones on the same material; start a new session when the task changes, since stale history is paid for on every turn.
- Compact or summarise at a milestone, not at random: say what must survive (decisions, verified facts, next step). A handoff note (handoff-note) is the explicit form.

## 3. Match model and effort to the step

Use the strongest model where judgment is the product, and a cheaper one where the work is mechanical:

| Step | Model tier | Effort |
|---|---|---|
| Architecture, root-causing a hard bug, design trade-offs, reviewing a risky change | Strongest | High; maximum only when high has failed |
| Writing code to a settled plan, routine edits, tests | Mid-tier, or strongest at medium effort | Medium |
| Searching, summarising logs, formatting, filing notes, running checks | Smallest | Low |

- Medium effort is a sound default for coding on frontier models; very high effort often adds cost without better code. Raise it for the specific step that needs it.
- **Delegate bounded, mechanical work** to a sub-agent on a cheaper model: a search across many files, a log triage, a bulk rename. Give it a precise task and ask for a short answer, so its raw output never enters the main context. Do not delegate small lookups: a new agent starts with no context and pays to rebuild it.
- **Advisor pattern**, where the tool or API supports it: a cheaper model runs the task and consults the stronger model only at decision points. It pays off on long tasks with a few hard decisions; check on real work that the cheaper model escalates when it should.
- **Plan with the strongest, execute with mid-tier**: the strong model writes a plan precise enough to follow (files, functions, tests); a cheaper model or a lower effort executes it.

## 4. Trim fixed overhead

Fixed overhead is paid on every turn of every session.

- Enable only the tools and integrations the project uses. Where the agent tool supports deferred (on-demand) tool loading, turn it on: tool definitions are often the largest fixed cost.
- Keep standing instructions short; move reference material into skills or files loaded on demand.
- Install only the skills in use: every skill description is read in every session.
- Keep durable project knowledge in a context ledger (context-ledger) instead of re-deriving it each session.

## 5. Use batch pricing for work that can wait

Bulk jobs with no one waiting (classifying many files, generating many summaries, evaluation runs) usually cost about half as much through a provider's batch API. Do not use it for interactive work.

## 6. Measure cost per solved problem

- Record the cost of each finished task, not each session, using the tool's usage report or the provider's console.
- Take a baseline for a week, change one lever at a time, and compare. A lever that lowers session cost but adds failed attempts is not a saving.

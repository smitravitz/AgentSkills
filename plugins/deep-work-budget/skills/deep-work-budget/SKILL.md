---
name: deep-work-budget
description: "Run the whole deep-work-budget toolkit in one command, to cut the cost of complex work on high-reasoning models: cost levers, context ledger, handoff notes, bisect and code index, architecture debugging. Use when the user invokes /deep-work-budget or asks for the whole toolkit."
---

# Deep Work Budget

Load the skills below (with the agent tool's skill loader, or by reading each skill's `SKILL.md` where there is none), then do the user's task with them in force. Every load costs context, so load each only when its step starts and the task needs it.

## 1. Load the skills

Always, in the first turn:

1. `cost-levers`: how the session spends turns, cache, models and effort.
2. `context-ledger`: when the project has a ledger folder (default `docs/agent-context/`), or the user asks to capture or check project context.

At the step that needs them:

3. `architecture-debugging`: when a fault crosses components, is intermittent, or has resisted a single-file fix.
4. `bisect-and-index`: when a regression has a known-good commit or tag, or a search in a large repository returns more than a screen.
5. `handoff-note`: when the session ends, context runs low, or work passes to another session or agent.

Where a tool namespaces skills by plugin, use the prefixed names (`deep-work-budget:cost-levers` and so on).

## 2. Say what loads

In one line before starting work, list the skills loaded now and those planned for later steps, so the user can add or drop one.

## 3. Work order

1. **Start**: run the ledger check; read `INDEX.md` and only the ledger files the task needs; read any handoff note for this task.
2. **Plan** on the strongest model at high effort: the path, the hypotheses, the cheapest decisive checks.
3. **Execute** mechanical steps at lower effort or on a cheaper model, batched into as few turns as possible.
4. **Debug** with architecture-debugging and bisect-and-index: measurements before reading.
5. **Record** each hard-won conclusion in the ledger when it is reached.
6. **End**: write the handoff note, move its durable facts into the ledger.

## Always-on

A loaded skill costs a call; standing instructions cost nothing extra to load. For the core rules in every session, paste the block in `references/always-on.md` into the project's `AGENTS.md`, `.github/copilot-instructions.md` or the tool's personal instructions.

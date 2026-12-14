---
name: session-context
description: "Carry project knowledge across sessions in one command: handoff-note for the current task's state, context-ledger for durable conclusions about the project. Use when the user invokes /session-context or asks to save, refresh or pick up context between sessions."
---

# Session Context

Load the skills below (with the agent tool's skill loader, or by reading each skill's `SKILL.md` where there is none), then do the user's task with them in force. Load only the ones the task needs.

## 1. Load the skills

1. `context-ledger`: when the project has a ledger folder (default `docs/agent-context/`), or the user asks to capture, refresh or check project context.
2. `handoff-note`: when a session is ending, context is running low, or work passes to another session or agent.

Where a tool namespaces skills by plugin, use the prefixed names (`session-context:handoff-note` and so on).

## 2. Work order

- **Starting a session:** run the ledger check, read the ledger's `INDEX.md` and only the files the task needs; then read any handoff note left for this task.
- **Ending a session:** write the handoff note; then move every fact in it that stays true after the task ends (Verified, Decisions, Ruled out) into the ledger, so the next task starts from it too.

When the two disagree, the ledger wins for project facts once re-verified; the handoff note wins for the state of the current task.

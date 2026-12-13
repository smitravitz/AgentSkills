# Anti-patterns

Part of the personalization-instructions skill. Source keys in [brackets] are listed in `sources.md`.

## R4 — Anti-patterns

Each one has a detection cue → a fix.

- **Wrong rung**: reference material or a multi-step process sits in the
  always-read layer. Cue: a numbered procedure, a long list of facts. → Move
  it to a skill or project.
- **Project bleed**: rules for one repo or client sit at account level. Cue:
  a repo name, client name or file path. → Move to that project or its `AGENTS.md`.
- **Sediment**: content that has gone stale. Cue: past dates, "currently",
  finished work, retired model names, "Settings → Profile". → Delete or
  update it.
- **No-op**: "be helpful", "be accurate", "think step by step". → Delete it.
- **Silent conflict**: two rules pull in opposite directions ("be concise" vs
  "always explain your reasoning in detail"). → Name the winner and state the
  exception.
- **Don't-pile**: a list of things to avoid with no target. → Say what to do
  instead; keep at most a few true guardrails, each with a reason.
- **Shouting**: capitals, CRITICAL, repeated MUST. → Plain wording plus a
  reason.
- **Adjective soup**: a stack of vague virtues. → One leading word or a
  concrete reference point.
- **Assumed fact**: "I'm a developer" expected to change every answer. → State
  the behavior as an "Always…" rule (R2).
- **Persona trap**: a name, companion role or ritual for the assistant to keep up.
  → Remove it; describe the behavior wanted instead.
- **Flattery switch**: "never criticize", "always agree". → Remove it (R2).
- **Duplicate drift**: the same rule worded differently in two layers. →
  Keep one home and leave a pointer.
- **Prose enforcement**: a must-never-break rule enforced only by asking. →
  Add a hook or workflow, keep one line saying it exists.
- **Secret in prompt**: tokens, keys, account numbers. → Remove now; rotate
  anything that was exposed.
- **Vibe rule**: an instruction no one could check ("be smart about it"). →
  Make it observable or delete it.

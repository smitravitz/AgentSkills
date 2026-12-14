---
name: handoff-note
description: "Write a compact handoff note so a fresh session or another agent can continue without re-reading everything: goal, state, verified facts, decisions, next steps. Use when context is running low, before a session ends or is compacted, when switching tools or agents, or when the user asks for a handoff, summary to continue, or where things stand."
---

# handoff-note

A new session starts with nothing. Each fact in the note saves it a search, a read or a re-run; each fact missing from it costs one. Write only what the next session needs to act, at most about 40 lines.

## What to include

Use these headings, and drop any that would be empty:

```markdown
# Handoff: <task in a few words>

## Goal
<what "done" means, one or two lines>

## State
- Branch `<name>` at `<commit>`; pushed: yes/no; uncommitted changes: <files or none>
- Done: <finished parts>
- In progress: <the part interrupted, and exactly where>

## Verified
- <fact> (<how it was checked, e.g. `npm test` passed at abc1234>)

## Decisions
- <choice> because <reason>; rejected <alternative> because <reason>

## Ruled out
- <hypothesis or approach> (<evidence>)

## Next
1. <exact command or edit, with file and line where known>

## Open questions for the user
- <question>
```

## Rules

- **Facts, not story.** No narrative of how the session went. Each line is something the next session would otherwise have to find out.
- **Verified means checked.** Put a claim under Verified only if a command or read in this session confirmed it; otherwise list it under Next as something to check.
- **Exact references.** Relative paths, line numbers, commit hashes, command lines. No absolute home-folder paths.
- **Nothing private or secret.** No credentials, tokens, or links to chat sessions.
- **Ruled out matters.** Recording what failed stops the next session from repeating it.

## Where to put it

By default, give the note in the reply in one fenced block. Write it to a file (for example `HANDOFF.md`) only when the user asks or the next session can only read files; do not commit it unless asked.

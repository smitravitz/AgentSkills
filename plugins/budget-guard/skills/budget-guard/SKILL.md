---
name: budget-guard
description: "Keep agent work cheap and on target: make exactly the change asked, stop scope creep before it starts, skip reads, commands and runs that cannot change the answer, and report without padding. Use when the user asks for a minimal or targeted fix, wants to save tokens, credits or context, says \"just fix X\" or \"stay in scope\", or objects to wasted runs."
---

# budget-guard

Every file read, command, tool result and paragraph of output costs tokens, and tokens spent on work nobody asked for also crowd out context needed later. This skill keeps each step tied to the task's goal and stops when the goal is met.

## 1. Pin the target before acting

State to yourself, in one line, what "done" means: the exact change or answer requested, and the smallest observable proof that it is done. Everything outside that line is out of scope.

- If the request is ambiguous in a way that changes *what* to edit, ask one short question before working. Guessing wrong costs a full redo.
- If it is ambiguous only in detail, pick the conventional choice, do it, and name the choice in one line.

## 2. Stop scope creep

- Change only what the target needs. No drive-by refactors, renames, reformatting, extra error handling, new abstractions or "while I'm here" fixes.
- Problems noticed outside the target go in one line at the end of the reply ("Also noticed: …"), unfixed.
- Expand scope only when the requested change cannot work without it, and say why in one line.
- An explicit request from the user to do more always overrides this section.

## 3. Spend a tool call only when it can change the next step

Before each read, search, command or delegated task, ask: could the result change what happens next? If not, skip it.

| Instead of | Do |
|---|---|
| Reading a whole large file | Search for the symbol, then read only that range |
| Re-reading a file just written or edited | Trust the edit result; read again only if something reported a failure |
| Listing folders already seen this session | Use what is already in context |
| Running the full test suite | Run the one test, file or check that covers the change; widen only if it passes and the change is shared |
| Re-running a command after no change | Change something first, or stop |
| Waiting, sleeping or polling | End the turn and resume when there is a result |
| Installing a tool "in case" | Install only when a step needs it |
| Several independent calls one after another | Batch them in one step |
| Delegating a small lookup to a sub-agent | Do it directly: a new agent starts with no context and re-reads what is already known |
| Loading extra skills or reference files | Load only those the current step needs |

## 4. Keep context lean

- Cap noisy output at the source: filter, `head`, `tail`, `grep`, quiet flags. Never dump a whole log to find one line.
- Do not paste large file contents or command output back into the reply. Quote the relevant lines only.
- Do not re-derive facts already established in the conversation.

## 5. Debug by the cheapest decisive check

Rank likely causes, then run the single check that best separates them. If two attempts on the same hypothesis fail, stop, report what was ruled out, and ask rather than loop. The isolate-first-debugging skill covers this in depth, where installed.

## 6. Report without theatre

- Lead with the result: what changed, where (file and line), and whether it was verified and how.
- No restating the request, narrating steps, summarising a diff the user can read, praise, apologies or sign-offs.
- If something was skipped or not verified, say so plainly in one line.

## 7. Stop when done

When the target from section 1 is met and verified, stop. Do not polish, add extras, or run a second verification of the same thing.

## Always-on use

A skill only acts once loaded. For the same behaviour in every session at lower cost, paste the short block in `references/always-on.md` into the agent's standing instructions (for example an `AGENTS.md` file or the tool's personal instructions).

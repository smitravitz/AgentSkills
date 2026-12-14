---
name: context-ledger
description: "Keep a small, version-controlled set of markdown files holding what was expensive to work out about a complex project (invariants, causal chains, decisions, dead ends, where things live), so later sessions read conclusions instead of re-deriving them. Use at the start of work on a large or intricate codebase, after a hard-won finding, or when the user asks to capture, refresh or check project context."
---

# context-ledger

A new session on a complex project spends most of its first turns re-reading code and re-reasoning to conclusions an earlier session already reached. File contents are cheap to re-read; the conclusions drawn from them are not. A ledger stores those conclusions, the *derivatives* of the code, each tied to the files it came from and the commit at which it was last checked, so a stale entry can be found mechanically.

## What belongs in the ledger

Record a fact only if both are true:

1. **It cost reasoning to obtain**: it came from reading several files together, running experiments, debugging, or asking the user.
2. **It cannot be read off one file quickly**: a signature, a config value or a docstring is not worth copying, because copies go stale and reading the source is cheaper than checking the copy.

| Record | Don't record |
|---|---|
| "Retries are safe only because `apply()` is idempotent on `event_id`; the dedupe table enforces it" | "`apply()` takes an event" |
| "The slow path is the N+1 query in `load_orders`, measured at 40 ms per row" | A file tree or list of modules |
| "Tried caching in the client: breaks auth refresh (see `auth/token.py:88`)" | Line-by-line summaries of a file |
| "`price` is in minor units everywhere except the export API" | Anything in the README or existing docs; link to it instead |

## Layout

Default folder: `docs/agent-context/` in the project (use another path if the project already has a docs convention). One index plus topic files:

| File | Holds |
|---|---|
| `INDEX.md` | One line per file: what it covers and when to read it. At most about 40 lines. |
| `architecture.md` | Components, how data and control flow between them, entry points (as `path:symbol`) |
| `invariants.md` | Rules that must hold and why; what breaks if they don't |
| `decisions.md` | Choice, reason, rejected alternative and why |
| `ruled-out.md` | Hypotheses and approaches that failed, with the evidence |
| `glossary.md` | Domain terms and project-specific meanings |
| `open-questions.md` | Unknowns worth resolving, with what would settle each |

Add a topic file (for example `billing.md`) when one subsystem fills more than a screen of another file. Drop files that would be empty. The template for each file is in `references/templates.md`.

Every file except `INDEX.md` starts with this frontmatter:

```markdown
---
covers: <one line>
sources: [<path or folder>, <path or folder>]
verified_at: <commit hash>
---
```

`sources` lists the code the file's facts depend on. `verified_at` is the commit at which those facts were last confirmed against the code.

## Session start: read, don't load

1. Run `python3 scripts/ledger_check.py <ledger-folder>` from the project root (or read `INDEX.md` if the script cannot run). It lists stale files: those whose sources changed since `verified_at`.
2. Read `INDEX.md`, then only the files the current task needs. Never read the whole ledger by default.
3. Treat a stale file's facts as leads, not truths: re-check the ones the task depends on before acting on them.
4. Always read `ruled-out.md` before trying a fix or design on a topic it covers.

## Updating: at the end of a finding, not at the end of the session

When a fact meeting the bar above is established, add it while the evidence is in context:

- One fact per bullet, with its evidence or location (`path:line`, a command and its result).
- Rewrite a fact that changed; do not append a contradiction below it. Delete facts proven wrong.
- After confirming a file's facts against the current code, set its `verified_at` to the current commit (`git rev-parse --short HEAD`).
- Keep each file under about 1,500 tokens (about 6,000 characters). Past that, split by subsystem or cut the least-used facts: a ledger too long to read selectively saves nothing.
- Update `INDEX.md` when a file is added, split or removed.

## Building a ledger for the first time

Do not survey the whole codebase to fill the ledger; that spends up front what the ledger is meant to save. Create `INDEX.md` and record facts as real tasks produce them. If the user explicitly asks for an initial capture, cover only the architecture and invariants of the parts they name.

## Running it on a cheaper model

Only one step needs the strongest reasoning model: deciding a fact is true, which happens during the real work, with the evidence already in context. Every other step is clerical and suits a smaller, cheaper model (a small or mid-tier model from any provider), either as the session's model or as a sub-agent where the agent tool allows choosing one:

| Step | Model |
|---|---|
| Run `ledger_check.py` and report stale files | Smallest available |
| Update `INDEX.md`, fix frontmatter, split or trim oversized files | Smallest available |
| Re-verify a stale file: compare each fact with the current code at its cited location, then keep, rewrite or move it to `open-questions.md`, and bump `verified_at` | Mid-tier |
| Turn rough notes handed over by the main session into ledger bullets | Mid-tier |
| Establish a new fact (debugging, design, cross-file reasoning) | Strongest, as part of the task itself |

To hand off, the main session writes the new facts as plain bullets with their evidence and passes them, with the ledger folder path and this skill, to the cheaper model.

Limits on the cheaper model, so nothing important is lost:

- **It never decides what is worth recording.** It formats, files and indexes the bullets it is given, every one of them; it does not drop, merge away or soften a fact to save space. If a file would go over the size limit, it splits the file instead of cutting.
- **It deletes a fact only when the cited code plainly contradicts it**, and reports each deletion. A fact it cannot confirm or refute moves to `open-questions.md` with the reason; `ruled-out.md` entries are never deleted, only marked stale.
- **It does not add facts of its own.** Anything it notices goes back to the main session as a suggestion.

## When to capture (strongest model, during the task)

Capture is the step most easily forgotten. Before moving on, add a bullet whenever one of these happens:

- A bug's root cause is confirmed, or a hypothesis is ruled out with evidence.
- A design choice is made, or an alternative rejected, for a reason not visible in the code.
- The user answers a question about intent, constraints or history.
- Two or more files had to be read together to understand one behaviour.
- A measurement (timing, size, count) settled a question.

## Rules

- **Conclusions, not copies.** If a fact can be checked by reading one file for a minute, leave it out.
- **Evidence or it is a guess.** Unchecked beliefs go in `open-questions.md`, not elsewhere.
- **Relative paths only.** No home folders, machine names, credentials, tokens or links to chat sessions.
- **The ledger is project documentation.** Commit it with the code it describes, so it is reviewed and versioned like the code, and only when the user wants it committed.
- **Different from a handoff note.** A handoff note records one task's state for the next session; the ledger records durable knowledge about the project. Facts from a handoff that stay true after the task ends belong in the ledger.

## Checking the ledger

```
python3 scripts/ledger_check.py docs/agent-context            # stale, oversized or unindexed files
python3 scripts/ledger_check.py docs/agent-context --max-tokens 2000
```

Run from inside the project's git repository. It exits with status 1 when it finds a problem, so it can also run in CI. It calls git only and costs no model tokens: to run it from a git hook, CI or at session start, and spend tokens only when it finds something stale, see `references/automation.md`.

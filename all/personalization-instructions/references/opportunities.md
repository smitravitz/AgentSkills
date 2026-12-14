# Opportunities catalog

Part of the personalization-instructions skill. Source keys in [brackets] are listed in `sources.md`.

## R5 — Opportunities catalog

Before suggesting anything, check two things: the user isn't already using it,
and it's available now (Step 1c). Each suggestion needs evidence from their
setup.

**Features**
- **Project instructions**: when account rules mention one repo, client or
  course.
- **Skills**: when a rule describes a multi-step process, a format wanted
  only sometimes, or an old Style. Group related skills into a plugin with one
  command that loads them all.
- **Memory**: when they restate facts about ongoing work; tell them to
  review and correct saved memory from time to time.
- **Shortcut words**: when they type the same request often ("tldr" means
  "summarize in three bullets").
- **Connectors** (GitHub, Drive, calendar…): when rules describe copying
  data in and out by hand.
- **Scheduled tasks**: when they ask for the same check or report on a
  rhythm.
- **Coding-agent layer**: a user-level instruction file for coding rules,
  the repository's `AGENTS.md`, rules scoped to paths, permission settings,
  and hooks for hard guarantees, in whichever agent tool the user runs (in
  Claude Code: `~/.claude/CLAUDE.md`, `.claude/rules/`, `settings.json`,
  `/doctor prompt-audit`). [claude-code-memory]
- **Repo enforcement**: GitHub rulesets, required checks, or a workflow that
  blocks a forbidden pattern, when a rule must never break in published work.
- **Docs, Sheets, Slides artifacts**: when they ask for files they then
  re-edit by hand.

**Instruction ideas people rarely write**
- Confidence labels on factual claims (🟢🟡🔴, or High/Medium/Low).
- "Surface hidden assumptions; say so if I'm solving the wrong problem."
- An ask-vs-proceed threshold: "Ask first only when a wrong guess is costly
  to undo."
- "Search before answering version-sensitive software or hardware
  questions."
- Locale: units, spelling, currency, time zone.
- Length budget with an escape hatch: "Short by default; go deep when I say
  'deep'."
- "When I ask to change one thing, return only the change."
- "End with one concrete next step if there is a real one."
- Default languages and tools: "Python or Bash unless another tool clearly
  fits better."
- Sources format: "List sources as links at the end."
- Define acronyms on first use.

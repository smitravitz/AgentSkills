# Layers: where each line goes, and how account instructions are applied

Part of the personalization-instructions skill. Source keys in [brackets] are listed in `sources.md`.

## R1 — Layer map: where each kind of line goes

| Kind of content | Goes in |
|---|---|
| Who you are, expertise, location or time zone, language and units | Account instructions |
| How every answer should look: length, format, tone, confidence labels | Account instructions |
| Rules for one body of work (a repo, a client, a course) | Project instructions, or the repo's `AGENTS.md` (or tool-specific file) |
| A repeatable multi-step process, or a tone/format wanted on demand | A skill, where the assistant supports skills |
| Facts that change: current projects, people, status | Memory |
| Coding conventions, commit identity, branch rules | The coding agent's user-level instruction file, or the repo's `AGENTS.md` |
| A rule that must never be broken | A mechanism (hook, CI workflow, setting), plus one line saying it exists |

The vendors' split: rules for every conversation go in instructions; a
repeatable process goes in a skill, which loads only when relevant.
[anthropic-skills-howto, claude-academy]

## R2 — How assistants apply account instructions 🟡

Public excerpts of one assistant's system prompt (Claude's) show account
instructions are applied selectively, not blindly. [wyatt-walls] Other
assistants are not documented as clearly, and behavior changes, so treat these
points as 🟡 and confirm with a test in the user's own assistant:
- **Behavior rules** (format, tone, tools) apply when they are relevant to the
  request.
- **Facts about you** ("I'm a developer") are used only when the request
  touches them. They don't turn every answer technical.
- Lines phrased as **"Always …", "In every chat …", "Whenever you respond …"**
  are applied across the board. Use these words for rules that are truly
  universal, and leave them off rules that aren't.
- What the user asks in the current message overrides a stored instruction.
- Well-aligned assistants won't follow lines that ask for flattery, ask it to hide
  disagreement, or ask it to accept claims without checking. Those lines take
  up space and do nothing.

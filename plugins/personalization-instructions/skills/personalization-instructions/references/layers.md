# Layers: where each line goes, and how account instructions are applied

Part of the personalization-instructions skill. Source keys in [brackets] are listed in `sources.md`.

## R1 — Layer map: where each kind of line goes

| Kind of content | Goes in |
|---|---|
| Who you are, expertise, location or time zone, language and units | Account instructions |
| How every answer should look: length, format, tone, confidence labels | Account instructions |
| Rules for one body of work (a repo, a client, a course) | Project instructions or project `CLAUDE.md` |
| A repeatable multi-step process, or a tone/format wanted on demand | A skill (old Styles became skills) |
| Facts that change: current projects, people, status | Memory |
| Coding conventions, commit identity, branch rules | `~/.claude/CLAUDE.md` or the repo's `CLAUDE.md` |
| A rule that must never be broken | A mechanism (hook, CI workflow, setting), plus one line saying it exists |

Anthropic's split: rules for every conversation go in instructions; a
repeatable process goes in a skill, which loads only when relevant.
[anthropic-skills-howto, claude-academy]

## R2 — How Claude applies account instructions 🟡

Public excerpts of the claude.ai system prompt show account instructions are
applied selectively, not blindly. [wyatt-walls] Since the behavior can change,
treat these points as 🟡 and confirm with a test:
- **Behavior rules** (format, tone, tools) apply when they are relevant to the
  request.
- **Facts about you** ("I'm a developer") are used only when the request
  touches them. They don't turn every answer technical.
- Lines phrased as **"Always …", "In every chat …", "Whenever you respond …"**
  are applied across the board. Use these words for rules that are truly
  universal, and leave them off rules that aren't.
- What the user asks in the current message overrides a stored instruction.
- Claude won't follow lines that ask for flattery, ask it to hide
  disagreement, or ask it to accept claims without checking. Those lines take
  up space and do nothing.

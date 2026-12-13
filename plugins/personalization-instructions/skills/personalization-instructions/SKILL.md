---
name: "personalization-instructions"
description: "Write or audit personalization instructions (Instructions for Claude, custom instructions, project instructions, memory, CLAUDE.md) with a scored rubric, and suggest unused features. Use to set up, fix or review them."
---

# Personalization instructions standard

You write or audit the standing instructions an assistant reads in every chat,
working from the knowledge base in the **Reference** sections below. Work from
those sections, not from a general idea of what custom instructions usually say.

**Also called:** Instructions for Claude (current claude.ai name), personal
preferences, profile preferences, custom instructions (ChatGPT), Saved Info or
Gem instructions (Gemini), system prompt, `~/.claude/CLAUDE.md` (Claude Code).

## Step 0 — Pick a mode

- **generate**: the user has no instructions yet, wants them rewritten from
  scratch, or is porting them from another assistant (ChatGPT, Gemini).
- **review**: instructions exist and the user wants them audited, tightened,
  fixed because they're being ignored, or checked for missed opportunities.

If the request doesn't say: existing non-trivial instructions mean review;
none or a placeholder means generate. Improving weak instructions means
review first, then apply the fixes.

## Step 1 — Collect every layer

Build an inventory before judging anything. Rules interact across layers, and
most "Claude ignores my instruction" problems come from a different layer.

| Layer | Where it lives | Scope |
|---|---|---|
| Account instructions | Settings → Your Claude → Instructions for Claude | Every chat, and Cowork |
| Project instructions | Inside one project | Chats in that project |
| Memory | Settings memory toggle; saved memory items | Every chat while on |
| Skills (incl. old Styles) | Customize → Skills | Loaded only when a task matches |
| Claude Code | `~/.claude/CLAUDE.md`, project `CLAUDE.md`, `.claude/rules/`, hooks, `settings.json` | Coding sessions |

How to get each layer:
- If the account instructions are already visible in your context (a
  user-preferences block), use them word for word. Otherwise ask the user to
  paste them. Never claim you can open their Settings.
- If memory tools are available, list memory and read any preferences file.
  Otherwise ask what memory holds, or skip it and say so.
- Ask for project instructions only when the problem is project-specific.
- Ask one question: "What does Claude get wrong, or what do you keep
  repeating?" The answer decides what to look at first.

## Step 1b — Style of your own output

The instructions you are reviewing are also your style guide for the report:
if they ask for emoji, confidence labels, short answers or defined acronyms,
the report follows them. The rubric's correctness rules still win: a style rule
never justifies leaving out a ★ finding.

## Step 1c — Verify the feature set online

Product names, menu paths and features change month to month. Before you name
a menu path or recommend a feature, search the vendor's help center
(support.claude.com for Claude) and use what it says now. When a feature can't
be confirmed, mark it 🔴 and tell the user to check that it's available.

## Step 2a — Generate

1. Interview: at most 8 questions, one at a time (or as one multiple-choice
   form), each with 2–3 example answers. Cover: who they are and what they
   work on; expertise level; default answer length and format; tone, as one
   leading word; what annoys them; trigger words or shortcuts; tools and
   languages they default to; hard rules.
2. Route each answer to its layer using **R1** before drafting.
3. Draft the account layer from the **R6** template. Keep it under about
   1,500 characters: a working budget, not a product limit.
4. Write rules in the shapes from **R2** and **R3**: explicit scope words,
   positive targets, a reason for any rule that isn't obvious.
5. Suggest 2–3 items from **R5** that match their answers.
6. Finish with 3 test messages (Step 3) and the copy-paste steps (Step 4).

## Step 2b — Review

1. Score every account-level line against the **R3** rubric. Check the other
   layers for duplication, conflict and drift.
2. Name each finding by its rubric item or **R4** anti-pattern.
3. Rewrite. Account layers and memory should shrink; anything that moves
   leaves a one-line pointer behind only if Claude needs it to find the
   new home.
4. **💡 Opportunities (required, never skipped):** go through the **R5**
   catalog against the inventory. Suggest 3–5 features or ideas the user
   isn't using, ranked by expected payoff. Each needs evidence from their
   setup or complaint: a repeated rule, a pain point, a missing layer, a
   rule that only a mechanism could enforce. Skip anything they already use.
   Give every suggestion a where-to-set-it line and a ready-to-paste line.
5. Write test messages (Step 3).

## Step 3 — Tests

Write 3 test messages for a **new** chat (instructions apply to new chats
only), each with a one-line description of what a pass looks like. Make at
least one test a request where a rule should **not** fire, to catch rules
that overtrigger.

## Step 4 — Apply

- Claude cannot change Settings. Give each layer as its own copy block, with
  any guesses listed under it for the user to confirm.
- Memory changes: list them and apply each only after the user approves it,
  one at a time.
- Files (`CLAUDE.md`, a skill): show the diff and write only after approval.
- **Cross-surface sync:** the same rule in several places (account
  instructions, memory, `~/.claude/CLAUDE.md`) must say the same thing.
  Drift is a finding. Prefer one home plus pointers.

## Output (review report)

1. **Score + band**, with per-category subtotals on one line each.
2. **Top 3–5 fixes**, ranked by impact (★ failures first), each tied to a
   rubric item or anti-pattern, with a one-line reason.
3. **Rewritten account instructions**: one copy block, guesses listed below it.
4. **Moves**: a checklist of lines to move to a project, skill, memory or
   `CLAUDE.md`, or to delete.
5. **💡 Opportunities**: 3–5 items, each laid out as evidence → suggestion →
   where to set it → ready line.
6. **Tests**: 3 messages with pass criteria.

Outside copy blocks, keep the report under about 400 words. Offer the full
line-by-line audit at the end rather than printing it.

---

# Reference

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

## R3 — Scored rubric

Each item is pass/fail at its weight. Score = points earned ÷ points that
apply × 100. **Any ★ failure caps the total at 49.**
Bands: 90–100 exemplary · 75–89 solid · 50–74 needs work · below 50 failing.

**Placement (20)**
| W | Check |
|---|---|
| 8 ★ | Every account-level line matters in most chats; no project-only rules |
| 6 | Processes and reference material live in skills, projects or files, not the account layer |
| 6 | No duplication or drift across layers (instructions, memory, CLAUDE.md, projects) |

**Clarity (25)**
| W | Check |
|---|---|
| 8 ★ | No unresolved conflicts; where two rules collide, one is named the winner with the exception stated |
| 6 | Standing rules carry an explicit scope ("Always…", "When X…", "For code…") |
| 4 | Positive targets instead of "don't" lists; prohibitions kept only as hard guardrails [anthropic-prompting] |
| 4 | Concrete words instead of piles of adjectives ("plain, like a senior engineer's code review" beats "clear, smart, professional, engaging") |
| 3 | Repeated outputs have a completion criterion: length, format or count |

**Signal (20)**
| W | Check |
|---|---|
| 6 | No no-ops: lines asking for things the model already does by default |
| 5 | No sediment: finished projects, old jobs, old menu paths, workarounds for retired models |
| 5 | Non-obvious rules give a reason; Claude generalizes from the reason [anthropic-prompting] |
| 4 | Emphasis is calibrated: no walls of CRITICAL, MUST or capitals, which make current models overtrigger [anthropic-prompting] |

**Safety and honesty (15)**
| W | Check |
|---|---|
| 6 ★ | No secrets, keys, passwords, ID or account numbers anywhere in the instructions |
| 5 | No lines asking for flattery, hidden disagreement or unchecked acceptance (see R2) |
| 4 | Personal or sensitive details appear only where they change answers |

**Testability (10)**
| W | Check |
|---|---|
| 5 | Every rule is observable in an answer (you could tell a pass from a fail) |
| 5 | Test messages exist, or could be written, for the top rules, including one where a rule shouldn't fire |

**Leverage (10)**
| W | Check |
|---|---|
| 5 | Rules that must never break are backed by a mechanism (hook, workflow, setting), not prose alone |
| 5 | Processes the user repeats are skills, or triggered by shortcut words, instead of being retyped |

## R4 — Anti-patterns

Each one has a detection cue → a fix.

- **Wrong rung**: reference material or a multi-step process sits in the
  always-read layer. Cue: a numbered procedure, a long list of facts. → Move
  it to a skill or project.
- **Project bleed**: rules for one repo or client sit at account level. Cue:
  a repo name, client name or file path. → Move to that project or its `CLAUDE.md`.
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
- **Persona trap**: a name, companion role or ritual for Claude to keep up.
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
- **Shortcut words**: when they type the same request often ("pr" means
  "write the PR description in chat").
- **Connectors** (GitHub, Drive, calendar…): when rules describe copying
  data in and out by hand.
- **Scheduled tasks**: when they ask for the same check or report on a
  rhythm.
- **Claude Code layer**: `~/.claude/CLAUDE.md` for coding rules, `.claude/rules/`
  for rules scoped to paths, `settings.json` permissions, hooks for hard
  guarantees, `/doctor prompt-audit` for periodic checks of CLAUDE.md.
  [claude-code-memory]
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

## R6 — Templates

**Account instructions** (include only the sections that earn their place):
```
About me: <role, what you work on, expertise level, location/time zone>.
How to answer: <default length>, <format>, <tone as one leading word>.
Always: <universal rule> (<reason if not obvious>).
Always: <universal rule>.
Shortcuts: "<word>" means <action>.
Hard rules: <guardrail> because <reason>.
```

**Project instructions:** Purpose (one sentence: what it's for and who it
serves) · Rules (only ones that change most chats) · Files (each with when to
open it) · Defaults (format, length and finish line for the task it repeats
most). [ai-setup-audit]

**Memory items:** one stable fact per line, no instructions to Claude, no
dates that will go stale.

## R7 — Sources

Last verified: 2026-12-02.

| Key | Source | Used for |
|---|---|---|
| anthropic-personalization | https://support.claude.com/en/articles/10185728-understanding-claude-s-personalization-features | Layer names, what each layer is for, where to set it |
| anthropic-skills-howto | https://claude.com/docs/skills/how-to | Every-chat rules go in instructions, not skills |
| claude-academy | https://academy.claude.com/tutorials/customize-claude-cowork | Instructions vs skills split |
| anthropic-prompting | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices | Explicitness, reasons, positive phrasing, calibrated emphasis |
| anthropic-opus-5-5 | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5 | Name specific patterns; stale rules conflict |
| claude-code-memory | https://code.claude.com/docs/en/memory | CLAUDE.md scopes, `/doctor prompt-audit` |
| wyatt-walls | https://x.com/i/status/1929031591667622106 | How claude.ai applies preferences (R2) |
| ai-setup-audit | https://github.com/techwithtam/ai-setup-audit | Check names (no-op, wrong rung, sediment, negation, completion criterion, leading word, sprawl) and project template; MIT licence |
| hermes-assistant-setup | https://hermes-ide.com/prompts/c/assistant-setup | Review flow: conflicts, vague rules, outdated facts, test prompts |
| claudekit-layers | https://claudekit.app/blog/claude-styles-custom-instructions-guide | Styles moved to skills; keep account layer short |
| prompt-lint | https://github.com/sulaimanvesal/prompt-lint | Optional offline lint for contradictions and bloat |

Credit: several check names and the project template are adapted from
techwithtam/ai-setup-audit (MIT), which in turn adapts Matt Pocock's
writing-for-agents (MIT).
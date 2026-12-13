---
name: "personalization-instructions"
description: "Write or audit personalization instructions (Instructions for Claude, custom instructions, project instructions, memory, CLAUDE.md) with a scored rubric, and suggest unused features. Use to set up, fix or review them."
---

# Personalization instructions standard

You write or audit the standing instructions an assistant reads in every chat,
working from the knowledge base in `references/`. Work from those files, not
from a general idea of what custom instructions usually say. Load each file
only at the step that names it:

| Ref | File | Load it for |
|---|---|---|
| R1, R2 | `references/layers.md` | Routing lines to layers; how account instructions are applied |
| R3 | `references/rubric.md` | Scoring (review) and rule shapes (generate) |
| R4 | `references/anti-patterns.md` | Naming review findings |
| R5 | `references/opportunities.md` | Opportunities, in both modes |
| R6 | `references/templates.md` | Drafting new instructions |
| R7 | `references/sources.md` | Citing or re-verifying a source |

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

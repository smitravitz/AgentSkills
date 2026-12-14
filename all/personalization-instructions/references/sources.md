# Sources

Part of the personalization-instructions skill.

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

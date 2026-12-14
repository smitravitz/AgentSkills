# Evidence behind the levers

Figures are as published by each source; most are single studies or vendor reports, so treat them as directions rather than guarantees and measure on your own work.

| Lever | Finding | Source |
|---|---|---|
| Turns drive cost | Across 600 public coding-agent trajectories, turn count explained 84% of the variance in log cost, mean observation size 4%; about 98.6% of input tokens were served from the prefix cache. The evidence is associational. | [TurnCost: Turns, Not Observations (arXiv 2610.15093)](https://arxiv.org/pdf/2610.15093) |
| Prompt caching | Caching cut API cost by 41–80% on long-horizon agent tasks across three providers; dynamic content placed early in the prompt breaks it. | [Don't Break the Cache (arXiv 2601.06007)](https://arxiv.org/html/2601.06007) |
| Cache-friendly sessions | Changing tools or the system prompt mid-session, or switching model, discards the cache. | [Lessons from building Claude Code: prompt caching is everything](https://claude.com/blog/lessons-from-building-claude-code-prompt-caching-is-everything) |
| Effort levels | Several evaluations report coding accuracy flat or falling past medium effort on frontier models, while cost rises. | [Vals.ai: reasoning effort](https://www.vals.ai/blogs/reasoning-effort) |
| Harness matters | The same model in different agent tools used up to 70 times as many tokens on the same tasks. | [The New Stack](https://thenewstack.io/?p=22834716) |
| Advisor pattern | A mid-tier executor with a stronger advisor scored higher than the executor alone at 11.9% lower cost per task; the advisor must be at least as capable as the executor. | [The advisor strategy](https://claude.com/blog/the-advisor-strategy), [Advisor tool docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool) |
| Deferred tool loading | Loading tool definitions on demand cut definition overhead by over 85% in published examples; small tool sets may not benefit. | [GitHub Copilot CLI: tool search](https://docs.github.com/en/copilot/concepts/agents/copilot-cli/tool-search), [Kiro: tool search](https://kiro.dev/docs/mcp/tool-search/) |
| Repository maps | Symbol-level maps (tree-sitter definitions ranked by references) give the model the shape of a codebase in about a thousand tokens. | [Aider: repository map](https://aider.chat/docs/repomap.html) |
| Batch pricing | Batch requests are listed at half the interactive price for current frontier models. | [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing) |
| Bisect before reading | Plain `git bisect run` with a bytecode guard cut model calls by 33–41% and input tokens by 36–43% on a benchmarked regression. | bisect-and-index, `references/benchmark.md` |

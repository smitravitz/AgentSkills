# deep-work-budget

## Install

```
npx skills add smitravitz/AgentSkills
/plugin install deep-work-budget --marketplace smitravitz/AgentSkills
```

The first line works in any agent tool; the second is for the Claude Code marketplace. In VS Code (GitHub Copilot agent mode), copy the skill folders into `.github/skills/` in a project, or `~/.copilot/skills/` for every project.

Cut the cost of complex work on high-reasoning models without losing quality. The toolkit targets what drives the bill in agent sessions: the number of turns, cache misses, reasoning tokens, and knowledge re-derived every session. Model-agnostic: it describes model tiers (strongest, mid-tier, smallest), not vendors.

| Skill | Use it to |
|---|---|
| `deep-work-budget` | Load the whole toolkit in one command, each skill only when its step starts; includes an always-on block for standing instructions |
| `cost-levers` | Spend fewer turns, keep the prompt cache warm, match model and effort to each step, delegate mechanical work to cheaper models, trim tool overhead, use batch pricing, and measure cost per solved problem |
| `context-ledger` | Keep a version-controlled folder of hard-won project conclusions (invariants, decisions, dead ends) so later sessions read them instead of re-deriving them; a script flags stale files at no token cost |
| `architecture-debugging` | Find faults that span services, queues, caches or threads by measuring at boundaries (in space, time and conditions) before reading code, and record each conclusion |
| `bisect-and-index` | Find regressions with `git bisect run` and a stale-bytecode guard instead of reading history; query a self-refreshing code index in large repositories |
| `handoff-note` | Write a compact note so the next session or agent continues without re-reading everything |

## Always-on rules

The largest saving costs nothing to load: paste the block in `skills/deep-work-budget/references/always-on.md` into `AGENTS.md`, `.github/copilot-instructions.md` or a tool's personal instructions. Keep it unchanged during a session, since editing standing instructions discards the prompt cache.

## Where the savings come from

| Lever | Evidence |
|---|---|
| Fewer turns | Across 600 public coding-agent trajectories, turn count explained 84% of the variance in cost; tool-output size explained 4% ([TurnCost, arXiv 2610.15093](https://arxiv.org/pdf/2610.15093)) |
| A warm prompt cache | Caching cut API cost by 41–80% on long-horizon agent tasks; content that changes early in the prompt breaks it ([Don't Break the Cache, arXiv 2601.06007](https://arxiv.org/html/2601.06007)) |
| Medium effort by default | Several evaluations report coding accuracy flat or falling past medium effort while cost rises ([Vals.ai](https://www.vals.ai/blogs/reasoning-effort)) |
| Advisor pattern | A mid-tier executor consulting a stronger advisor scored higher than the executor alone at 11.9% lower cost per task ([The advisor strategy](https://claude.com/blog/the-advisor-strategy)) |
| Deferred tool loading | Loading tool definitions on demand cut their overhead by over 85% in published examples ([GitHub Copilot CLI: tool search](https://docs.github.com/en/copilot/concepts/agents/copilot-cli/tool-search)) |
| Batch pricing | Work that can wait costs about half as much through a batch API ([Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)) |
| Bisect before reading | Benchmarked: 33–41% fewer model calls and 36–43% fewer input tokens on a regression (`skills/bisect-and-index/references/benchmark.md`) |
| A context ledger | Removes re-orientation reading and repeated dead ends at the start of each session; not yet benchmarked |

The full list with sources is in `skills/cost-levers/references/evidence.md`. Figures are from single studies or vendor reports: measure cost per solved problem on your own work before and after adopting each lever.

## Requirements

The scripts need git and Python 3.8 or later; the `.sh` scripts need bash (on Windows, Git Bash).

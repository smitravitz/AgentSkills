# foss-app-studio

## Install

```
/plugin install foss-app-studio --marketplace smitravitz/AgentSkills
```

A toolkit for building privacy-first, free and open-source apps.

| Skill | Use it to |
|---|---|
| `/app-studio` (the app builder) | Run the whole toolkit on one task, GitHub workflow included (privacy rules only when the project opts in) |
| `/github-best-practices` | Set up and keep a repository safe with agents: where GitHub settings live, rulesets, git hooks, deny-only agent files, CI and tests, branches and releases |
| `/tdd` | Build features or fix bugs test-first (red-green-refactor) |
| `/app-architect` | Add features where they belong, generalise, retire what they supersede |
| `/frontend-design` | Give new or reshaped UI a distinctive, intentional look |
| `/improve-project` | Audit a project read-only and write executable improvement plans |
| `/privacy-first-foss` | Keep data on-device, permissions in budget, agent files and workflows limited to taking permissions away, every bundled data file, font and asset traced to a free licence at its origin and checked in CI, nothing F-Droid would flag. Opt-in: runs when called, when a repo has `privacy.toml`, or on privacy/FOSS/F-Droid/licence wording |
| `/observe` | Watch work sessions for patterns worth turning into skills |

## Licenses
`frontend-design` ships under Apache 2.0 and `observe` under CC BY 4.0 (see each skill's LICENSE.txt). `improve-project` adapts three MIT-licensed skills (see its LICENSE.txt).

# foss-app-studio

## Install

```
npx skills add smitravitz/AgentSkills
/plugin install foss-app-studio --marketplace smitravitz/AgentSkills
```

The first line works in any agent tool; the second is for the Claude Code marketplace.

A toolkit for building privacy-first, free and open-source apps.

| Skill | Use it to |
|---|---|
| `app-studio` (the app builder) | Run the whole toolkit on one task: this plugin's skills plus dev-workflow's and skill-workshop's (privacy rules only when the project opts in) |
| `app-architect` | Add features where they belong, generalise, retire what they supersede |
| `frontend-design` | Give new or reshaped UI a distinctive, intentional look |
| `privacy-first-foss` | Keep data on-device, permissions in budget, agent files and workflows limited to taking permissions away, every bundled data file, font and asset traced to a free licence at its origin and checked in CI, nothing F-Droid would flag. Opt-in: runs when called, when a repo has `privacy.toml`, or on privacy/FOSS/F-Droid/licence wording |
| `flashcard-maker` | Build an offline typed-recall flashcard game, as a worked example of the toolkit's rules |

`app-studio` works best with the dev-workflow and skill-workshop plugins installed too; it says which skills are missing and carries on without them.

## Licenses
`frontend-design` ships under Apache 2.0 (see its LICENSE.txt).

# AgentSkills

[![check](https://github.com/smitravitz/AgentSkills/actions/workflows/check.yml/badge.svg)](https://github.com/smitravitz/AgentSkills/actions/workflows/check.yml)
[![License: MPL-2.0](https://img.shields.io/github/license/smitravitz/AgentSkills)](LICENSE)

Tool-agnostic agent skills for coding, app building and writing, installable in any agent tool that reads `SKILL.md`.

Every skill follows the open [Agent Skills](https://agentskills.io) format, so no step depends on one vendor's product. Skills are grouped into plugins, each with its own version.

## Install

The `skills` installer needs [Node.js](https://nodejs.org) 22.20 or later.

**Any agent tool** (Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Claude Code and many more), with the open [`skills`](https://github.com/vercel-labs/skills) installer, which finds every skill in this repository and asks which tools to install them for:

```
npx skills add smitravitz/AgentSkills
npx skills add smitravitz/AgentSkills --skill concept-explainer
npx skills add smitravitz/AgentSkills --skill concept-explainer -g
```

Skills install into the current project by default; `-g` makes them available in every project.

**By hand:** copy a skill's folder from [`skills/`](skills), which holds every skill in one place (for example `skills/concept-explainer/`), or a whole plugin's skills from [`plugins/`](plugins), into the skills folder your tool reads, such as `.agents/skills/` in a project. Each skill folder is self-contained.

**VS Code (GitHub Copilot agent mode):** copy skill folders into `.github/skills/` in a project, or `~/.copilot/skills/` for every project; VS Code also reads `.agents/skills/`. For standing rules, paste a plugin's always-on block (for example `plugins/deep-work-budget/skills/deep-work-budget/references/always-on.md`) into `.github/copilot-instructions.md`.

**Claude Code plugin marketplace**, which also keeps whole plugins updated by version:

```
/plugin marketplace add smitravitz/AgentSkills
/plugin install foss-app-studio@smitravitz-agentskills
```

## Usage

Once installed, a skill loads when a request matches its description, or when invoked by name. For example, after installing `concept-explainer`:

```
/concept-explainer TOPIC
```

The agent answers with the concept's core mental model, its real terminology and a minimal worked trace. Tools without slash commands load the same skill from a plain request such as "give me the mental model for how a hash map works". The `description` at the top of each `SKILL.md` says what triggers it.

## Plugins

| Plugin | Version | Skills | What it does |
|---|---|---|---|
| [foss-app-studio](plugins/foss-app-studio) | 0.10.2 | `app-studio`, `app-architect`, `frontend-design`, `privacy-first-foss`, `flashcard-maker` | Build privacy-first FOSS apps: principled architecture, distinctive UI, F-Droid-ready privacy hygiene. `app-studio` runs the whole toolkit, together with dev-workflow and skill-workshop. |
| [dev-workflow](plugins/dev-workflow) | 0.3.1 | `dev-workflow`, `github-best-practices`, `improve-project`, `tdd`, `isolate-first-debugging`, `pr-description`, `release-ready` | Coding practice for any repository: safe GitHub workflow with agents, audits, test-first changes, isolate-first debugging, PR text, release prep. `dev-workflow` loads what a task needs. |
| [skill-workshop](plugins/skill-workshop) | 0.1.1 | `observe`, `personalization-instructions` | Improve how agents are set up: skills that learn from work sessions, and instructions for any assistant. |
| [simple-scripts](plugins/simple-scripts) | 0.4.1 | `simple-scripts`, `bash-simple`, `python-simple`, `html-simple` | Bash, Python and offline HTML written to be simple to read. `simple-scripts` loads the shared rules once, then the languages a task needs. |
| [deep-work-budget](plugins/deep-work-budget) | 0.1.2 | `deep-work-budget`, `cost-levers`, `context-ledger`, `architecture-debugging`, `bisect-and-index`, `handoff-note` | Cut the cost of complex work on high-reasoning models without losing quality: fewer turns, a warm cache, model and effort routing, a context ledger, bisect before reading, architecture debugging. `deep-work-budget` loads what a task needs. |
| [concept-explainer](plugins/concept-explainer) | 0.2.1 | `concept-explainer` | Make a technical concept click: core mental model, real terms, a minimal trace. |
| [proof-writer-ai](plugins/proof-writer-ai) | 0.2.2 | `proof-writer-ai` | Machine-readable mathematical proofs other AI models can verify and extend. |
| [retrieval-chunking](plugins/retrieval-chunking) | 0.3.1 | `retrieval-chunking` | Prepare JSON, JSONL and Markdown for retrieval indexes. |

Plugins that were merged into others (`isolate-first-debugging`, `personalization-instructions`, `flashcard-maker`, `budget-guard`) and renamed plugins (`click`, `rag-chunk-prep`) are mapped in the catalogue, so existing installs move to the plugin that now holds them.

## Layout

```
skills/<skill>/SKILL.md           every skill, one self-contained folder each (Agent Skills format),
                                  with its references/, scripts/ and assets/; the only copy to edit
.claude-plugin/marketplace.json   the plugin catalogue: each plugin's name, version, description
                                  and the skills/ folders it holds
plugins/<plugin>/README.md        what the plugin is for and how to install it
plugins/<plugin>/<skill>/         a copy of each of the plugin's skills (generated)
shared/<plugin>/                  files copied into several of a plugin's skills
scripts/sync_plugins.py           regenerates the copies in plugins/ from skills/
scripts/check.py                  checks the catalogue, skill frontmatter, skill text and that plugins/ is current
```

`.claude-plugin/` is the only tool-specific folder. The Claude Code marketplace requires that path, and the open `skills` installer reads it to find every skill. It holds packaging only, never instructions.

## Adding or changing a skill

Agents and contributors follow [AGENTS.md](AGENTS.md): every skill is public, so it carries no personal details, private scenarios or machine-specific paths.

1. New skill: add `skills/<skill>/SKILL.md` and list `./skills/<skill>` in its plugin's `skills` in `.claude-plugin/marketplace.json`. New plugin: add an entry there and a `plugins/<plugin>/README.md`.
2. Bump the plugin's `version` in its `.claude-plugin/marketplace.json` entry ([semantic versioning](https://semver.org)): installed copies only update when it changes.
3. Add a line to [CHANGELOG.md](CHANGELOG.md).
4. Run `python3 scripts/sync_plugins.py` to refresh `plugins/`, then `python3 scripts/check.py` (and `claude plugin validate .` if you have Claude Code).
5. After merging, tag the release as `<plugin>-v<version>`, for example `foss-app-studio-v0.9.0`.

## License

[MPL-2.0](LICENSE), except where a skill folder carries its own `LICENSE.txt`: `frontend-design` (Apache-2.0), `observe` (CC BY 4.0) and `improve-project` (adapted from MIT-licensed work, credited in its `LICENSE.txt`).

# AgentSkills

Agent skills, collected and versioned in one place. Every skill follows the open [Agent Skills](https://agentskills.io) `SKILL.md` format and is written to run in any agent tool that loads skills: no step depends on one vendor's product. Skills are grouped into plugins, each with its own version.

## Install

**Any agent tool** (Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Claude Code and many more), with the open [`skills`](https://github.com/vercel-labs/skills) installer, which finds every skill in this repository and asks which tools to install them for:

```
npx skills add smitravitz/AgentSkills
npx skills add smitravitz/AgentSkills --skill click
```

**By hand:** copy a skill's folder (for example `plugins/click/skills/click/`) into the skills folder your tool reads, such as `.agents/skills/` in a project. Each skill folder is self-contained.

**Claude Code plugin marketplace**, which also keeps whole plugins updated by version:

```
/plugin marketplace add smitravitz/AgentSkills
/plugin install foss-app-studio@smitravitz-agentskills
```

## Plugins

| Plugin | Version | Skills | What it does |
|---|---|---|---|
| [foss-app-studio](plugins/foss-app-studio) | 0.8.0 | `app-studio`, `observe`, `github-best-practices`, `tdd`, `app-architect`, `frontend-design`, `improve-project`, `privacy-first-foss` | Build privacy-first FOSS apps: test-first, principled architecture, distinctive UI, audits, safe GitHub workflow. `app-studio` runs them all. |
| [simple-scripts](plugins/simple-scripts) | 0.4.0 | `simple-scripts`, `bash-simple`, `python-simple`, `html-simple` | Bash, Python and offline HTML written to be simple to read. `simple-scripts` loads the shared rules once, then the languages a task needs. |
| [isolate-first-debugging](plugins/isolate-first-debugging) | 0.1.0 | `isolate-first-debugging` | Rank likely causes, run the cheapest decisive check first, fix with the smallest diff. |
| [click](plugins/click) | 0.1.1 | `click` | Make a technical concept click: core mental model, real terms, a minimal trace. |
| [flashcard-maker](plugins/flashcard-maker) | 0.1.3 | `flashcard-maker` | Build an offline typed-recall flashcard game. |
| [personalization-instructions](plugins/personalization-instructions) | 0.3.0 | `personalization-instructions` | Write or audit custom instructions, memory and agent instruction files for any assistant, with a scored rubric. |
| [proof-writer-ai](plugins/proof-writer-ai) | 0.2.0 | `proof-writer-ai` | Machine-readable mathematical proofs other AI models can verify and extend. |
| [rag-chunk-prep](plugins/rag-chunk-prep) | 0.2.1 | `rag-chunk-prep` | Prepare JSON, JSONL and Markdown for retrieval indexes. |

## Layout

```
plugins/<plugin>/
  skills/<skill>/SKILL.md         one self-contained folder per skill (Agent Skills format),
                                  with its references/, scripts/ and assets/
  shared/                         source of files copied into several of the plugin's skills
  .claude-plugin/plugin.json      plugin name and version (read by the Claude Code marketplace
                                  and by the skills installer)
  README.md                       optional
.claude-plugin/marketplace.json   the plugin catalogue
scripts/check.py                  checks manifests, skill frontmatter and skill text
```

The `.claude-plugin/` manifests are packaging only: they hold names, versions and descriptions, never instructions, so no skill depends on them.

## Adding or changing a skill

Agents and contributors follow [AGENTS.md](AGENTS.md): every skill is public, so it carries no personal details, private scenarios or machine-specific paths.

1. New skill in an existing plugin: add `plugins/<plugin>/skills/<skill>/SKILL.md`. New plugin: add `plugins/<plugin>/.claude-plugin/plugin.json` and an entry in `.claude-plugin/marketplace.json`.
2. Bump the plugin's `version` in its `plugin.json` ([semantic versioning](https://semver.org)): installed copies only update when it changes.
3. Add a line to [CHANGELOG.md](CHANGELOG.md).
4. Run `python3 scripts/check.py` (and `claude plugin validate .` if you have Claude Code).
5. After merging, tag the release as `<plugin>-v<version>`, for example `foss-app-studio-v0.5.1`.

## License

[MPL-2.0](LICENSE), except where a skill folder carries its own `LICENSE.txt`: `frontend-design` (Apache-2.0), `observe` (CC BY 4.0) and `improve-project` (adapted from MIT-licensed work, credited in its `LICENSE.txt`).

# Agent instructions

This repository publishes agent skills for anyone to install and reuse. Everything in it is public and should read as finished, professional work.

## Layout

- `.claude-plugin/marketplace.json` lists every plugin with its name, version and description. It is the only tool-specific folder: installers read it (the Claude Code marketplace requires that path), and it holds packaging only, never instructions.
- `skills/<skill>/SKILL.md` is one skill, with its `references/`, `scripts/`, `assets/` and licence file beside it. It is the only place a skill is edited.
- Plugins are entries in `.claude-plugin/marketplace.json`, each with `"source": "./"` and a `skills` list of the `./skills/<skill>` folders it holds. A skill may belong to more than one plugin.
- `plugins/<plugin>/` arranges the skills by plugin: a hand-written `README.md` and a generated copy of each of its skills. Never edit the copies: change the skill under `skills/`, then run `python3 scripts/sync_plugins.py`.
- `scripts/check.py` checks manifests, skill frontmatter and published text. CI (`.github/workflows/check.yml`) runs it on every push.

## Public-facing content

Every skill must work for a stranger who has never met the author. Before adding or changing a skill, and again before committing:

- **No personal details.** No names, usernames, email addresses, account ids, employers, clients, locations or personal habits. The only names allowed are author and licence credits (manifests, `LICENSE` files, attribution blocks) and public sources being cited.
- **No private scenarios.** Examples use neutral, invented cases ("a weather dashboard", "a CSV of monthly sales"), never a real project, client, dataset or conversation. Describe the reader as "the user" or "the maintainer", never as a specific person.
- **No machine-specific paths or settings.** No home folders (`/home/<name>`, `/Users/<name>`, `C:\Users\<name>`), drive letters, synced-folder names or local tool configuration. Use relative paths or placeholders such as `<project>/`, `OWNER/REPO`.
- **No dependencies on unpublished skills.** Don't name a skill, command or file that isn't in this repository or a public, cited source.
- **No AI chat traces.** No links to chat sessions, session ids or `Claude-Session:` trailers, in files, commits, tags or release notes.
- **Professional tone.** Plain, direct, third-person instructions. No first-person anecdotes, in-jokes, marketing copy or status notes such as "for now" or "I usually".
- **Tool-agnostic.** A skill must run in any agent tool that loads `SKILL.md` folders. Describe capabilities ("load the skill", "run the script", "ask the user"), not one product's internal tool names. Name products only as examples, alongside alternatives, or where the skill is about that product's own settings. Refer to other skills by bare name.
- **Self-contained.** A skill reads only files inside its own folder. A file several of a plugin's skills share lives in `shared/<plugin>/` and is copied into each skill's `references/`; `scripts/check.py` fails while a copy differs.
- **Keep third-party credit.** Skills adapted from others keep their licence file and attribution block, and say what was changed.

## Writing skills

- **Legible names.** Plugin and skill names say what they do in plain words, and folders are named after them, never repeated inside themselves (no `x/skills/x`) (`concept-explainer`, `retrieval-chunking`); not shorthand, slang or unexplained acronyms. When renaming a plugin, add the old name to `renames` in `.claude-plugin/marketplace.json` so existing installs follow it.
- Follow the [Agent Skills](https://agentskills.io) format: a `SKILL.md` with `name` (lowercase letters, digits and hyphens, matching its folder, at most 64 characters) and `description` (what it does and when to use it, at most 1024 characters).
- Put only what changes the agent's behaviour in `SKILL.md`; move long reference material to `references/`, loaded on demand.
- **Group skills.** A plugin with two or more skills that are often used together gets a group skill named after the plugin (like `app-studio` or `simple-scripts`) that loads them in one command, when that lowers token use: one load instead of several, shared files read once, members skipped when the task doesn't need them. Keep its description short and narrow, because every description costs tokens in every session. See `skills/observe/references/skill-authoring.md`.
- Test any command a skill tells the agent to run before committing it.

## Versions and releases

- Bump the plugin's `version` in its `.claude-plugin/marketplace.json` entry on every change (semantic versioning): installed copies update only when it changes.
- Add a line to `CHANGELOG.md` under today's date.
- Releases are tagged `<plugin>-v<version>` by the maintainer.

## Before committing

```
python3 scripts/sync_plugins.py
python3 scripts/check.py
(cd skills/<skill> && python3 -m unittest discover -s scripts/tests)   # skills with script tests
claude plugin validate .    # where Claude Code is installed
```

All must pass. Then re-read every changed line against "Public-facing content" above: the checker catches known patterns, not every personal detail.

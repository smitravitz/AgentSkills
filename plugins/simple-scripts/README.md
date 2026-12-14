# simple-scripts

## Install

```
/plugin install simple-scripts --marketplace smitravitz/AgentSkills
```

Three skills that write code you can read top to bottom, plus the `simple-scripts` group skill, which loads the shared rules once and then the language skills a task needs:

- **bash-simple** — Bash for Ubuntu that also runs unchanged on macOS
- **python-simple** — plain top-to-bottom Python
- **html-simple** — one self-contained HTML page that opens offline, usually to visualize something

## How the shared rules work

`shared/simple-scripts/simple-core.md` at the repository root holds everything the skills have in common: explaining as you go, readable names, nothing clever, file shape, new-vs-rewrite scope, a pre-flight check and the response format. Each skill's first instruction is to read its copy of that file, then apply its own language-specific rules on top. Where they differ, the skill wins.

Each skill ships its own copy as `references/simple-core.md`, so a skill still works when it is installed on its own, by any agent tool. Edit a shared rule once in `shared/simple-scripts/simple-core.md` at the repository root, then copy it to every skill (`scripts/check.py` fails while the copies differ); edit a language rule in that skill's `SKILL.md`.

If standalone copies of these skills are also installed, remove them so only the plugin versions trigger.

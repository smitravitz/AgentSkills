# Changelog

Each plugin is versioned on its own. Format: [Keep a Changelog](https://keepachangelog.com), versions: [Semantic Versioning](https://semver.org).

## 2026-12-14 (deep-work-budget)

### Added
- deep-work-budget 0.1.0, a standalone toolkit for cutting the cost of complex work on high-reasoning models, usable in any agent tool that reads `SKILL.md` folders, VS Code included, with a README listing each skill and the sourced evidence for each lever:
  - `cost-levers`: fewer turns, a cache-friendly session, model and effort matched to each step, sub-agent and advisor delegation, trimmed tool overhead, batch pricing, cost measured per solved problem; sources in `references/evidence.md`.
  - `context-ledger`: a version-controlled folder of hard-won project conclusions, with `ledger_check.py` to flag stale, oversized or unindexed files at no token cost and `references/automation.md` to run it from a git hook, CI or session start. Clerical upkeep can run on a cheaper model; new facts are decided by the strongest one.
  - `architecture-debugging`: cross-component faults bisected in space, time and conditions with local checks, invariants tested at boundaries, conclusions recorded in the ledger.
  - `bisect-and-index`, formerly the `budget-guard` skill: benchmarked `git bisect run` rules, `bisect.sh`, `focus_pack.py` and `code_index.py`.
  - `handoff-note`, moved from budget-guard.
  - `deep-work-budget`, a group skill that loads the others when a step needs them, and an always-on block for standing instructions.
- README: installing skills in VS Code.

### Changed
- dev-workflow 0.3.0 and foss-app-studio 0.10.1: their group skills load `bisect-and-index` from deep-work-budget in place of `budget-guard`.

### Removed
- The budget-guard plugin. The catalogue renames it to deep-work-budget, so existing installs follow its skills.

## 2026-12-13 (budget-guard)

### Added
- budget-guard 0.1.0: `budget-guard`, an always-on block for standing instructions that sends regressions with a known-good commit straight to `git bisect run`, guarded against stale Python bytecode, then to the guilty commit alone. Benchmarked on Opus 5.5: 33-41% fewer model calls and 36-43% fewer input tokens than no rules (`references/benchmark.md`). Optional scripts: `bisect.sh` for unattended bisects with a focus pack, `code_index.py` for definition and reference queries in large repositories, `install_hooks.sh` to keep the index warm. Also `handoff-note` for compact handoffs between sessions. No group skill: the two are rarely loaded together.
- dev-workflow 0.2.0: `pr-description` and `release-ready` (a public-readiness scan script, then version bump, changelog and tag); the `dev-workflow` group loads each skill only at the step that uses it.
- proof-writer-ai 0.2.1 and rag-chunk-prep 0.2.2: unit tests for their scripts, run in CI.

### Changed
- foss-app-studio 0.10.0: `app-studio` loads `observe` and `github-best-practices` first and every other skill, `budget-guard` included, only at the step that needs it.

### Fixed
- Compiled Python files committed by mistake are removed, and a `.gitignore` keeps them out.
- rag-chunk-prep 0.2.2: split chunks now budget for their breadcrumb, so every chunk stays within `--max-tokens`.

## 2026-12-13 (plugin reclustering)

### Added
- dev-workflow 0.1.0: `github-best-practices`, `improve-project` and `tdd` (from foss-app-studio) and `isolate-first-debugging` (formerly its own plugin), plus a `dev-workflow` group skill.
- skill-workshop 0.1.0: `observe` (from foss-app-studio) and `personalization-instructions` (formerly its own plugin). No group skill: the two are rarely used together.

### Changed
- foss-app-studio 0.9.0: keeps the app-specific skills and gains `flashcard-maker` (formerly its own plugin); `app-studio` names which plugin provides each skill it loads.
- The catalogue renames `isolate-first-debugging` → dev-workflow, `personalization-instructions` → skill-workshop and `flashcard-maker` → foss-app-studio, so existing installs follow their skills.

## 2026-12-13 (one packaging folder)

### Changed
- Plugin metadata (version, description, author) moved from each `plugins/<plugin>/.claude-plugin/plugin.json` into its `.claude-plugin/marketplace.json` entry; the per-plugin folders are gone.
- Removed the repository's `.claude/settings.json`; chat links in commits are still blocked by CI.

## 2026-12-13 (tool-agnostic)

### Changed
- All skills run in any agent tool that loads `SKILL.md` folders: no one product's internal tool names, skills referred to by bare name, products named only as examples.
- foss-app-studio 0.8.0: agent-file guidance (github-best-practices, privacy-first-foss) centres on `AGENTS.md` with optional per-tool adapters and deny-only settings; the audit script no longer expects Claude Code files; never-publish patterns also catch ChatGPT and Gemini share links; observe's environment wording is tool-neutral.
- simple-scripts 0.4.0: each skill ships its own copy of `simple-core.md`, so it works when installed alone.
- personalization-instructions 0.3.0: covers ChatGPT, Claude, Gemini and coding-agent instruction files equally.
- flashcard-maker 0.1.3, rag-chunk-prep 0.2.1: tool-neutral wording.
- README: install with the open `skills` installer for any agent tool, by hand, or through the Claude Code marketplace.

## 2026-12-13 (token trims)

### Changed
- proof-writer-ai 0.2.0: linter moved out of SKILL.md into `scripts/lint_proof.py` (about 900 fewer words loaded per run).
- rag-chunk-prep 0.2.0: preprocessor moved out of SKILL.md into `scripts/chunk_prep.py`; SKILL.md halves in size.
- personalization-instructions 0.2.0: reference sections R1–R7 moved to `references/`, loaded at the step that needs them.
- foss-app-studio 0.7.0: privacy-first-foss sections 4, 5 and 7 moved to `references/`; observe's log numbering, write-back safety and archival moved to `references/log-safety.md`; tdd's commit section now defers to github-best-practices.
- flashcard-maker 0.1.2: repository and agent-file rules now defer to privacy-first-foss and github-best-practices, keeping only what is specific to the app.

## 2026-12-13

### Added
- simple-scripts 0.3.0: `simple-scripts` group skill that reads the shared rules once and loads only the languages a task needs.
- foss-app-studio 0.6.0: `observe` skill-authoring guide now covers group skills for multi-skill plugins.
- AGENTS.md with public-facing content rules; `scripts/check.py` now flags personal details in skill text.

### Changed
- foss-app-studio 0.6.0: `tdd` commit rules are general defaults that defer to each repository's own agent files; the upstream `observe` README and user guide are no longer bundled.
- click 0.1.1, personalization-instructions 0.1.1, rag-chunk-prep 0.1.1, flashcard-maker 0.1.1: removed references to unpublished skills, a personal shortcut and platform-specific triggers.

## 2026-12-13 (initial import)

### Added
- foss-app-studio 0.5.1
- simple-scripts 0.2.0
- isolate-first-debugging 0.1.0
- click 0.1.0
- flashcard-maker 0.1.0
- personalization-instructions 0.1.0
- proof-writer-ai 0.1.0
- rag-chunk-prep 0.1.0

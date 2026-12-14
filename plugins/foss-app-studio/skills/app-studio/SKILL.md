---
name: "app-studio"
description: "Run the whole app-building toolkit on one app task in a single command: observe, a survey, GitHub workflow and safety, principled implementation test-first, UI design, and privacy rules when the project opts in. Use only when the user invokes /app-studio, calls it the app builder (\"use the app builder\", \"run app builder on this\"), or asks to use the whole studio, all the app skills, or the full toolkit."
---

# App Studio

Load the toolkit's skills (with the agent tool's skill loader, or by reading each skill's
`SKILL.md` where there is none), then do the user's task with them in force. Each skill's own
rules still govern its part of the work. Every load costs context, so load the always-on
skills first and every other skill only when its step in the work order starts and the task
needs it. A skill for a step the task never reaches is never loaded.

## 1. Load the skills

Always, in the first turn:

1. `observe`.
2. `github-best-practices`. It governs branches, commits, hooks, CI, secrets and what may be
   published, for every task in a repository.

At the step that needs them:

3. `improve-project` — at the survey step, when the task touches code not yet read this
   session or the request is a review. Skip it for a small change with a known location.
   Alongside an implementing skill it runs in its survey mode; on a pure review request it runs
   normally. Pass the request's intent on as its mode word: "what's next", "roadmap" or
   "features" → `next`; "review my branch" → `review`; "architecture" → `architecture`.
4. `app-architect` — at the placing step, when the task changes or adds code.
5. `tdd` — at the build step, when the task changes or adds code.
6. `frontend-design` — at the UI step, when the task builds or reshapes UI.
7. `privacy-first-foss` — at the privacy step, only when the repository has a `privacy.toml`
   at its root, or the request uses privacy-centric terms (privacy, FOSS, F-Droid, open source,
   trackers, telemetry, data exfiltration, anti-features, reproducible builds, de-Googled,
   offline-first, or the licences of bundled data, fonts or assets). Otherwise skip it.
8. `bisect-and-index` — when a step meets a regression with a known-good commit or tag, or a
   search in a large repository. Skip it otherwise.

`app-architect`, `frontend-design` and `privacy-first-foss` ship in the foss-app-studio plugin;
`github-best-practices`, `improve-project` and `tdd` in dev-workflow; `observe` in
skill-workshop; `bisect-and-index` in deep-work-budget. Where a tool namespaces skills by plugin, use the prefixed names
(`dev-workflow:tdd`, `skill-workshop:observe`, and so on). If a skill isn't installed, say which
plugin provides it and carry on with the rest.

## 2. Say what loads

In one line before starting work, list the skills loaded now, those planned for later steps,
and any skipped with the reason, e.g. "Loaded observe, github-best-practices.
Later: app-architect, tdd. Skipped improve-project (known one-file change), frontend-design (no
UI change) and privacy-first-foss (no privacy.toml or privacy request)." The user can then add a
skipped one by asking.

## 3. Work order

1. Ready the repository: github-best-practices' checks before a first commit (hooks turned on,
   history clean of anything never to publish, the repository's agent files read), then a
   branch named for the change.
2. Survey: improve-project's profile and recon of the parts the task touches.
3. Place the change: app-architect decides where it belongs and what it supersedes.
4. Build test-first: tdd's red-green-refactor loop at the seams app-architect chose.
5. UI: frontend-design for any screen the change creates or reshapes.
6. Privacy: when loaded, privacy-first-foss checks the change against `privacy.toml` before it
   is called done.
7. Ship: github-best-practices' loop: commit, push the branch, check CI, hand over the
   pull-request link. Tag a release only on a green main commit, and only when asked.
8. Report: the result, then survey findings outside the task's scope (including repository
   setup gaps github-best-practices found), then observe's notes.

When improve-project runs a mode that changes nothing (`next`, `review`, `architecture`): its
profile and recon, the mode's own output, how each option fits `privacy.toml` when
privacy-first-foss loaded, then ask which to plan.

When two skills disagree, the more specific one wins for its own area (privacy rules over a
dependency app-architect would add; tdd over how tests are written; github-best-practices over
how branches, CI and releases are handled). The repository's own agent files win over both
skills' defaults for committing.

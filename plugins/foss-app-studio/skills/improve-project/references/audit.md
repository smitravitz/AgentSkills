# Audit: categories, effort, vetting, presenting

Read when: a bare audit or a focus-word audit (read only the named category plus the shared sections). Category 9 (Direction) has its own file, listed in SKILL.md.

## Phase 2 — Audit

A finding needs evidence: `orders/api.ts:142 issues one query per item inside a loop`, not "probably has N+1s somewhere". Weight the categories by the project profile.

**1. Correctness**: swallowed errors, unawaited promises, races on shared state, missing cleanup (listeners, effects), null flows hidden by `!` or `?.`, off-by-one and empty-collection cases, unhandled enum branches, check-then-act, non-idempotent retries, clusters of `any`/casts/`@ts-ignore`, leaked handles.

**2. Security** (defensive framing; no runnable misuse strings): committed or logged credentials (location and type only, plus rotation), request data reaching SQL/shell/HTML/eval/file paths, missing server-side authorization or ownership checks, CSRF on state changes, unvalidated input contracts and uploads, mass assignment, reachable critical/high advisories from the ecosystem's audit command, risky production config (CORS with credentials, missing CSP where it matters, cookie flags, debug on), PII in logs or error responses. Standard conventions (`https_proxy`, `~/.netrc`) are not findings unless the code adds risk.

**3. Performance**: algorithmic and architectural wins only: N+1s, wrong complexity in hot loops, repeated expensive work with no cache, over-fetching and unbounded lists, heavy dependencies for trivial use, missing code-splitting, render waterfalls, sync work that belongs in a queue, slow CI from missing caching. Claims about speed or size need a measurement or a clear way to take one.

**4. Tests**: which untested code is dangerous, not a percentage. Critical paths with no coverage; high-churn modules without tests ("characterization tests first"); tests that assert nothing, test their mocks, or flake (real timers, network, order); missing layers; and whether there's one command that says the project works.

**5. Architecture & code quality**: use the Architecture vocabulary and the Review standards (SKILL.md lists both files for this category); in a full audit apply both to the hot spots. Duplication and drifted copies, layering violations and cycles, junk-drawer utils, dead code and rolled-out flags still branching, god files (and any file past ~1,000 lines), three ways of doing one thing, premature or missing abstractions, shallow modules, spaghetti conditionals.

**6. Dependencies & migrations**: costly major-version lag (EOL, security cutoffs), deprecated APIs with removal dates, abandoned dependencies on critical paths, duplicates solving one problem, lockfile drift. Estimate blast radius for each migration.

**7. DX & tooling**: missing typecheck/lint/format/hooks, slow feedback loops, wrong or incomplete setup docs, undocumented env vars, no `CLAUDE.md`/`AGENTS.md` where agents will execute plans, unstructured logs.

**8. Docs** (lowest default priority): public API without reference docs, decisions nobody can reconstruct in contested areas, docs that are actively wrong.

**9. Direction**: in its own file; in scope at `standard` and `deep`.

**Effort levels**

| | `quick` | `standard` (default) | `deep` |
|---|---|---|---|
| Coverage | hot spots only | hot-spot weighted, key packages | whole repo |
| Subagents | 0–1 | ≤4 | ≤8, one per category |
| Categories | correctness, security, tests (+ the profile's top concern) | all nine | all nine |
| Findings | top ~6, HIGH confidence | full table | full table incl. LOW "investigate" items |

On a real-size repo, fan out read-only subagents (Explore agents where available). They don't inherit this skill, so each prompt includes: the recon and profile facts that scope it, risk hints for this project type, decided tradeoffs not to report, the finding format verbatim (the template SKILL.md lists), "findings only, no fixes, no file dumps", and Hard Rules 4 and 6 from SKILL.md verbatim. Without subagents, audit directly in priority order. Always say what was *not* audited.

**Priority** = impact ÷ effort, discounted by confidence and fix risk. Tiebreakers: what unblocks other work (verification baseline, characterization tests) first; HIGH-confidence security above equal leverage; fixes with a clean verification story; "not worth doing" is a valid verdict, recorded with a line of reasoning.

## Phase 3 — Vet, prioritize, confirm

**Vet everything before presenting: subagents over-report.** Open every cited location yourself. Expect by-design behaviour reported as a problem, settled ADR tradeoffs, wrong files or lines, and duplicates. Correct, downgrade or reject, and list rejections in the index so they aren't re-audited.

Present the profile, then the vetted table ordered by priority:

| # | Finding | Category | Impact | Effort | Risk | Evidence |

Then, when Direction is in scope, the direction findings in their own section, never ranked against bugs. Name dependency order ("characterization tests in 002 before the refactor in 005"). Ask which to plan (suggest the top 3–5). If nobody can answer, plan the top 3–5 and record that default.

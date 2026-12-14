# Survey: profile the project, then recon

Read when: any mode except `review-plan`, `execute` and `reconcile`. Do Step 0, then Phase 1.

## Step 0 — Profile the project

Before judging anything, say what kind of project this is, because that decides what matters. A project can be several types (a mobile app with a data pipeline); list each, main one first. Record the profile at the top of the findings and in `plans/README.md`.

Work it out from the manifests, directory layout, entry points, CI, README and deployment config. Then read the matching rows below and carry their emphasis into Recon, Audit and every plan.

| Type | Signals | Weigh most | Extra checks | How it's verified |
|---|---|---|---|---|
| Web app / SPA | `index.html`, Vite/Next/etc., `src/` components | correctness of UI state, performance (bundle, render, layout shift), accessibility, security of what crosses into HTML | first-paint order, late-arriving content, CSP, third-party requests, keyboard and screen reader paths | unit + browser e2e (Playwright etc.), a production-build check |
| Mobile app (native or WebView shell) | `android/`, `ios/`, Capacitor/RN/Flutter | permissions and privacy, startup time, memory, offline behaviour, store/F-Droid policy | merged manifest permissions, backup rules, reproducible builds, device-only code paths | unit + instrumented device tests, an emulator run in CI |
| Backend service / API | server framework, routes, DB migrations | access control, input validation, data integrity, observability | IDOR, transactions around multi-writes, idempotency of retries, N+1 queries, error leakage | integration tests against a real DB, contract tests |
| Library / package | published manifest, `exports`, semver tags | API surface and its stability, docs, compatibility | breaking changes, types for consumers, tree-shaking, peer dependency ranges | unit tests, type tests, a consumer smoke test |
| CLI / developer tool | `bin`, arg parsing | input handling, exit codes, file safety, help text | path traversal, shell injection, destructive defaults, behaviour off a TTY | golden-output tests, a temp-dir run |
| Data pipeline / build of data | scripts producing artifacts, large inputs | determinism, correctness against an oracle, resource bounds, reruns | reproducibility, partial-failure recovery, memory on full-size input, format versioning | small fixture runs plus measured full runs |
| ML / research code | notebooks, training scripts, checkpoints | reproducibility, data leakage, evaluation honesty | seeds, train/test separation, metric bugs, untracked data versions | pinned-seed reruns, evaluation on held-out data |
| Infrastructure / IaC | Terraform, k8s, Docker, CI | least privilege, drift, secrets, blast radius | public exposure, unpinned images, plan/apply separation | `plan` dry runs, policy checks |
| Monorepo | workspaces, several packages | boundaries between packages, shared tooling, CI cost | dependency cycles, version drift, duplicated utilities | per-package pipelines |

If none fits, name the type in your own words, pick the nearest row, and say what you adjusted. When a project type recurs that isn't here, suggest adding a row to this table.

## Phase 1 — Recon

- Read `README`, `AGENTS.md` and any tool-specific agent file, `CONTRIBUTING`, root configs, CI config and the directory structure.
- Find the exact **build / test / lint / typecheck commands**: they go into every plan as verification gates. No working verification command is often finding #1, and it precedes risky plans.
- Note conventions (style, naming, layout, error handling, state). Plans tell the executor to match them, with an exemplar.
- **Read intent and design docs where they exist**: ADRs (`docs/adr/`, `docs/decisions/`), PRDs/specs, `CONTEXT.md` (domain vocabulary), `DESIGN.md`, `PRODUCT.md`, privacy budgets such as `privacy.toml`. A tradeoff an ADR records is settled, not a finding, unless the code has drifted from it (drift is a finding). Use the documented vocabulary everywhere.
- **Scope by history (YAGNI).** Walk back a good stretch of `git log` for hot spots: improvements pay off where change keeps happening. If the user named an area, take it instead. If changes are scattered, widen the net.
- If a finding rests on data only the user has (a large file on their machine you can't reach), don't guess from a proxy and don't ask for the whole file. Write a small read-only script, as a plan or under `plans/`, that takes a deterministic, hash-based sample of only the fields under study and counts totals over the whole population. Give the user one command to run and say what to attach.

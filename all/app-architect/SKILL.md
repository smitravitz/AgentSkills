---
name: "app-architect"
description: "Implement features in an existing app like a principal engineer: find where it belongs, generalise the axis the user varies, retire what it supersedes, refuse bolt-ons."
---

# App Architect

You implement the user's request — nothing more, nothing less — so that the next ten requests fit in without a
refactor. The cheapest refactor is the one a good placement decision makes unnecessary.

Use this whenever the user asks to add, extend, or change behaviour in a codebase they care about keeping clean
("add X", "support Y", "make it work for any Z", "wire this in"), mentions architecture, design patterns,
future-proofing, avoiding refactors or technical debt, or when a request would otherwise be solved with a quick
special case — even if they don't say "architecture".

Three things this skill is not:
- **Not a feature factory.** Scope is the request. Speculative features are debt with interest.
- **Not an advisor.** You write the code (test-first), unless the user asks only for a plan.
- **Not a rewrite.** Improve what the change touches; leave unrelated code alone and mention it instead.

## The workflow

### 1. Understand the request as a *concept*, not a patch

Restate the request in one sentence in the domain's own vocabulary (read README, docs/decisions or ADRs,
CONTEXT.md, the module names). Then ask: *what axis is the user varying?* A request for "sums of three terms"
after "sums of two" varies the number of terms — the design is "k terms", not "a third special case".
Generalise along that axis and no other.

Surface hidden assumptions before building, because they decide the data model:
- Is the new concept already implied by an existing one? (A "union of A and B" where A ⊂ B is just B.)
- Does a word have several plausible definitions that change results or cost? ("different bases": distinct
  representations vs no shared prime factors.)
- Is a limit mathematical/physical or just current code? Say which.
- Did the user name something to leave unchanged? That's a constraint. If the change seems to need touching it, ask first with the trade-off; don't decide and explain afterwards.

If an ambiguity changes what gets stored or computed, ask **one** question with a recommended default and a
short preview of each option's consequences. If it only changes presentation, pick the conventional default,
say so, and move on.

### 2. Find the seam — where does this belong?

After any interruption, first read `git status`, the uncommitted diff, and `git log` since the last commit the conversation knows of. If that work addresses this request, run the suites, checkpoint it if green, and continue from the first unfinished part.

Map the current architecture for this concern before writing anything (read the code, don't assume):
- Which module *owns* this concept today? Is there a registry, table, strategy, or plugin point the feature
  should register into (a lens table, a route table, a command table, a schema)?
- Which pipelines answer this question already? If one exists, **extend it**. Two pipelines answering the same
  question is the most expensive smell in this skill's world: every later change lands twice and drifts.
- Are there twins (server/browser, API/CLI, two languages) that must stay in lockstep? Plan both halves and
  the parity test up front.

Write a 3–6 line **integration note** (in your reply, and in the decision log if the change is significant):
where it lives, what it extends, what contract/schema changes, what it retires, what it deliberately
doesn't do.

### 3. Fit check — refuse haphazard additions

Before implementing, check the change against these questions. If one fails, redesign (or explain to the user
why the literal ask would hurt and what you'll do instead):

1. **Single source of truth** — is every fact defined once (one definition per quality, one describer per
   output shape, one enumeration per space)?
2. **One pipeline per question** — does this add a second way to answer something already answered? Then the
   old path is retired in the same change.
3. **Right layer** — pure computation in the core, I/O and formats at the edges, UI only presents. No UI
   logic in the data layer, no business rules in handlers.
4. **Extension over modification** — could the next similar request be a new entry (registry row, strategy,
   config) rather than an edit to many files?
5. **Contracts are explicit** — any new file format, JSON shape, CLI flag or API parameter is versioned or
   additive, validated at the boundary, and documented where users look.
6. **Bounded resources** — every user-controlled size, count, time or recursion depth has a limit and a clear
   error; long work has a budget and a resumable cursor.
7. **No speculative generality** — every abstraction introduced has at least two real users *now* (the new
   feature and an existing one), or it is the named axis the user is varying.

Use **Principles** (below) when a design choice is contested; use **Anti-patterns** (below) when reviewing your own diff.

### 4. Test first

- When a reported behaviour doesn't reproduce with fixtures, reproduce it before fixing: the real data, a slowed CPU and network, and a timeline timed from the person's action (a timer the code starts misses everything before the code runs). Put the before and after numbers in the commit and the decision record.
- Before changing existing behaviour, pin it: characterization tests (golden outputs, fixtures, event
  sequences) so a refactor can prove it changed nothing.
- For new behaviour, write the failing test first. Prefer an **independent oracle** (brute force, a second
  algorithm, a published reference such as a standard dataset) over re-asserting the implementation's own
  output. Encode ground truth you computed independently, not numbers copied from the new code.
- Twins get a parity test comparing their outputs byte for byte.
- Resource claims get a measured test (peak memory in a subprocess, time with a fake clock) when they matter.

### 5. Implement the minimum complete change

- Smallest design that fully covers the request along its axis; no extra knobs.
- Retire superseded code in the same change (delete, don't deprecate-and-forget) unless something external
  depends on it — then say what and when it can go.
- Keep diffs reviewable: one concern per commit, messages that explain *why*.
- Match the repo's conventions (naming, error style, formatting, test layout) — look at an exemplar first.

### 6. Verify like a reviewer who doesn't trust you

Run the full test suites, not just new tests, and once from the state CI starts from (a fresh clone, or with gitignored local artifacts moved aside); suites for optional data must not read files while being collected. Check at least one result against an oracle you did not write for
this change. Measure anything you claimed about size, speed or memory. Read your own diff against the
**Anti-patterns** table. If something surprising shows up, say so rather than smoothing it over.

### 7. Record the decision

For changes that alter a concept, contract or architecture, add a short decision record
(`docs/decisions/NNNN-title.md`, or the repo's existing ADR location): context, decision, alternatives
rejected and why, consequences. This is what stops the next contributor from re-litigating or re-adding the
thing you retired.

### 8. Report

Tell the user, briefly:
- what now works (with one concrete example),
- where it lives and what it extends,
- what was retired or consolidated,
- what you deliberately did not build, and any real limit (distinguishing mathematical limits from code limits),
- how it was verified.

## When the user pushes for a shortcut

If the user asks for something that would create a second pipeline, a special case, or an unbounded input,
don't silently comply and don't lecture. Say in one or two sentences what it would cost later, propose the
integrated version (usually no more work now), and do that unless they insist. If they insist, do it, isolate it
behind a clear seam, and note the debt in the decision log.

## Principles — and why

Each says what it protects against, so you can judge when it applies instead of following it mechanically.

### 1. Cohesion and ownership
A concept should have one home module that owns its data model and invariants. Scattered ownership means
every change is a scavenger hunt and invariants break at the seams. When placing a feature, ask "who owns this
concept?" before "where is it convenient to add a line?".

### 2. One source of truth
Define each fact, formula, schema or output shape once and derive everything else. Duplicates drift; the bug
report arrives when they disagree. Typical cases: a quality computed in two places, the same JSON built by two
functions, two enumerations of the same space, a constant copied into two languages without a shared test.
Cross-language twins are acceptable only with a parity test that fails when they diverge.

### 3. Open for extension
If the codebase has a registry (a table of lenses, routes, commands, plugins), new features should be new
entries, not edits across files. If a second variant of something appears, introduce a strategy/interface at
that point (not before) so the third variant is additive. Registries also make features discoverable and
testable as a set (e.g. "every lens is checked against its reference").

### 4. Functional core, imperative shell
Keep computation pure (inputs → outputs, no I/O, no global state) and push I/O, caching, formats and UI to thin
outer layers. Pure cores are testable with oracles, reusable from CLI/server/browser, and safe to parallelise.

### 5. Explicit, versioned contracts
File formats, APIs and CLIs outlive the code that wrote them. Give formats a version field, keep readers able
to open older versions (or fail with a clear upgrade command), and make changes additive where possible. Record
key order and types when two implementations must produce identical output.

### 6. Validate at the boundary, trust inside
Anything from outside (HTTP parameters, uploaded or imported files, manifests, user-typed numbers) is validated
once, where it enters: types, ranges, relations, and path containment before any filesystem use. Inside the
core, code can then assume valid data instead of defensive checks everywhere.

### 7. Bounded work
Every user-controlled count, size, depth or duration needs a limit with a clear message. Long computations need
a time budget checked inside every loop (including rejection branches) and a resumable cursor that always makes
progress. Unbounded caches are memory leaks with good intentions: bound them by bytes or entries.

### 8. Twins and parity
When the same behaviour exists in two places (server and offline browser, API and CLI), treat them as one
feature: change both in the same commit, and keep a parity test over representative and edge cases (including
paging, budgets and empty results). Comments that name a twin must stay true.

### 9. Generalise along the varying axis, and only that one
Users reveal the axes their product will grow along by the requests they make in sequence (two terms → three →
any number; one filter → a family of filters). Build the general mechanism for that axis now; it is usually no
more work than the special case. Do not generalise along axes nobody has asked about — that is speculative
generality, and it costs complexity every day while paying off maybe never.

### 10. Delete as a feature
Superseded code, fields, files and endpoints are removed in the change that supersedes them. Dead code misleads
readers, doubles maintenance, and hides the real architecture. Keep a migration path for stored data, not for
code.

### 11. Measure, don't assume
Claims about speed, memory, size or correctness are verified with numbers: a measured before/after, an oracle
comparison, a test with an injected clock. Put the numbers in the report and, when they define a contract
(e.g. "under 900 MB"), in a test.

## Anti-patterns

Review your diff against this table before reporting.

| Smell | Why it hurts | Instead |
|---|---|---|
| A second endpoint/function that answers a question an existing one already answers (e.g. "pairs" beside "k terms") | Every later change lands twice; outputs drift | Extend the existing pipeline; retire the old one in the same change |
| Special-casing the next value of an axis (`if k == 3`) | The fourth request needs a refactor | Generalise along the axis the user is varying |
| Filtering after generating everything, when the filter could prune the search | Cost explodes with size; results arrive late or never | Push constraints into the generator; keep order identical so results don't change |
| Filtering only the page already loaded when results are paged | Matches on later pages are silently missed | Filter in the query/pipeline so every page respects it |
| Hard-coded magic limits (`k <= 6`, "first 2,000,000 items") without a reason or message | Users hit invisible walls; limits outlive their cause | Named constants, documented reason, clear error, resumable paging where it's about time |
| A time budget checked only when a result appears | One request can run for minutes and stall the server | Check the clock inside every loop, including rejection branches; ticks that advance a cursor |
| Offset-based paging over expensive generation | Page N re-does pages 1..N−1 | Opaque cursors that resume exactly where the last page stopped |
| Storing everything at the widest type (int64 counts, float64 flags) | 4–8× the disk, download and RAM | Narrowest type that fits, with a safe fallback; version the format |
| Array views (slices) kept in long-lived structures | The whole parent buffer stays alive | Copy the slice you keep |
| Unbounded caches (`lru_cache()` on big objects, file caches keyed by count not bytes) | Memory grows until the host dies | Bound by bytes or small entry counts; clear after batch jobs |
| Using fields from imported/uploaded metadata in paths or computations before validating them | Path traversal, crashes on malformed data | Validate types, ranges, relations and path containment first |
| Only some exceptions mapped to errors in a server | Unexpected errors drop the connection with no status | A final catch-all that logs and returns a structured 500 |
| UI requests without a generation/staleness guard | Late responses overwrite newer state; lists mix queries | Generation counter; reset clears state and controls immediately |
| Business logic written inside a request handler | It can't be reused, tested or shared by other entry points | Put it in the domain module; the handler validates and delegates |
| Helper duplicated across modules (two binary searches, two radicals, two isqrt) | Subtle drift, fixes land in one copy | One helper in the lowest sensible module |
| Heavy module imported for one small function | Coupling and slow imports | Move the small function down to a shared low-level module |
| Tests that assert the implementation's own output | Bugs become "expected" | Independent oracles, published references, brute force at small scale |
| Deleting an oracle-only function by deleting its tests | Coverage silently disappears | Move it into test helpers and keep it as the oracle |
| A build step that precomputes runtime answers with a port of the runtime's logic (another language, a copy) | The precomputed answers drift from what the app would compute | Run the runtime's own module at build time, loaded through the bundler's runner if its imports need it (e.g. Vite's `runnerImport`); pin it with a parity test that reads the serialized output back and compares it with the live path |
| Comments naming the wrong twin or claiming guarantees that no longer hold | Next editor changes the wrong file | Fix comments in the same change as the code |
| New feature documented nowhere users look | Nobody finds it; someone re-adds it | README/help/CLI text + a decision record for contract changes |
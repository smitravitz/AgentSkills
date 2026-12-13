# Architecture lens: explore, present, work through

Read when: the `architecture` mode, after the vocabulary file. Order: Explore, Present, wait for the user's pick, Work through.

## Explore

**Explore** the scoped area (one subagent where available), noting friction: understanding one concept means bouncing across many small modules; shallow modules; pure functions extracted for tests while the bugs hide in how they're called; coupled modules leaking across seams; code that's hard to test through its interface. Apply the deletion test to every suspect.

## Present

**Present candidates visually.** Each candidate: a short title naming the deepening; files; a before/after diagram (the centrepiece: boxes for modules, dashed lines for seams, red for leaks, a heavy box for a deep module; graph-shaped relationships as Mermaid, anything editorial as hand-built SVG or divs); problem and solution in one sentence each; wins as short bullets in terms of locality, leverage and tests; a strength badge (`Strong`, `Worth exploring`, `Speculative`); a dependency-category tag (`in-process`, `local-substitutable`, `ports & adapters`, `mock`); and, if it contradicts an ADR, a one-line callout saying why reopening it is worth it (otherwise leave ADR-forbidden refactors out). No paragraphs: if a diagram needs one, redraw it. End with a **Top recommendation**: one larger card, the candidate, one sentence why, a link to its card.

Diagram patterns, mixed so they don't all look alike: a **Mermaid flowchart** for call flow and dependencies (leak edges red, the deep module dark), or a sequence diagram for "6 round-trips before, 1 after"; **hand-built boxes and arrows** (divs plus inline SVG) when the deep module should read as one heavy box with faded internals; a **cross-section** of stacked bands for layers a call passes through; a **mass diagram** (interface rectangle against implementation rectangle: nearly equal = shallow, short over tall = deep); a **call-graph collapse** (a tree of calls before, one box with faded calls inside after). Style: editorial rather than dashboard, generous whitespace, one accent colour plus red for leaks and amber for warnings, diagrams about 320px tall so before and after sit side by side, small uppercase module labels, no interactivity beyond the diagrams.

Where the report goes, never inside the repo: if the host can publish pages (an artifact tool), publish it there; otherwise write a self-contained HTML file to the OS temp directory (`$TMPDIR`, else `/tmp`, or `%TEMP%`) as `architecture-review-<timestamp>.html`, open it when a desktop is available, and give the absolute path. Pin exact library versions for anything loaded from a CDN. Don't propose interfaces yet; ask which candidate to explore.

## Work through

**Work through the chosen one** with the user, one question at a time, each with a recommended answer (a `grilling` skill, if installed, does this): constraints, dependencies, the shape of the deepened module, what sits behind the seam, which tests survive. As decisions settle, with the user's agreement: add new or sharpened terms to `CONTEXT.md` (creating it if needed); when the user rejects a candidate for a reason a future reviewer would need, offer an ADR so it isn't re-suggested. To compare interfaces, design it twice (two independent subagent sketches) and set them side by side. The result becomes a plan in `plans/`.

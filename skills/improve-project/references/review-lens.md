# Review lens: scope, remedies, approval bar, output

Read when: the `review` mode, after the standards file.

Scope: the current branch's changes since the merge base with the default branch (`git diff --name-only $(git merge-base origin/<default> HEAD)..HEAD`), plus their direct callers. Tag each finding `introduced` or `pre-existing`; don't blame the branch for old debt, but say what it builds on. On the default branch or zero commits ahead, say so and offer an audit instead.

Baseline: rethink how the change could be structured to improve quality without changing behaviour; be ambitious and thorough.

Preferred remedies: delete a layer of indirection rather than polish it; reframe the state model so conditionals disappear rather than get centralized; move the ownership boundary so the feature becomes a natural extension of an existing abstraction; turn special cases into a simpler default flow; extract a pure function or helper; split a large file into focused modules; replace condition chains with a typed model or explicit dispatcher; separate orchestration from business logic; collapse duplicate branches; delete wrappers that don't clarify; reuse the canonical helper; make type boundaries explicit; move logic to the layer that owns the concept; parallelize independent work when it also simplifies; make related updates atomic. Don't settle for "maybe rename this" when the issue is structural, or for a cleaner version of the same messy idea when a much simpler idea is plausible. Treat "temporary" branching as likely permanent debt.

Priority: structural regressions; missed dramatic simplifications; spaghetti growth; boundary and type problems; file size; modularity; legibility. A few high-conviction comments beat a list of nits.

**Approval bar** (presumptive blockers unless justified): incidental complexity kept where a code-judo move is plausible; a file pushed past ~1,000 lines; ad-hoc branching tangling an existing flow; feature checks scattered through shared code; an unnecessary wrapper, abstraction or cast-heavy contract; a duplicated helper or logic in the wrong layer.

Output: findings in the standard format plus the line-level comment, in this voice: "this pushes the file past 1k lines. can we decompose this first?", "this adds another special case to a busy flow. can we move it behind its own abstraction?", "this moves complexity around but doesn't delete it. can the model itself be simpler?". Turn the ones the user picks into plans.

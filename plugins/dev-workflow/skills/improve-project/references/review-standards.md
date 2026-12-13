# Review standards

Read when: the `review` mode, and audit category 5 (Architecture & code quality). Apply every standard, and ask its question, of every meaningful change.

0. **Look for the "code judo" move**: a reframing that makes whole branches, helpers, modes or layers disappear. Prefer deleting complexity to rearranging it. Ask: can fewer concepts, branches or helper layers do it? Does a refactor reduce the concepts a reader must hold, or only move them?
1. **No file pushed from under ~1,000 lines to over** without a strong structural reason: ask whether to decompose first.
2. **No spaghetti growth**: ad-hoc conditionals, special cases and one-off flags bolted onto unrelated flows are design problems. Push the logic into its own abstraction, state model, dispatcher or module. Ask: did a cohesive module get more coupled, stateful or hard to scan? Do repeated conditionals signal a missing model or helper?
3. **Local architecture**: does the change improve or worsen it? Working code is not enough.
4. **Direct and boring over magic**: flag brittle generic mechanisms, thin wrappers and pass-through helpers. Ask: is each abstraction earning its keep?
5. **Clean types and boundaries**: question needless optionality, `any`/`unknown`, casts and silent fallbacks covering an unclear invariant. Ask: do casts, optionality or ad-hoc shapes hide the real invariant?
6. **Logic in its canonical layer, existing helpers reused**: flag feature logic leaking into shared code and near-duplicates of a canonical utility. Ask: is the logic in the right file and layer?
7. **Orchestration**: independent work serialized for no reason, and updates that can leave state half-applied. Ask: is it more sequential or less atomic than it needs to be?

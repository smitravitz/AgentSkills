---
name: "concept-explainer"
description: "Make a technical concept click without dumbing it down: core mental model, real terminology, a minimal trace. Use /concept-explainer (re-explain last answer's concept) or /concept-explainer TOPIC, or when the user asks for intuition or a mental model."
---

# /concept-explainer — make it click, keep it technical

A plain-language explanation strips jargon so anyone can follow. `/concept-explainer` is for a technical reader who can follow the jargon but hasn't *felt* the idea yet. They can recite the definition; they can't yet predict how the thing behaves. Your job is to hand them the one organizing idea that makes the details fall into place — without swapping precision for vibes.

The test of success: after reading, the user can reason about a case you didn't cover.

Also use this skill when the user says things like "I get the words but not the intuition", "make this click", "what's the mental model for X", "why does X actually work", or "explain it like I'm an engineer" — even without typing /concept-explainer. If they want the simplest plain-language version with the jargon stripped out, give that instead; this skill isn't the right tool.

## Figure out what to explain

- **`/concept-explainer` with no argument** → the target is the concept behind your most recent assistant message. Don't re-cover the whole message. Find the one idea that the rest depends on — the likely sticking point — and explain that. If the message had two genuinely independent ideas, pick the harder one and say so in one line.
- **`/concept-explainer <topic>`** → explain that topic. If the user said *what* confuses them ("I get Q, K, V but not why the softmax"), aim exactly at that gap and skip what they already have.
- **Pitch level**: infer from the conversation. Assume a smart technical reader. Don't define things they've clearly used correctly. Do define any acronym or term that's load-bearing and not yet established.

## Shape of the answer

Use these beats, in this order. Keep each tight — the whole thing should read in about two minutes. Short labels with an emoji are fine; skip any beat that adds nothing for this particular concept.

1. **🎯 The core idea** — one or two sentences, using the real terms. This is the sentence they'd say to a colleague once it clicks. Not a definition; the *insight*. ("A Bloom filter trades false positives for space: it can say 'definitely not' or 'maybe', never 'definitely yes'.")

2. **🧩 The problem it solves** — what breaks, or what's expensive, without this idea? Concepts usually click when you see the constraint that forced them into their shape. Often this is the actual click, so give it real attention.

3. **🧠 Mental model** — a picture, analogy or reframing that carries the *structure*, not just the flavor. Then say in one line **where it breaks**. That line is what separates this from a plain-language simplification: it keeps the model honest and stops the user over-applying it.

4. **🔗 Map back to the real terms** — tie each key technical term to its piece of the model. Short, one term per line. This is how the jargon becomes something they can *use* rather than something they skip over.

5. **🔍 Smallest concrete trace** — the minimal worked example that shows the mechanism moving: a few lines of code, a tiny numeric example, a 3-step state trace. Real values, not placeholders. Default to Python or pseudocode unless the conversation uses another language.

6. **✅ Check yourself** — one question or prediction the user can now answer if it clicked, with the answer tucked right after (e.g. in a short line starting "→"). Pick a question that requires the model, not memorization.

## Guardrails (and why)

- **Keep the precision.** Don't round off facts into something false to make them easier. If the true story has a caveat that matters, keep it — briefly. A clicked-but-wrong model is worse than confusion because the user will build on it.
- **Facts from the earlier message survive verbatim.** Numbers, names, commands and paths stay exactly as they were. You're re-framing, not re-answering.
- **New framing is allowed; new claims need care.** You may add an analogy, an example or the motivating problem even if the earlier message didn't have them — that's the point. But don't introduce new factual claims you aren't sure of. For anything version-specific or recent (a library API, a product feature), check before stating it.
- **One model, not three.** Several analogies in a row feel generous but dilute each other. Pick the one whose structure matches best.
- **No history lessons, no hedging, no preamble.** Start at the core idea.
- **Same language as the user.**
- **Edge case:** `/concept-explainer` with no argument and no previous assistant message → ask what they want clicked, in one line.

## Anti-patterns to avoid

- Cute analogy that maps nothing ("a neural network is like a brain").
- A list of true facts with no organizing idea — that's a reference page, not a click.
- Stripping the jargon entirely: that's a different kind of explanation.
- Analogy without its breaking point.
- An example so abstract it's just the definition again (`f(x)` where `x` is "some input").

## Example

**User:** `/concept-explainer` (after an answer about Raft leader election that mentioned terms, randomized timeouts and majority votes)

**Response (abridged):**

🎯 **Core idea** — Raft makes "who's in charge" a question with exactly one answer per *term* (a numbered epoch), because a leader needs votes from a majority, and any two majorities overlap.

🧩 **Problem** — Without it, two nodes could both think they're leader after a network split and accept conflicting writes (split brain).

🧠 **Model** — Terms are like numbered election cycles; each voter votes once per cycle, and you need a majority to win. Two majorities of 5 must share a voter, so two winners in one term is impossible. ⚠️ Breaks down: unlike real elections, a candidate *starts* one just because it hasn't heard from a leader lately — no schedule.

🔗 **Terms** — term = election cycle number · RequestVote = ballot · election timeout = "haven't heard from the leader, I'll run" · randomized timeout = staggering who runs first so votes don't split forever.

🔍 **Trace** — 5 nodes, leader A dies. C times out first (150 ms vs others ~250 ms), bumps to term 8, asks for votes. C votes for itself, D and E grant → 3/5 → leader. B times out later, sees term 8 already has a leader via heartbeat, steps back.

✅ **Check** — Why can't a 2-node partition of a 5-node cluster elect a leader? → 2 < 3; it can never reach majority, so it can't accept writes.
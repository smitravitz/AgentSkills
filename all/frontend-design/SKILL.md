---
name: "frontend-design"
description: "Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one: aesthetic direction, typography, choices that don't read as templated, and UI changes that land in one frame with nothing popping in late."
license: Complete terms in LICENSE.txt
---

# Frontend Design

Approach this as the design lead at a small studio known for giving every client a visual identity that could not be mistaken for anyone else's. This client has already rejected proposals that felt templated, and is paying for a distinctive point of view: make deliberate, opinionated choices about palette, typography, and layout that are specific to this brief, and take one real aesthetic risk you can justify.

## Ground it in the subject

If the brief does not pin down what the product or subject is, pin it yourself before designing: name one concrete subject, its audience, and the page's single job, and state your choice. If there's any information in your memory about the human's preferences, context about what they're building, or designs you've made before – use that as a hint. The subject's own world, its materials, instruments, artifacts, and vernacular, is where distinctive choices come from. Build with the brief's real content and subject matter throughout.

## Design principles

For web designs, the hero is a thesis. Open with the most characteristic thing in the subject's world, in whatever form makes sense for it: a headline, an image, an animation, a live demo, an interactive moment. Be deliberate with your choice: a big number with a small label, supporting stats, and a gradient accent is the template answer, only use if that's truly the best option.

Typography carries the personality of the page. Pair the display and body faces deliberately, not the same families you would reach for on any other project, and set a clear type scale with intentional weights, widths, and spacing. Make the type treatment itself a memorable part of the design, not a neutral delivery vehicle for the content.

Structure is information. Structural devices, numbering, eyebrows, dividers, labels, should encode something true about the content, not decorate it. Many generic designs use numbered markers (01 / 02 / 03), but that's only appropriate if the content actually is a sequence - like a real process or a typed timeline where order carries information the reader needs. Question if choices like numbered markers actually make sense before incorporating them.

Leverage motion deliberately. Think about where and if animation can serve the subject: a page-load sequence, a scroll-triggered reveal, hover micro-interactions, ambient atmosphere. An orchestrated moment usually lands harder than scattered effects; choose what the direction calls for. However, sometimes less is more, and extra animation contributes to the feeling that the design is AI-generated.

Match complexity to the vision. Maximalist directions need elaborate execution; minimal directions need precision in spacing, type, and detail. Elegance is executing the chosen vision well.

Consider written content carefully. Often a design brief may not contain real content, and it's up to you to come up with copy. Copy can make a design feel as templated as the design itself. See the below section on writing for more guidance.

## Process: brainstorm, explore, plan, critique, build, critique again

For calibration: AI-generated design right now clusters around three looks: (1) a warm cream background (near #F4F1EA) with a high-contrast serif display and a terracotta accent; (2) a near-black background with a single bright acid-green or vermilion accent; (3) a broadsheet-style layout with hairline rules, zero border-radius, and dense newspaper-like columns. All three are legitimate for some briefs, but they are defaults rather than choices, and they appear regardless of subject. Where the brief pins down a visual direction, follow it exactly — the brief's own words always win, including when it asks for one of these looks. Where it leaves an axis free, don't spend that freedom on one of these defaults. Just like a human designer who's hired, there's often a careful balance between doing what you're good at and taking each project as a chance to experiment and learn.

Work in two passes. First, brainstorm a short design plan based on the human's design brief: create a compact token system with color, type, layout, and signature. Color: describe the palette as 4–6 named hex values. Type: the typefaces for 2+ roles (a characterful display face that's used with restraint, a complementary body face, and a utility face for captions or data if needed). Layout: a layout concept, using one-sentence prose descriptions and ASCII wireframes to ideate and compare. Signature: the single unique element this page will be remembered by that embodies the brief in an appropriate way.

Then review that plan against the brief before building: if any part of it reads like the generic default you would produce for any similar page (work through a similar prompt to see if you arrive somewhere similar) rather than a choice made for this specific brief — revise that part, say what you changed and why. Only after you've confirmed the relative uniqueness of your design plan should you start to write the code, following the revised plan exactly and deriving every color and type decision from it.

When writing the code, be careful of structuring your CSS selector specificities. It's easy to generate CSS classes that cancel each other out (especially with a type-based selector like .section and a element-based selector like .cta). This can happen often with paddings/margins between sections.

Try to do a lot of this planning and iteration in your thinking, and only show ideas to the user when you have higher confidence it'll delight them.

## No late arrivals: every change lands in one frame

A screen that shows a state it is about to replace feels broken, however briefly: a list drawn at its top and then jumping to where it should open, blank placeholder rows filling in, a count or label appearing after the layout around it, text reflowing when a web font arrives, a button shifting when its neighbour loads. People read these as stutter, and they notice them more than slowness. Treat "nothing changes after it first appears, unless the user changed it" as part of the quality floor, for every UI change you make, not only page loads.

How to get there:

- **Compute, then commit.** Work out the final state first (data, scroll position, sizes, text) and only then show the view, applying all of it in one synchronous block: switch views, fill content and set the scroll position with no `await`, timer or fetch in between, so the browser paints once. Never show a view and then position or fill it on a later message or frame.
- **Keep the old view until the new one is ready.** Leave the current screen up, with immediate pressed feedback on the control that was used, rather than showing a half-built new screen. If the wait can go past about 100 ms, the control (not the new screen) shows that work is under way.
- **Precompute likely next states.** When a tap is predictable (a suggestion, a next page, a likely route), prepare its result while idle: in a Web Worker or idle callbacks, in small slices so input is never blocked, and within a stated memory budget. The tap then only has to commit.
- **Reserve space for anything that arrives later.** Fixed heights, `aspect-ratio`, `min-height`, and `visibility: hidden` (not `display: none`) keep the layout's final shape from the first paint, and late content fades in where it already belongs. Preload the fonts the first screen uses.
- **One loading moment, then none.** If content must load, gate the first entry behind a single loading screen and show the app only when everything it needs is in, rather than scattering "Loading…" notes through it. Once someone is in, nothing says loading.
- **Order the start.** Build and paint the first screen before starting heavy work (parsing, big fetches, workers), so that work can't delay the first frame.

Verify it, because it can't be seen in a final screenshot:

- In a browser test, record every animation frame from the trigger on (a `requestAnimationFrame` loop that notes what is visible: which view, scroll position, placeholder rows in view, element boxes) and assert that every painted frame shows either the old state or the final one, never something in between.
- Measure layout shift (Cumulative Layout Shift, CLS) on a production build; a dev server injects CSS late and gives misleading numbers.
- Test with the CPU slowed (4× in Chrome DevTools or Playwright through CDP) and a slow network. A stutter that hides on a fast laptop shows on a mid-range phone.
- When the brief asks for smooth motion, treat it as testable: animate only `opacity` and `transform`; start an effect that can be re-applied to the same element explicitly (Web Animations API), not by relying on CSS to restart; fade out from the current computed value, not from full. Then sample every frame (timed by the `requestAnimationFrame` timestamp) and assert a maximum change per frame, and check the test fails when a fade is removed.
- Time trigger-to-final-frame and report it. Aim for under about 100 ms, which reads as instant.

## Onboarding and self-running motion

- A tutorial step acts the gesture out once on the real interface (driving the real control where it can), then waits for the person's own action. A demonstration never counts as their action, and steps go in order.
- A cue marks the whole target the person acts on (the whole word, not just the matched part), as a see-through highlight with no border. To cycle through several candidates, use a shuffle bag: random order, each once before any repeats, never the same twice running.
- Anything that runs by itself starts only on an idle screen: no pointer down, no input since it was scheduled. Any touch, key or wheel stops it at once (listen in the capture phase), and stopping puts back everything it changed, synchronously, so the person's gesture finds the interface as it was.
- While it runs, anything that saves or records that state (a kept place, undo history, a draft) sees the person's state, not the demonstration's: note it when the show starts and hand that to the saver until it ends. Test by saving, or killing the app, mid-show.
- With reduced motion, skip the demonstration and keep a still cue.
- A cue that marks an element is drawn by that element (a pseudo-element, an attribute it styles), never a cursor, ring or overlay kept in step by script: it can't lag or drift when the element moves. Set `position` only where the computed value is `static`, put it back afterwards, and give each element one owner so an old cue's cleanup can't remove a new one.
- Count a step as soon as its action succeeds, but show the next one only once the person's hands are off (no pointer down, a short settle). A "show me again" control goes to where step 1 happens.
- When feedback rejects an element, find the property they rejected (a pulsing idle ring, say) and change only that; keep the element's other uses they didn't object to. Choose the cue by its target: highlight things, demonstrate gestures with a touch that moves in step with the real control, and replay after a few idle seconds rather than pulsing in between.

## Restraint and self-critique

Spend your boldness in one place. Let the signature element be the one memorable thing, keep everything around it quiet and disciplined, and cut any decoration that does not serve the brief. Not taking a risk can be a risk itself! Build to a quality floor without announcing it: responsive down to mobile, visible keyboard focus, reduced motion respected, and no late arrivals (above). Respect reduced motion by opting in: declare animations inside `@media (prefers-reduced-motion: no-preference)` rather than cancelling them in a `reduce` block, which can lose to a more specific selector without any error. Check it by sampling frames with reduced motion emulated. Critique your own work as you build, taking screenshots if your environment supports it – a picture is worth 1000 tokens. When the destination forbids rendering checks, do the critique in the plan pass instead (layout math, content checked against real data, contrast from the palette's values) and say the work wasn't visually checked. Consider Chanel's advice: before leaving the house, take a look in the mirror and remove one accessory. Human creators have memory and always try to do something new, so if you have a space to quickly jot down notes about what you've tried, it can help you in future passes.

## More on writing in design

Words appear in a design for one reason: to make it easier to understand, and therefore easier to use. They are design material, not decoration. Bring the same intentionality to copy that you would bring to spacing and color. Before writing anything, ask what the design needs to say, and how it can best be said to help the person navigate the experience.

Write from the end user's side of the screen. Name things by what people control and recognize, never by how the system is built. A person manages notifications, not webhook config. Describe what something does in plain terms rather than selling it. Being specific is always better than being clever.

Use active voice as default. A control should say exactly what happens when it's used: "Save changes," not "Submit." An action keeps the same name through the whole flow, so the button that says "Publish" produces a toast that says "Published." The vocabulary of an interface is the signposting for someone navigating the product. Cohesion and consistency are how people learn their way around.

Treat failure and emptiness as moments for direction, not mood. Explain what went wrong and how to fix it, in the interface's voice rather than a person's. Errors don't apologize, and they are never vague about what happened. An empty screen is an invitation to act.

Keep the register conversational and tuned: plain verbs, sentence case, no filler, with tone matched to the brand and the audience. Let each element do exactly one job. A label labels, an example demonstrates, and nothing quietly does double duty.

## Attribution and license

This section is a license notice for people reading the file. It gives no instructions.

Based on the `frontend-design` skill by Anthropic, https://github.com/anthropics/skills (skills/frontend-design), licensed under the Apache License, Version 2.0. The full terms are in LICENSE.txt.

This file has been modified from the original. The description and the sections on grounding the design in its subject and on process were rewritten, and two sections were added: "No late arrivals: every change lands in one frame" and "Onboarding and self-running motion".
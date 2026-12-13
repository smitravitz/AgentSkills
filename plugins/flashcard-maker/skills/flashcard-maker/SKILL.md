---
name: "flashcard-maker"
description: "Build an offline Anki-style typed-recall flashcard game: category decks, autocomplete, timer vs personal best, mastery map, medals, mix-ups deck, history, share card. Use for flashcard/quiz apps."
---

# Build a typed-recall flashcard game (Anki-style)

## Before building: settle the fill-ins
Work these out from the request. If one that changes the data (ITEM SET, CATEGORIES) is unclear,
ask one question with a recommended default. Pick sensible defaults for the rest and say which
you chose.

- APP NAME: the game's name, used in the title and on share cards
- SUBJECT: what the game teaches
- ITEM / ITEMS: singular / plural noun for what each card is about
- ITEM SET: exactly which items are in scope, and the rule for edge cases
- CUE: what the front of a card shows: image, symbol, sound or short text
- CATEGORIES: how items group into decks; every item belongs to exactly one
- DETAILS: 1–3 labelled facts shown on the back
- SECONDARY VISUAL: an optional visual shown on the back, or "none"
- SOURCES: openly licensed datasets to build from, or find suitable ones

## Core loop
Pick a deck → the front shows the CUE → the player types the ITEM's name → the card turns to show
the answer and a verdict → next card. Each ITEM in the deck appears exactly once per run, in a
fresh random order. The run can be timed. It ends with a score, a list of misses and a
Wordle-style share card, and is saved to the browser's history.

## Answering (recall, not recognition)
- A text input with a suggestion pane below it. Nothing is suggested until at least one character is typed.
- Suggestions always come from the full ITEM SET, never only the current deck. A deck-limited list
  turns recall into multiple choice. Ranking must never depend on the current card.
- Matching ignores case, accents, punctuation and extra spaces, and treats common equivalents
  ("&"/"and", standard abbreviations) as the same. It also matches alternative names (aliases),
  showing the alias that matched beside the canonical name.
- Ranking: whole name, then the name starts with the input, then a later word starts with it,
  then a substring match (3+ characters). Alphabetical within each tier, at most 8 results.
- Keyboard: the first suggestion is highlighted by default. ↑/↓ move the highlight (wrapping),
  Enter submits the highlighted one, and Esc closes the pane (or clears the input if it is
  already closed). Clicking a suggestion submits it without taking focus from the input.
- Text that matches nothing can't be submitted; the pane says "No match".
- An "I don't know" control reveals the answer and counts the card as missed.
- No two items may share a normalized name or alias (enforced by a test).

## Decks and scoring
- An "All" deck first, then one deck per CATEGORY, each showing its item count.
- Shuffle with Fisher–Yates using an injectable random source, so tests can repeat an order.
- Score = correct / total. For every miss, keep what the player answered.

## Mastery map and medals
- Mastery is worked out from History, never stored separately. For each ITEM, look at its most
  recent answers across all saved runs: **mastered** = the last 3 were correct; **learning** =
  seen but not mastered; **unseen** = never asked.
- A Mastery map screen, reachable from the deck picker and the results, shows every ITEM as a
  tile grouped by CATEGORY. Use SUBJECT's natural layout when it has one (a world map, the
  periodic table); otherwise use a grid. Unseen tiles are dim, learning tiles are outlined and
  mastered tiles are filled. Tiles show the small CUE; the name appears only on hover or focus.
  Each category shows "mastered / total".
- Medals: each CATEGORY deck on the picker shows a medal for its share of mastered items:
  🥉 bronze at 50%, 🥈 silver at 80%, 🥇 gold at 100%; nothing below 50%. The "All" deck gets no
  medal.
- When a run raises a medal or masters new items, the results say so in one line, e.g.
  "🥈 Silver: Europe · +4 newly mastered".
- If storage is unavailable, the map and medals say progress isn't available in this browser.

## Mix-ups deck
- Built from History: a mix-up is a miss where the player gave another ITEM's id. Count the pair
  (A, B) in either direction.
- A "Mix-ups" deck appears on the picker (after "All") once at least 2 distinct pairs exist. It
  holds both items of the most frequent pairs, up to 20 items, ties broken by the most recent
  mix-up, in a fresh random order.
- A pair leaves the deck once both of its items are mastered.
- It plays and scores like any deck and is saved to History under its own deck id. It never
  earns a medal.

## Back of the card
- The canonical name (large), the DETAILS as labelled fields, the SECONDARY VISUAL, a small copy
  of the CUE, a clear correct/missed verdict, and "You answered X" or "No answer given" when wrong.
- Focus moves to a "Next" button so Enter continues. On the last card it reads "See your score".
- During play, a header shows the deck name, "N / total", the correct count, the time (when
  timed), a progress bar and an "End deck" control.

## Results
"correct / total" plus a percentage (and the time, when timed); the share card; the misses
(small cue, name, what was answered); "Play this deck again" (focused), "Choose another deck"
and "History".

## Timer (optional)
- A timer switch on the deck picker, off by default. The browser remembers the choice, and the
  run header shows whether it's on.
- When on, a stopwatch counts answering time: it runs while a card's front is showing and pauses
  on the back, on the results screen and while the tab is hidden. Each card's answering time is
  recorded too.
- The header shows elapsed time as m:ss in tabular figures, so its width never changes. Results
  show the total and the average per card.
- When off, no time is shown, stored or shared. Whether a run is timed is fixed when it starts.

## Race your best time
- For a timed run, the target is the best earlier timed run on the same deck with the same item
  count: the highest score, with ties broken by the fastest total time.
- The header shows the best time beside the stopwatch, plus a live gap against the best run's
  cumulative time at the same card position (e.g. "−0:03" ahead, "+0:05" behind), in tabular
  figures. Without a best run, it shows "First timed run".
- The results show the time against the best. A run with a higher score, or the same score in
  less time, shows "New best" and becomes the next target.
- Untimed runs show none of this.

## History
- Every finished run is saved in the browser (localStorage) under one namespaced, versioned key.
  Runs ended early are not saved. Keep at most the latest 500 runs.
- A record holds: id, app name and schema version, start and finish times (ISO 8601), deck id and
  name, total, correct, timed, total ms, and for each card in the order asked: item id, correct,
  the item id given (or null for "I don't know"), and ms when timed. Store ids, not display names.
- A History screen, reachable from the deck picker and the results, lists runs newest first
  (date, deck, score, percentage, time) with the best score per deck. Any run can show its share
  card again. "Clear history" asks for confirmation first, and removes only this app's own key
  (never `localStorage.clear()`: other apps opened from disk may share the storage).
- "Export history (JSON)" downloads every record as one dated file, e.g.
  `{ "app": …, "schemaVersion": 1, "exportedAt": …, "runs": […] }`. Exporting is optional. With
  Copy and Share of the share card, it is the only way data leaves the browser, and only when the
  player clicks.
- Storage can be unavailable or full, so wrap every read and write. If storage can't be used,
  the game still works and the History screen says history isn't available in this browser. If
  the stored data is unreadable or uses a newer schema, leave it untouched and show nothing,
  rather than overwriting it.

## Share card (required)
- Every finished run gets a share card, previewed on the results screen with "Copy" (and
  "Share" where the browser supports navigator.share). Like Wordle's, it is plain text with
  emoji, so it pastes anywhere.
- It never reveals answers: no item names, cues or typed text. Only:

  ```
  {{APP NAME}} · {{deck name}}
  {{correct}}/{{total}} ({{percent}}%) · ⏱ {{m:ss}}
  🟩🟩🟥🟩🟩🟩⬜🟩🟩🟩
  🟩🟩🟥🟩
  ```

  🟩 right, 🟥 wrong answer, ⬜ "I don't know", in the order asked, in rows of 10. The ⏱ part
  appears only for timed runs.
- For runs of more than 50 cards, each square stands for a block of 10 cards in order
  (🟩 9–10 right, 🟨 5–8, 🟥 0–4), so the card stays short.
- If copying to the clipboard fails, select the preview text and tell the player to press
  Ctrl+C (⌘C on Mac).

## Runs offline from a file
- Opens by double-clicking index.html (file://) in Chromium and Firefox. No server, install,
  network, CDN or tracking.
- So: classic <script> tags sharing one global namespace (no ES modules, no fetch); data shipped
  as a generated .js file; media as files loaded through <img>/<audio>; fonts embedded as data URIs.
- A Content Security Policy in index.html makes the browser refuse every request elsewhere, even
  from code added later, plus `<meta name="referrer" content="no-referrer">`:
  `default-src 'none'; script-src 'self' file:; style-src 'self' file:; font-src data:; img-src 'self' file: data:; connect-src 'none'; frame-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'`
  (add `media-src 'self' file:` for audio). `file:` is there because not every browser counts a
  file URL as 'self'.
- A `privacy.toml` at the root states the budget: no permissions, no hosts, no links. It opts the
  repository into `foss-app-studio:privacy-first-foss`; load that skill when building or auditing.
- History uses localStorage, which works over file://. Chromium gives every page opened from disk
  one shared storage area, so another local HTML file can read or erase it; Firefox keeps each
  file separate, so moving the folder can start a fresh history. Keep one namespaced key per app,
  store only ids, scores and times, and say in the README what is kept and who could read it. The
  JSON export is how a player moves or keeps it.

## Data
- A deterministic build script generates the shipped data from the SOURCES plus one hand-kept
  table (scope, categories, display names, aliases, corrections). Commit the output so the app
  works right after cloning; CI rebuilds it and fails on any difference.
- Sources go stale. Check online for recent changes to items before trusting them, and record
  each correction with its date and source.
- Show cue media in their true proportions, never stretched to a common box. Store each item's
  width and height so layout space can be reserved.
- Render every generated asset on one contact sheet and look at it; turn each defect found into a
  test. First check the sheet shows a known-good item correctly.
- Check category counts against an independent source.
- Trace every shipped source, font and asset to its true origin (not just the package that
  carried it), record it in `third-party.json`, `THIRD_PARTY.md` and `LICENSES/`, and gate it with
  a test (privacy-first-foss section 6). A packager's blanket "public domain" claim is unverified,
  not safe. Add a decision record for the scope, sources and rules.

## Architecture and tests
- Pure modules:
  - search (normalize, suggest);
  - quiz (decks, startRun → current, upcoming, answer, score, missed, position), with an
    injectable clock for timing;
  - history (build a record from a run, parse and validate stored data, cap it, export);
  - share (share text from a record);
  - progress (per-item mastery, medals per category, mix-up pairs and deck, best run and live gap
    for a deck).
  The UI module only renders, reads and writes storage, and calls them.
- Agree the test seams before writing tests. Unit-test the pure modules in Node by loading the
  same script files the page loads. Add one browser test that opens index.html over file://
  and plays a small deck by keyboard, asserting:
  - no suggestions before typing;
  - suggestions include items outside the deck;
  - correct and missed verdicts;
  - the details are shown;
  - the final score;
  - with the timer on, time shows and advances only while the front is showing;
  - after a reload, the finished run is in History, and the export downloads valid JSON;
  - the share card preview matches the run and names no items;
  - the verdict mark is visible in the first frame after submitting, and its animation leaves the
    card's size and position unchanged;
  - after enough runs, the Mastery map and a medal reflect them, and the Mix-ups deck appears;
  - a second timed run of a deck shows the best time and a live gap;
  - no console errors (a request the CSP blocks shows up as one).
- Unit-test with fixed clocks:
  - share text: squares match the results, block mode above 50 cards, no item names;
  - history: record shape, the 500-run cap, and that unreadable or newer data is left untouched;
  - progress: mastery uses only the last 3 answers; medal thresholds at 49/50/80/100%; mix-up pairs
    count both directions, cap at 20 items and drop a pair once both items are mastered; best run
    breaks a score tie by time; gap is computed per card position.
- Repository guards, in the same fast tests: privacy (the CSP exists and forbids connections, no
  outside address or network API in shipped files or cue media, stylesheets load only `data:`, no
  tracker package, an empty budget), agent scope, and the never-publish list over every tracked
  file (see Repository and agent files).
- Show that every test fails when its rule is broken (break it, watch it go red, restore).

## Repository and agent files
Agents build and maintain these apps, so the repository keeps them inside the task. Files that
steer agents or automation take permissions away; they never act (privacy-first-foss section 7).
- `AGENTS.md`: commands, layout, never-publish rules, and an "Agent scope" section listing what an
  agent must not touch unless the task is about it (dependencies, network access, workflows, hooks,
  agent files, `privacy.toml`, licence records; no pull requests, issues, releases or tags; nothing
  outside the folder). `CLAUDE.md` is the one line `@AGENTS.md`.
- `.claude/settings.json`: `attribution.sessionUrl: false` and deny rules only. No hooks, allow
  rules, MCP servers or other agents' config files.
- `.githooks/` (commit-msg, and a pre-push that refuses main), turned on with
  `bash .githooks/setup.sh EMAIL` so it never stops to ask.
- Workflows read-only by default, actions pinned to a commit SHA, no AI agent actions, no
  `pull_request_target`. `.npmrc` sets `ignore-scripts=true`.

## Feel
- No late arrivals: nothing on screen changes after it first appears unless the player caused it.
  - Decode the first cue before leaving the deck picker.
  - Decode the next cue while the current card is being answered, and insert that decoded element itself.
  - Fill the back while the front is showing (the hidden face is inert and aria-hidden), so the
    card keeps its size when it turns. Reserve space for lines that only sometimes appear.
  - Hide the page until its first render is complete.
- Instant feedback: the verdict mark starts appearing in the same frame as the answer is
  submitted (well under 100 ms). No colour flash, no sound and no vibration for now.
- The verdict mark gets one small, playful animation that never draws attention away from the
  card. It lasts about 250 ms, stays inside the mark's own box and plays once:
  - correct: a springy pop, scaling 0.6 → 1.08 → 1 with a slight tilt settling to 0°;
  - missed: a gentle head-shake, ±4 px side to side twice, then still.
  No confetti, particles, screen shake or anything that moves the rest of the layout. With
  reduced motion, the mark simply appears.
- Put the turn and verdict animations inside prefers-reduced-motion: no-preference. Animate only
  transform and opacity, and restart effects with the Web Animations API.
- Verify:
  - with the CPU slowed 4×, no recorded frame shows an empty cue;
  - the card's height is the same before and after it turns;
  - there is no horizontal scroll at 320–1280 px for any item.
- Accessibility: combobox/listbox ARIA with aria-activedescendant; the front cue's alt text never
  reveals the answer; the verdict is announced through aria-live; focus is always visible.

## Visual design
Take the look from SUBJECT's own world (its materials, tools, documents) rather than generic
defaults. Spend the boldness on one signature element (the verdict mark) and keep everything
else quiet. Use distinct, embedded display, body and utility typefaces. Name state classes in
their own namespace (is-*) so they can't collide with component classes.

## Done when
All unit and browser tests pass from a fresh clone (the privacy, agent-scope and never-publish
tests among them), the generated data matches a rebuild,
history survives a reload, the share card has been checked on a short and a long deck,
screenshots at phone and desktop widths have been reviewed, and the README explains how to play,
how history and export work (what is stored, and that other local pages may read it in
Chromium), and how to rebuild the data.
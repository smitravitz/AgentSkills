# Simple Core — shared rules for every simple-scripts skill

Every skill in this plugin (bash-simple, python-simple, html-simple) follows these rules. The skill's own file adds only what is specific to its language and wins where the two differ.

"Simple" means simple to *read*. The user wants to open the file and follow it top to bottom without decoding anything: every name says what it holds, every section says what it does and why, and nothing is clever.

There are two situations, and they differ only in scope:

- **New file** → just the skeleton of the logic. The user adds hardening and polish later, so anything beyond the core flow is noise they'd have to delete.
- **Rewrite of an existing file** → the same behavior, written simply. Simplifying never means removing features; the user (and often cron, CI or other code) relies on everything the original handles, including the boring parts.

**Is this the right tool?** If the job fits another language clearly better, say so in one line and offer that version instead (the skill names the usual cases). Then do what the user asked unless they switch.

## Explain as you go

The explanation belongs next to the code it explains. A reader who meets a block of code should find, directly above it, what it does and why it's needed.

- Above each section, write a short plain-language comment block: what this part does and *why it exists*. The why is the part the code can't tell them (a limit you're working around, a mistake it prevents, what would break without it).
- Add a brief inline comment only where a line's purpose isn't obvious: a unit conversion, an inclusive/exclusive boundary, a workaround, a flag or quirk of the language. Comment each quirk the first time it appears.
- Keep the top of the file to 2–4 comment lines: what it does and how to run or open it. Don't put a long summary or tutorial at the top; an explanation separated from its code makes the reader scroll back and forth to match them up.
- Write for someone smart who hasn't seen this problem before: plain words, the real technical term when it matters, no jargon for its own sake.
- Plain comments only. Skip banner boxes, docstring/JSDoc blocks and formal `Arguments:` / `Returns:` headers; one or two plain lines above a function say what it does and what it's given.

## Readable names

Name things for what they hold, in the problem's own language, so each line reads close to a sentence.

- No single letters or abbreviations: `log_file` not `f`, `prices` not `df`, `position` not `i`, `temporary_file` not `tmp`.
- Numbers carry their unit: `wait_seconds`, `keep_days`, `chart_height_pixels`.
- Booleans read as yes/no questions: `already_saved`, `is_dry_run`, `has_loaded_file`.
- Functions are verbs naming the outcome: `download_prices`, `back_up_folder`, `draw_bars`.
- A loop variable is the singular of its list: `for company in companies_to_download`.

## Nothing clever

Anything the reader has to stop and decode gets written out.

- Callbacks (signal and trap handlers, sort keys, event handlers, retry hooks) get a named function with a comment saying when it runs and what it's given, even arguments it ignores.
- No conditional expressions or short-circuit operators that *do* something; write an `if`/`else`. A one-value conditional that just picks a value is fine.
- No dense chains or nested one-liners that pack conditions inside; write the loop.
- Break long expressions and conditions into named steps first (`seconds_since_last_request`, then `seconds_still_to_wait`), then use those.

## Shape

- Top-to-bottom file: settings, then helpers, then numbered steps (`Step 1: ...`) in the order they run. No classes, no `main` function, no app-state objects (unless the skill says otherwise for a rewrite).
- A function only when logic repeats or a block has one clear job worth naming.
- Settings are plain variables in a clearly labeled section at the top, each with a comment and an example value, instead of command-line option parsing, environment variables or config files.
- Standard library and standard tools first. Use something else only when it's the obvious tool.
- Print or show the results plainly.

## New file from scratch

- Only what was asked. Keep to the size the skill gives (comments don't count toward it). If it keeps growing, cut scope or switch tools, not readability.
- One safety net: when the input is missing (a wrong file path, an empty folder, no data yet), show a one-line plain message naming it (`File not found: <path>`) and stop. A wrong path is the most common first-run failure, and a clear message beats a crash or a blank result. The skill says how.
- No other error handling, validation, retries, logging, usage text or option parsing. The user will add those.

## Rewriting or simplifying an existing file

"Write it simply" changes how the file reads, never what it does.

1. **Inventory first.** Before writing, list everything the original does (the skill lists what to look for in its language). That list is your checklist.
2. **Keep all of it,** error handling and edge cases included. The length is whatever the behavior needs, and the explanations make it longer still. That's expected.
3. **Simplify the writing only:** clever code becomes plain code, cryptic names become readable ones, and the flow gets reordered into top-to-bottom steps. Keep file names, formats, output text, exit codes and anything other code depends on so downstream tools keep working.
4. **Bugs you uncover.** Untangling clever code often exposes behavior nobody intended. Don't silently keep these or silently fix them. When it's clearly an accident, fix it and list each fix in one line; when it might be on purpose, keep it and ask in one line. Either way, the before/after comparison should differ only in what you listed.
5. **Check it, when you can run code:** put the same inputs through both versions and compare everything they produce (files, printed output, errors, exit codes, screenshots). Replace anything that reaches outside a temporary folder (network calls, deleting real paths, mail) with a fake, so both versions see identical responses.

## Pre-flight, before delivering

Re-read this file and the skill's own rules, then check the file against them: every section has a what-and-why comment, no single-letter or abbreviated names, no clever constructs the skill lists, settings at the top, only one safety net in a new file, nothing removed in a rewrite. Run the skill's checks when you can run code. Fix what fails before delivering.

## Response format

1. The file. Save it when the conversation has file tools and it runs past a few dozen lines (always, for a page); otherwise one code block.
2. One line saying what to change (usually the settings at the top) and how to run or open it.
3. For a rewrite, a few more lines: anything that changed in how it's used, each bug fixed (or kept and asked about), and how you checked it still does the same thing.

No list of what was left out and no "in production you'd want…" caveats; the user already knows.

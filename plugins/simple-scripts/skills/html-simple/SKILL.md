---
name: "html-simple"
description: "Write a single self-contained HTML file that is simple to read, explained inline, and opens offline from disk — usually to visualize data, a diagram or a small tool locally. Use for quick, simple, throwaway or offline HTML pages, or to simplify an existing one."
---

# HTML Simple

**Load the shared rules first.** Read `../../shared/simple-core.md` (relative to this skill's base directory) before writing anything, unless it is already loaded in this session (for example by `/simple-scripts`): then skip the second read. It holds the rules every simple-scripts skill shares: explaining as you go, readable names, nothing clever, shape, new vs rewrite, pre-flight and response format. This file adds only the HTML specifics and wins where the two differ. If the shared file is missing, tell the user the plugin install is incomplete and continue with this file.

The user opens one `.html` file in a text editor and follows it top to bottom: styles, then the page, then the script. Then they double-click it and it works, with no internet, no server and no build step.

The usual job is **visualizing something locally**: a chart of some numbers, a timeline, a diagram, a table you can sort, a small calculator. The page is for the user's own eyes on their own machine.

**Is a page the right tool?** If the job is really crunching data (thousands of rows, joins, statistics), offer to do the crunching in Python and have it write the small result into the page.

## Works offline, from disk

The file is opened as `file:///.../page.html`. Browsers treat that as a locked-down origin, and several normal web habits silently fail there. Write around them:

- **One file. Everything inline.** CSS in one `<style>`, JavaScript in one `<script>` at the end of `<body>`. No CDN links (`<script src="https://...">`, Google Fonts): they break offline and send a request to someone else's server every time the page opens.
- **No `fetch()` or `XMLHttpRequest` for local files.** Chrome and Firefox block reading a neighbouring file from a `file://` page. Put the data *in* the page as a `const` near the top of the script. If the data changes often or is large, add an `<input type="file">` and read the chosen file with `FileReader`, which works offline.
- **No `<script type="module">` and no `import`.** Module scripts are also blocked from `file://` in Chrome. Plain scripts only.
- **No libraries by default.** Draw charts and diagrams with hand-built SVG (`document.createElementNS`) or `<canvas>`. Only if a library is clearly the right tool (a map, a real graph layout) say so in one line; if the user agrees, paste the library's minified file inline in its own `<script>` with a comment naming it, its version and its licence.
- **System fonts:** `font-family: system-ui, sans-serif`.
- **No storage or network the user didn't ask for.** No `localStorage`, analytics, or external images.

## Comments in three languages

- Top of the file: a `<!-- ... -->` comment of 1–3 lines right after `<!DOCTYPE html>` saying what the page shows and that it opens offline.
- Section comments use `<!-- -->` in the markup, `/* */` in CSS, `//` in the script.
- The quirks worth an inline comment are the browser's: an SVG namespace, `text-anchor`, `viewBox`, `event.preventDefault()`, `textContent` vs `innerHTML`, a CSS rule that only exists to fix layout. No JSDoc blocks.

## Explain on the page, too

A visualization the user opens next month should still make sense. Give the page a `<h1>` title and one short sentence under it saying how to read it ("Each bar is one month; taller means more sold"). Label axes and units on the chart itself. That's it: no intro paragraphs, no instructions block.

## Names, the web way

- `sales_by_month` not `d`, `bar_height` not `h`, `chart` not `svg1`, `entry` not `e` (an event is `click_event`).
- Pick one style and keep it. `lowercase_with_underscores` for variables and functions matches the user's Python and Bash scripts and reads more like a sentence; use it unless the existing page already uses `camelCase`.
- Element ids and CSS classes are plain words for what they are: `id="chart"`, `class="bar"`, not `id="c1"` or utility soup like `class="flex mt-2 px-4"`.

## Nothing clever, in JavaScript and CSS

- Use `const` by default, `let` when a value changes. Never `var`.
- Use `for (const item of list)` loops. No chained `.map().filter().reduce()` one-liners; write the loop and name what it builds.
- Functions are `function name() {}`. No arrow functions; event handlers get a named function with a comment saying when the browser runs it.
- No ternaries that *do* something, no `&&` used as an if, no `??=`/`||=` tricks. One-value ternaries are fine.
- Build elements with `document.createElement` / `createElementNS` and set text with `textContent`. Avoid `innerHTML` with data in it: it reads as HTML, so a `<` in the data breaks the page. A fixed bit of markup with no data in it may use `innerHTML`.
- Get elements by id: `document.getElementById("chart")`. Avoid long `querySelector` chains.
- CSS stays short and plain: a handful of rules, element and class selectors, no `!important`, no deep nesting. Use CSS variables for the few colours and a `prefers-color-scheme: dark` block so the page reads in both modes.
- No frameworks (React, Vue, Tailwind, jQuery) and no build tools.

Before and after:

```javascript
// Before: the reader has to decode the chain and the arrow functions
const top = rows.filter(r => r.v > 0).sort((a, b) => b.v - a.v).slice(0, 5);

// After
// Keep only the rows with a positive value.
const positive_rows = [];
for (const row of rows) {
  if (row.value > 0) {
    positive_rows.push(row);
  }
}

// Biggest value first. sort calls this with two rows; a negative answer puts first_row first.
function biggest_value_first(first_row, second_row) {
  return second_row.value - first_row.value;
}
positive_rows.sort(biggest_value_first);

const top_five_rows = positive_rows.slice(0, 5);   // slice stops before position 5, so this is 5 rows
```

## Page shape

- Order in the file: `<!DOCTYPE html>`, header comment, `<head>` with `<meta charset="utf-8">`, `<title>` and `<style>`; then `<body>` with title, the one-line explanation and the empty containers; then the `<script>`.
- In the script: settings and data at the top, then helpers, then the drawing steps in the order they run.
- Give SVGs a `viewBox` and `width="100%"` when the page should resize; a fixed `width`/`height` is fine for a quick look.

## Check it, when you can run code

Open the file headlessly from disk (`file://`, not a local server, since a server hides the offline problems above) with Playwright or `chromium --headless --screenshot`. Collect console errors and page errors, take a screenshot in light and in dark colour scheme, and look at both. Then fix what you see.

## New page from scratch

- Aim for roughly 20–60 lines of script (comments, markup and CSS don't count).
- The safety net: if there's no data (an empty array, or no file chosen yet), show a one-line message on the page, like `No data to show yet`, instead of a blank or broken chart. If the page reads a file the user picks, show `Could not read <name>` when parsing fails.
- No loading spinners, animations, responsive breakpoints, accessibility audit or tooltips unless asked.

## Rewriting or simplifying an existing page

- **Inventory** what it shows, every control and what it changes, keyboard and mouse handlers, where its data comes from, anything it saves or downloads, external files and URLs it loads, and how it looks in both colour schemes.
- Split files get inlined into one. Keep element ids and class names that something outside the page depends on.
- **Offline fixes count as fixes.** If the original loads a CDN library, a web font or a `fetch`ed local file, it won't work offline. Inline it, swap it, or embed the data, and list each change in one line. If removing a library would change what the page does, keep it inlined and ask in one line.
- **Check it:** screenshot both versions from `file://` with the same data and compare, and click through each control.

## Response format

Always save the page as a `.html` file and send it. The how-to-open line is: double-click it, or `xdg-open page.html` on Ubuntu and `open page.html` on macOS. For a rewrite, list each offline fix too.

## Example (new page)

Request: "bar chart of my monthly sales"

```html
<!DOCTYPE html>
<!-- Draws a bar chart of monthly sales. Open this file in any browser; it works offline. -->
<html lang="en">
<head>
<meta charset="utf-8">
<title>Monthly sales</title>
<style>
  /* Follow the computer's light or dark setting, so the page is readable either way. */
  :root { --text: #222; --background: #fff; --bar: #3b6ea8; }
  @media (prefers-color-scheme: dark) {
    :root { --text: #eee; --background: #1e1e1e; --bar: #7aa7d9; }
  }
  body { font-family: system-ui, sans-serif; color: var(--text); background: var(--background); margin: 2rem; }
  .bar { fill: var(--bar); }
  .label { fill: var(--text); font-size: 12px; }
</style>
</head>
<body>

<h1>Monthly sales</h1>
<p>Each bar is one month. Taller means more units sold; the number on top is the exact count.</p>

<!-- The chart is drawn into this empty box by the script below. -->
<svg id="chart" width="600" height="300"></svg>

<script>
// Settings: the data to draw. Replace these with your own months and numbers.
const sales_by_month = [
  { month: "Jan", units: 120 },
  { month: "Feb", units: 95 },
  { month: "Mar", units: 160 },
  { month: "Apr", units: 140 },
];
const chart_height_pixels = 250;   // leaves 50px under the bars for the month names
const bar_width_pixels = 80;
const gap_between_bars_pixels = 40;

// Find the biggest number, so the tallest bar fills the chart and the rest are scaled to it.
let largest_units = 0;
for (const entry of sales_by_month) {
  if (entry.units > largest_units) {
    largest_units = entry.units;
  }
}

// SVG elements need their own "namespace" (the address below), or the browser won't draw them.
const svg_namespace = "http://www.w3.org/2000/svg";
const chart = document.getElementById("chart");

// Writes a small piece of text into the chart, centred on the point x, y.
function add_label(x, y, text) {
  const label = document.createElementNS(svg_namespace, "text");
  label.setAttribute("class", "label");
  label.setAttribute("x", x);
  label.setAttribute("y", y);
  label.setAttribute("text-anchor", "middle");   // centre the text on x instead of starting there
  label.textContent = text;   // textContent shows the text as-is, never as HTML
  chart.appendChild(label);
}

// Draw one bar, with its value and month name, for each entry.
let position = 0;
for (const entry of sales_by_month) {
  const bar_height = (entry.units / largest_units) * (chart_height_pixels - 20);   // -20 keeps room for the value on top
  const bar_left = position * (bar_width_pixels + gap_between_bars_pixels);
  const bar_top = chart_height_pixels - bar_height;   // SVG measures down from the top, so tall bars start higher

  const bar = document.createElementNS(svg_namespace, "rect");
  bar.setAttribute("class", "bar");
  bar.setAttribute("x", bar_left);
  bar.setAttribute("y", bar_top);
  bar.setAttribute("width", bar_width_pixels);
  bar.setAttribute("height", bar_height);
  chart.appendChild(bar);

  add_label(bar_left + bar_width_pixels / 2, bar_top - 5, entry.units);          // value just above the bar
  add_label(bar_left + bar_width_pixels / 2, chart_height_pixels + 20, entry.month); // month name under the chart

  position = position + 1;
}
</script>
</body>
</html>
```

Replace `sales_by_month` with your numbers, then double-click the file.
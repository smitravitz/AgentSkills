# Third-party data, fonts and assets: tracing and enforcing licences

Read this before adding or auditing anything the app ships that the project didn't write: data
files (or data baked into generated code), fonts, icons, images, sounds, emoji, map tiles, word
lists, translations, sample content.

## 1. Inventory what actually ships

List every file the shipped app contains (the web root, the APK/IPA assets, generated files) and
mark each as the project's own or third-party. Generated files count as third-party for every
source that fed them. Build and test tools that never reach the user (test frameworks, oracle
datasets used only in checks) are recorded but don't need a shipping licence.

## 2. Trace each item to its origin

A package's licence covers what the packager made, not what they packaged. An npm or PyPI data
package under MIT or the Unlicense that repackages someone else's dataset passes on that
dataset's terms, not its own. Fontsource, Google Fonts mirrors and icon packs are carriers too.

For each item:
1. Read the carrying package's README, citation and licence file to find where the content came
   from (the publisher, the dataset, the year).
2. Find that origin's own terms page (website terms, data licence, the copyright and permissions
   notice of the publication). Fetch it and quote the operative sentences; don't summarise from
   memory.
3. If the origin itself aggregates other sources (a government portal citing contributors),
   note which sources supply the fields you actually ship, as far as the origin says.
4. Record the date checked. Terms change; the record says when they were true.

If the terms can't be found or read, the item is **unverified**: say so, don't call it safe,
and offer an alternative source or dropping the item.

## 3. Classify the terms

**Allowed** (free for any use, including commercial, modification and redistribution):
- Public-domain dedications and permissive licences: CC0-1.0, Unlicense, MIT, BSD, Apache-2.0,
  MPL-2.0, ISC, zlib.
- CC-BY-4.0: give the credit it asks for. CC-BY-SA-4.0 and ODbL-1.0: allowed, but share-alike
  attaches to the shipped data (or derived database), so say so and keep it in its own file.
- OFL-1.1 for fonts, **only if no Reserved Font Name** is declared, whenever the shipped font is
  modified (subset, converted, renamed). The declaration sits in the copyright lines above the
  licence text ("with Reserved Font Name X"); the licence body always defines the term, so check
  the header only.
- US Government works (not under US copyright, 17 U.S.C. 105): record the agency's own terms,
  which may note protection outside the US or third-party material in the dataset.
- Facts with a publisher's request: names, symbols, measured or consensus values and other bare
  facts aren't copyrightable in many jurisdictions (the US and Canada among them), but use them
  with any credit their publisher asks for, shown where the facts are shown. Write the values out
  in your own structure; copy no text, notes or table layout. Flag any commercial-use condition
  for downstream reusers.

**Blocked** (F-Droid NonFreeAssets, and not free software):
- Any non-commercial (NC), no-derivatives (ND), "personal use", "educational use only" or
  "contact us for commercial use" grant as the only permission for non-fact content.
- No licence at all ("found it online"), scraped pages, and screenshots or images of other
  products.
- Proprietary platform assets: Apple or Google emoji images, SF Symbols, Material Symbols
  fetched from Google's servers (the font files themselves are Apache-2.0 and can be bundled).
- An OFL font with a Reserved Font Name that you ship modified under that name.
- Per-file licensed collections (Wikimedia Commons, Freesound, icon marketplaces) without a
  per-file record: each file has its own licence and credit.

A licence on a publication (a paper under CC BY-NC-ND, say) restricts copying the publication's
text and tables, not the facts reported in it. Use the facts, credit them as asked, and never
copy the text.

## 4. Record it where code can check it

Keep three things in the repo:
- `third-party.json`: the machine-readable record (shape below).
- `THIRD_PARTY.md`: the human version, with each credit written exactly as the manifest has it,
  quoted terms and links.
- `LICENSES/`: the full licence text for every standard licence used.

```json
{
  "shipped": ["index.html", "app/"],
  "projectFiles": ["index.html", "app/ui.js"],
  "allowedLicences": {
    "OFL-1.1": "Fonts, only without a Reserved Font Name",
    "LicenseRef-Facts-With-Acknowledgement": "Facts whose publisher asks for a credit"
  },
  "sources": [
    {
      "id": "example-reference-values",
      "what": "Reference values for each item (mock example)",
      "files": ["app/data.js"],
      "origin": "Example Standards Body, published reference table (full citation: authors, title, journal, year, DOI)",
      "via": { "npm": "example-data-package", "licence": "MIT", "licenceFile": "LICENSES/example-data-package-MIT.txt" },
      "licence": "LicenseRef-Facts-With-Acknowledgement",
      "licenceFile": "LICENSES/...  (standard licences only)",
      "terms": "https://...  (LicenseRef-* only: the terms page)",
      "conditions": "The operative sentences, quoted or closely paraphrased (LicenseRef-* only)",
      "attribution": "Reference values © 2025 Example Standards Body",
      "attributionIn": ["app/data.js", "index.html", "THIRD_PARTY.md"],
      "verified": "YYYY-MM-DD"
    }
  ]
}
```

Generate the credits into build outputs from the manifest, so each is written once. Where terms
ask for a credit to be "prominently visible", show it in the app's UI (an about screen or a
footer), not only in a repository file.

## 5. Enforce it with a test that runs in CI

A record a build checks binds every contributor, human or AI; a skill only guides one. Add a
test that fails when:
- a shipped file is neither in `projectFiles` nor in some source's `files`, or a listed file no
  longer exists;
- a source's licence isn't in `allowedLicences`, or `allowedLicences` gains an NC or ND entry;
- a `LicenseRef-*` source lacks a `terms` URL or quoted `conditions`, or a standard licence lacks
  its `licenceFile`;
- a carrying package's declared licence (its `package.json`, `pyproject` or Gradle metadata) no
  longer matches `via.licence` after an upgrade;
- the build reads a package (imports, resolved font or data paths) that isn't a listed `via`;
- an OFL source's licence header declares a Reserved Font Name;
- a source's `attribution` text is missing from any file in its `attributionIn`;
- `verified` isn't a date.

Show each check can fail: break the rule, see it go red, restore it.

How to build it (a Node example; the same works in any test runner, with no extra
dependencies):
- **Shipped files:** walk each path in `shipped`; every file must be in `projectFiles` or in some
  source's `files`.
- **Licences:** look each source's `licence` up in `allowedLicences`; reject any allow-list key
  matching `/(^|-)(NC|ND)(-|$)/`.
- **Carrying packages:** read `node_modules/<via.npm>/package.json` and compare its `license`
  with `via.licence` (in Python, the installed distribution's metadata; in Gradle, the POM).
- **Build inputs:** scan the build script for imported package names and resolved asset paths
  (for example `'<package>/files/...'`); each package must be some source's `via.npm`.
- **Reserved Font Names:** split each OFL licence file at "This Font Software is licensed under"
  and check only the part above it.
- **Credits:** for each source, read every file in `attributionIn` and require its `attribution`
  text verbatim. Have the build copy the credits into generated files from the manifest, so the
  test and the build share one source.

## 6. Report

One row per source, worst first:

| Source | Ships as | Origin | Terms (quoted, linked, date) | Verdict | Duties |
|---|---|---|---|---|---|

Verdicts: **allowed**, **allowed with conditions** (name them: credit and where, share-alike,
commercial-use contact), **blocked** (and the replacement), **unverified** (and how to verify).
Say that this records published terms and isn't legal advice; for a commercial release or an
ambiguous term, suggest the user get one.

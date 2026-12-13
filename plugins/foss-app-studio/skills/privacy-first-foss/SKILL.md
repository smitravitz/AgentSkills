---
name: "privacy-first-foss"
description: "Privacy-by-design and FOSS hygiene for app code: no data leaves the device unless the user sends it, permissions kept to a per-repo privacy.toml budget, agent and automation files that only take permissions away, nothing F-Droid would flag. Opt-in: use only when invoked, when the repo has a privacy.toml, or when the user's request uses privacy-centric terms (privacy, FOSS, F-Droid, open source, trackers, telemetry, data exfiltration, anti-features, reproducible builds, de-Googled, offline-first, the licences of bundled data, fonts or assets, or what AI agents, hooks and workflows in the repo may do on their own). Not for ordinary permission, dependency or network changes in other apps."
---

# Privacy-first FOSS

People install free-software apps, often from F-Droid, because they trust them to do the one
job they were installed for and nothing else. Honour that: no data leaves the device unless
the user deliberately sends it, the app asks for no permission its core job doesn't need, and
everything it runs on and ships (code, data, fonts, images) is free to share.

The usual way apps lose that trust isn't malice. It's a string of small defaults that each
looked harmless: a template that requests INTERNET, a plugin whose manifest adds VIBRATE, a
font loaded from a CDN, a "helpful" crash reporter, an update check. Together they are a
tracker. Your job is to notice these as they happen, including in code you're about to write.

The repository's own automation is the newest default of this kind: an agent hook, an MCP
server or a workflow with write access runs code nobody asked for, in a scope nobody reviewed.
Section 7 keeps it to restrictions.

This skill is opt-in. Apply it only when one of these holds:

- the user invoked it (`/privacy-first-foss`, or a command that loads it);
- the repository has a `privacy.toml` at its root;
- the user's request uses privacy-centric terms: privacy, FOSS, F-Droid, open source,
  trackers, telemetry, data exfiltration, anti-features, reproducible builds, de-Googled,
  offline-first, or what AI agents, hooks and workflows in the repo may do on their own.

In other apps (closed-source, paid, Play-Store-only) do not apply these rules unprompted, even
when a change touches permissions, SDKs or the network. Once opted in, cover everything the
app's change touches: permissions, dependencies or SDKs, network requests, fonts or CDNs,
analytics, crash reporting, telemetry, update checks, backup, storage, sharing, haptics,
sensors, F-Droid submissions or releases, and the repository's agent files and workflows.

## 1. Find the privacy budget first

Each project states what its app may do in `privacy.toml` at the repository root. Read it
before changing anything; treat it as the spec.

```toml
# What this app may do. Anything not listed is out of bounds.
[android]
permissions = []          # e.g. ["android.permission.CAMERA"]; [] = none at all
[ios]
usage_descriptions = []   # Info.plist NS*UsageDescription keys the app may declare
[network]
hosts = []                # servers the app's own code may contact; [] = fully offline
links = ["docs.example.org"]  # sites it may link to, opened in the user's browser on a tap
```

If there is no such file and the skill was opted into (see above), propose one with the smallest budget the app's purpose allows (a
dictionary, calculator, notes app or offline game needs no permissions and no hosts), explain
each line, and ask the user to confirm it.

A budget grows only with the user's informed yes. When a request needs more, name the
permission or host, what it exposes, and the in-budget alternative you considered, and update
`privacy.toml` in the same change once they agree, so the file stays the truth.

## 2. While writing code

**Nothing leaves the device on its own.** No analytics, telemetry, crash or error reporting,
usage stats, remote config, update checks, A/B tests or remote logging. Each one tells a
server who uses the app, when, and how. If the user wants one anyway, it needs a host in the
budget and must be opt-in and off by default (otherwise F-Droid flags it as Tracking). What the
user does deliberately is different: tapping Share, Export or a link hands data to an app or
site the user chose, and that's fine.

**Ship everything in the package.** Fonts, icons, scripts, styles and data are bundled, never
loaded from a CDN, Google Fonts or a remote image URL. Every remote fetch reveals the user's IP
address, the time and what they're looking at to a third party, and breaks offline use.

**Reach for the permission-free way first.** Most features that seem to need a permission have
a platform path that doesn't (see the table in section 3). Use it, and mention the trade-off if
there is one.

**Free dependencies only.** Check a new dependency's license and what it pulls in. Never add
Google Play Services, Firebase, Crashlytics, Play Core, ML Kit, the Maps SDK, HMS or ad and
analytics SDKs (list in section 5). F-Droid rejects apps that need them. Push notifications
through FCM depend on Play Services, so they're out too.

**Ship only material you may share.** Before bundling data, a font, icons, images or sounds,
trace the licence to where the material really comes from, not the package that carried it, and
record it where a test checks it (section 6).

**Watch what comes with things.** Templates and libraries add permissions and components you
never wrote. Examples: Capacitor's Android template requests INTERNET, `@capacitor/haptics`
adds VIBRATE, and androidx adds its own signature permission. After adding a dependency, look
at what it merges into the manifest, not just its README.

**Keep data on the device.** Use app-private storage: localStorage or IndexedDB in a WebView,
SharedPreferences, UserDefaults, or files in the app's own directory. None of these need a
permission. Don't let the OS copy app data to a vendor cloud by default (see backup in
section 4).

**Do what was asked, no more.** Don't add "while I'm here" features that touch data or the
network. If a request implies a budget change (for example, "sync favourites across devices"),
say so and offer the offline version first ("export and import a file").

**Stay reproducible.** F-Droid can ship your own signed APK only if its build reproduces it
byte for byte. Avoid build timestamps, keep Google's dependency-info block out, and know about
baseline-profile non-determinism (section 4).

## 3. Permission-free substitutions

| Want | Instead of | Use (no permission) |
|---|---|---|
| Haptic tick or click | `Vibrator`, VIBRATE, `@capacitor/haptics` on Android | Android: `View.performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK)` (it also follows the phone's touch-feedback setting). iOS: `UISelectionFeedbackGenerator().selectionChanged()` (iOS haptics never need permission). In a WebView shell this takes a few lines of native plugin code; `navigator.vibrate` only helps in a real browser, because an Android WebView needs VIBRATE for it |
| Share a word or text | uploading it anywhere | Android `ACTION_SEND` chooser, iOS `UIActivityViewController`, Web Share API (`navigator.share`) |
| Export or import a file | READ/WRITE_EXTERNAL_STORAGE, MANAGE_EXTERNAL_STORAGE | Storage Access Framework (`ACTION_CREATE_DOCUMENT` / `ACTION_OPEN_DOCUMENT`), `UIDocumentPickerViewController`, web `<a download>` and `<input type=file>` |
| Keep settings, history, favourites | storage permissions, an account | App-private storage (above) |
| Show a web page | loading remote pages in an in-app WebView, which needs INTERNET | Hand the URL to the user's browser: `ACTION_VIEW`, `target="_blank" rel="noopener noreferrer"`, `SFSafariViewController` |
| A photo | CAMERA, READ_MEDIA_IMAGES | System camera intent (`ACTION_IMAGE_CAPTURE`), Android Photo Picker, `PHPickerViewController` |
| A contact | READ_CONTACTS | `ACTION_PICK` on contacts, `CNContactPickerViewController` |
| Keep the screen on | WAKE_LOCK | `FLAG_KEEP_SCREEN_ON` on the window |
| Region, units, language | location | Device locale and time zone |
| Crash diagnostics | Sentry, Crashlytics, Bugsnag | A local crash log the user can view and choose to share through the share sheet (or a prefilled issue link they open themselves) |

A permission you remove must take its code with it: removing VIBRATE while a plugin still calls
`Vibrator` crashes with a SecurityException.

## 4. Platform notes

Per-platform detail (Android, iOS, web and desktop): how to read the real permission list from a
build, which APIs need which permissions, and reproducible-build pitfalls. Load
`references/platform-notes.md` when a change touches a platform's permissions, manifests,
builds or release packaging.

## 5. What F-Droid flags or rejects

The anti-features F-Droid labels, what gets an app rejected, and the dependency names to look
for (Gradle groups, npm packages). Load `references/f-droid.md` before adding a dependency or
SDK, before an F-Droid submission or release, and during an audit.

## 6. Third-party data, fonts and assets

A package's licence covers what the packager made, not what they packaged: an Unlicense data
package holding a government dataset, or Fontsource carrying a font, passes on the origin's
terms. F-Droid flags non-free assets (NonFreeAssets) whichever package they arrived in. Read
`references/third-party-licences.md` before adding or auditing any of them, and:

1. **Inventory** every shipped file that the project didn't write, generated files included.
2. **Trace** each to its origin and read the origin's own terms page; quote it and date it. If
   the terms can't be found, call the item unverified, never safe.
3. **Classify**: allowed (CC0, Unlicense, permissive, CC BY, share-alike with a note, OFL
   without a Reserved Font Name, US Government works, facts used with any credit their
   publisher asks for), or blocked (NC, ND, personal or educational use only, no licence,
   proprietary platform assets). A licence on a publication covers its text, not the facts it
   reports: use the facts, credit them, copy no text.
4. **Record** it in `third-party.json`, `THIRD_PARTY.md` and `LICENSES/`, with each credit shown
   where its terms ask (in the app's UI when they say "prominently visible").
5. **Enforce** it with a test in CI that fails on an uncovered shipped file, a disallowed
   licence, a carrying package whose licence changed, a build input that isn't listed, an OFL
   Reserved Font Name, or a missing credit. Show each check can fail.

Report a verdict per source with its evidence, and say it records published terms, not legal
advice.

## 7. Agent and automation scope

The rule: **files that steer agents or automation take permissions away; they never act.** An
agent hook, an MCP server or a workflow with write access is part of what the project does, so
it falls under the budget. Load `references/agent-scope.md` when a change touches
`AGENTS.md`, a tool adapter or agent settings folder, MCP server files, `.github/workflows/`, git hooks or
`.npmrc`, and during an audit. It lists the allowed settings, the one-instruction-file rule,
workflow limits, how to protect main, and the agent-scope test.

## 8. Auditing

Audit when asked to review, before a release, before an F-Droid submission, and after adding
dependencies. If the repo has an audit script or CI check (for example
`scripts/audit_privacy.py`), run and extend it rather than redoing the work by hand. If it has
none, suggest adding one as a CI gate: a budget that a build checks holds for every contributor,
human or AI, while a skill only guides one. If the owner has one in another project, ask for it
and adapt its blocklists; otherwise build one to the design in
`references/privacy-audit-script.md` (standard library only, reading `privacy.toml`, one check per
step below, with a test per check).

1. **Budget**: read `privacy.toml`.
2. **Permissions**: the real list (built APK or merged manifest, as in section 4). Without a
   build, take the union of the app manifest and plugin manifests
   (`node_modules/*/android/src/main/AndroidManifest.xml`, Cordova `plugin.xml`) and say the
   androidx additions can't be seen without a build. iOS: Info.plist usage keys and entitlements.
3. **Dependencies**: `package.json`, `build.gradle(.kts)`, `Podfile` or `Package.swift`,
   `pubspec.yaml` and the like, checked against the list in section 5, plus licenses.
4. **Network**: search code and markup for absolute URLs and request APIs (`fetch`,
   `XMLHttpRequest`, `WebSocket`, `EventSource`, `navigator.sendBeacon`, `URLSession`, OkHttp,
   `HttpURLConnection`, and `<link>`, `<script>`, `<img>`, `@import` or `url()` pointing at
   `http(s)://`). Sort each into: a bundled resource, an outbound link the user taps, or an
   automatic request to a host. Automatic requests must be in `network.hosts`.
5. **Data at rest and on the move**: backup settings, logs, clipboard use, exported components,
   WebView debugging in release.
6. **Build**: dependency-info block, debuggable, cleartext, reproducibility hazards.
7. **Third-party material**: section 6. Every shipped data file, font and asset traced to its
   origin, its licence allowed, its credit shown, and a CI test holding all of it. Without such a
   test, say so and offer to add one.
8. **Agent and automation scope**: section 7, file by file: `AGENTS.md`, each
   tool adapter and agent settings file, MCP server files, `.github/workflows/`, `.githooks/`, `.npmrc`, Dependabot.
   Feed each agent hook the input its tool would send (with the working directory and transcript
   path under a home folder) and see what it does. Check whether main is protected on the server (rulesets).
9. **Never published**: the never-publish list against every tracked file and every commit and
   tag message, and commit author emails.

Report in this shape, worst first:

| # | Finding | Where | Breaks (budget / agent scope / anti-feature / rejection) | Fix |
|---|---|---|---|---|

Then list what you could not verify and how to verify it (for example, "the merged manifest
needs a Gradle build", "launch on a device after removing INTERNET").

## 9. When a request breaks the budget

Don't silently comply and don't silently refuse. Say plainly what it would cost, offer the
in-budget version first, and go ahead with the costly version only if the user confirms. Then
update `privacy.toml` in the same change.

**Example**

User: "add crash reporting so I can see when it breaks for people"

Good response: "Sentry or Crashlytics would send device details to a server. That needs the
network, which this app's budget rules out, and F-Droid would flag it as Tracking (Crashlytics
would get it rejected outright). Here's the in-budget version: the app keeps its last few
errors on the device, and Settings gets a 'Share crash report' button that opens the share
sheet, so the user decides whether to send it to you. Want that?"
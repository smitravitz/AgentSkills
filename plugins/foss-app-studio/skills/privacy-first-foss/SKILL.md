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

**Android**
- The permissions an APK requests are the merged manifest's: yours plus every library's. Check
  the built APK (`aapt2 dump permissions app.apk`, `apkanalyzer manifest permissions app.apk`, or
  Python `androguard`) or the merged manifest under `app/build/intermediates/`, not only
  `app/src/main/AndroidManifest.xml`.
- To drop one that a template or library adds, declare
  `xmlns:tools="http://schemas.android.com/tools"` on `<manifest>` and add
  `<uses-permission android:name="..." tools:node="remove" />`.
- Capacitor and Cordova serve the bundled web app locally, so loading it doesn't need INTERNET.
  After removing INTERNET, still launch the app on a device or emulator before calling it done.
- androidx.core declares and requests `<applicationId>.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`.
  It's a signature permission internal to the app and no user sees a prompt, but it appears in
  permission lists. Remove it (both the `<permission>` and the `<uses-permission>`) only after
  checking that nothing calls `ContextCompat.registerReceiver(..., RECEIVER_NOT_EXPORTED)`.
- Backup: `android:allowBackup="true"` (the template default) lets Android copy app data to the
  vendor's cloud. Prefer `android:dataExtractionRules` that exclude `<cloud-backup>` and allow
  `<device-transfer>`, or set `allowBackup="false"` if nothing is worth keeping. Say which you
  picked: device-transfer rules also affect FOSS backup tools such as Seedvault.
- Release builds: no `android:debuggable`, `usesCleartextTraffic="false"` (or no network at
  all), only the components the app uses (drop a template's unused `FileProvider`), and
  `exported="false"` unless another app must start it.
- F-Droid build hygiene in `app/build.gradle`:
  `dependenciesInfo { includeInApk = false; includeInBundle = false }` (Google's encrypted
  dependency block can't be verified). Since AGP 8.3 an APK embeds VCS info, so build releases
  from a clean tagged commit (or set `vcsInfo.include false`). `baseline.prof` from
  androidx.profileinstaller can be non-deterministic; F-Droid's documented workaround disables
  tasks whose name contains `ArtProfile`.

**iOS**
- iOS has no network permission: any code can open a connection. "Offline" has to be enforced
  in code: no `URLSession` or socket calls outside the budget, a Content Security Policy in
  WebViews (below), and App Transport Security left on (no `NSAllowsArbitraryLoads`).
- The `NS*UsageDescription` keys in Info.plist are the iOS permission list. Keep them to the
  budget.
- Ship a `PrivacyInfo.xcprivacy` with `NSPrivacyTracking` false, no tracking domains, no
  collected data types, and the required-reason APIs the app and its libraries actually use
  (UserDefaults, for example).
- No IDFA and no AppTrackingTransparency prompt; an app that tracks nothing has nothing to ask.

**Web, PWA and WebView shells (Capacitor, Cordova, Electron)**
- A Content Security Policy is the strongest single guard where no permission exists to remove.
  It makes the browser refuse every request to another origin, even one from a compromised
  dependency:
  `<meta http-equiv="Content-Security-Policy" content="default-src 'self'; connect-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; worker-src 'self'; frame-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">`
  Loosen only what the app needs, and name why. Common cases: Vite injects CSS inline while
  developing (`style-src 'self' 'unsafe-inline'`; inline styles can't fetch anything that
  `img-src` and `font-src` don't allow), and bundlers inline small fonts and images as
  `data:` URLs. Outbound links the user taps are navigations, not requests, so the CSP doesn't
  block them. Capacitor injects its bridge with a document-start script on current Android
  WebViews, so `script-src 'self'` doesn't break it; run the app once to confirm. A page opened
  from disk (`file://`) can use `default-src 'none'` and list `'self' file:` for its scripts,
  styles and images, since not every browser counts a file URL as `'self'`.
- `<meta name="referrer" content="no-referrer">`, and `rel="noopener noreferrer"` on outbound links.
- A service worker caches only the app's own files.
- Pages opened from disk: Chromium gives every local file one shared localStorage (a page in
  another folder read it in Chrome 153); Firefox keeps each file separate. Namespace every key
  by app, remove only your own keys (never `localStorage.clear()`), store nothing sensitive,
  and say in the README what is kept and who else could read it.
- No third-party iframes, embeds, social buttons or web fonts.

## 5. What F-Droid flags or rejects

Anti-features are warning labels: the app is listed, with a warning. A rejection means it's
not listed at all.

| Anti-feature | Code earns it by | Avoid by |
|---|---|---|
| Ads | Showing ads, even from a free library | No ads |
| Tracking | Reporting user activity without consent or by default: analytics, telemetry, crash reporting that's on by default | Nothing sent automatically; any reporting opt-in and off by default |
| NonFreeNet | Promoting or depending on a proprietary network service | Offline first; open protocols; self-hostable servers |
| TetheredNet | Depending on one hard-to-replace service instance | A setting to point at another instance |
| NonFreeDep | Needing non-free software on the device (Play Services, a proprietary app) | Free dependencies only |
| NonFreeAdd | Promoting non-free apps or add-ons | Don't |
| NonFreeAssets | Non-free images, sounds, fonts or data | Trace each asset's licence to its origin, record it, and gate it in CI (section 6) |
| KnownVuln | A dependency with a known security vulnerability | Keep dependencies patched |
| DisabledAlgorithm | Signing with an outdated algorithm | Sign with apksigner, v2+ scheme |
| NoSourceSince | Upstream source no longer published | Keep the repo public |

Rejected outright: a non-FLOSS license, proprietary libraries (the policy names Google Play
Services, Firebase and Crashlytics), tracking or ad libraries, prebuilt binaries from
untrusted sources, proprietary build tools, and downloading executable code without explicit
opt-in.

Known non-free or tracking libraries, to never add (not exhaustive; for anything unfamiliar,
read its manifest and what it sends, or check it against Exodus Privacy's tracker list):
- Gradle groups: `com.google.android.gms`, `com.google.firebase`, `com.crashlytics`,
  `com.google.android.play` (Play Core), `com.google.mlkit`, `com.huawei.hms`, `com.facebook`,
  `com.appsflyer`, `com.adjust`, `io.branch`, `com.onesignal`, `com.mixpanel`, `com.amplitude`,
  `com.segment`, `io.sentry`, `com.bugsnag`, `com.newrelic`, `com.datadoghq`,
  `com.microsoft.appcenter`, `com.flurry`, `com.applovin`, `com.unity3d.ads`
- npm: `firebase`, `@firebase/*`, `@capacitor-firebase/*`, `@capacitor/push-notifications`
  (FCM), `@capacitor/google-maps`, `@sentry/*`, `@bugsnag/*`, `@datadog/*`, `posthog-js`,
  `mixpanel-browser`, `@amplitude/*`, `@segment/*`, `react-ga*`, `logrocket`, `@vercel/analytics`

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

A repository can act on its own: an agent hook runs a command nobody asked for, an MCP server
extends an agent's reach, a workflow with write access edits code or other people's text. Each
is part of what the project does, so it falls under the budget. The rule: **files that steer
agents or automation take permissions away; they never act.**

- **`.claude/settings.json`** holds only `attribution` (`sessionUrl: false`) and
  `permissions.deny`. No `hooks` for any event, no `allow` rules, `env`, `apiKeyHelper`,
  `statusLine`, `enabledPlugins`, `extraKnownMarketplaces` or `enableAllProjectMcpServers`.
  Deny at least force pushes, `--no-verify`, `git config core.hooksPath`, pushes to main
  (`Bash(git push * main)`, `Bash(git push * *:main)`), tags, and `gh pr`, `gh issue`,
  `gh release` and `gh api` when the maintainer opens pull requests.
- **No other agent config**: no `.mcp.json`, `.vscode/mcp.json`, `.cursor*`, `.windsurf*`,
  `.gemini/`, `GEMINI.md`, `.codex/`, `.continue/`, `.aider*`, `.roo*`, `.clinerules`,
  `.github/copilot-instructions.md`, `.github/{instructions,prompts,chatmodes,agents}/`,
  `CLAUDE.local.md`, or nested `AGENTS.md`/`CLAUDE.md`.
- **One instruction file.** Rules live in `AGENTS.md`. `CLAUDE.md` is the single line
  `@AGENTS.md`, an import Claude Code always loads; "See AGENTS.md" relies on the agent choosing
  to open it.
- **`AGENTS.md` fences the scope.** Beside commands and layout it says what an agent must not do
  unless the task is about it: add dependencies, network access, workflows, hooks or agent
  files; change `privacy.toml`, licence records or the never-publish list; open pull requests,
  issues, comments, releases or tags; read or write outside the repository; use the network
  beyond installing and pushing its branch. When a task seems to need one, the agent stops and
  asks. Commands it runs must not prompt (pass `setup.sh` its email).
- **Enforce where every contributor meets it.** An agent hook guards one agent in one harness,
  and misfires: a `PreToolUse` hook that greps its whole JSON input also scans `cwd` and
  `transcript_path`, so a home-folder pattern blocks every call on macOS and Linux. A
  `SessionStart` hook that runs `git config` changes every clone it's opened in. Put checks in
  git hooks (turned on by an explicit `setup.sh` that `AGENTS.md` names) and in tests CI runs:
  the never-publish list against every tracked file, and the agent-scope test below.
- **Workflows**: top-level `permissions: contents: read`, write scopes only on the job that needs
  them; no `pull_request_target` or `workflow_run`; actions pinned to a commit SHA; no AI agent
  actions (claude-code-action, Codex, Gemini CLI, Copilot and the like). A workflow may rewrite
  only the owner's or bots' text, never other people's issues or comments.
- **Protect main where it can't be skipped.** Private repositories on GitHub Free get no
  rulesets or branch protection (the API answers 403), so nothing on the server stops a push to
  main. Add a `pre-push` hook that refuses `refs/heads/main`, say plainly that it's the only
  guard, and add a ruleset once the repository is public.
- **Dependencies run nothing on install**: `.npmrc` with `ignore-scripts=true` (first check
  `package-lock.json` for `hasInstallScript`). An install script runs with the developer's
  access to their own files.

**Agent-scope test**, run by the project's fast tests in the pre-push hook and CI: the tracked
agent files are exactly `AGENTS.md`, `CLAUDE.md` and `.claude/settings.json`; `CLAUDE.md` is
`@AGENTS.md`; the settings hold only the allowed keys and the required deny rules; `.npmrc` turns
install scripts off; the pre-push hook refuses main; every workflow is read-only at the top, its
job write scopes match an allow-list, it has no `pull_request_target` or `workflow_run`, and its
actions are pinned and none is an AI agent. Break each rule once and watch the test fail.
Changing a rule means changing the test in the same change, which makes the owner's agreement
explicit.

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
8. **Agent and automation scope**: section 7, file by file: `.claude/`, `AGENTS.md`,
   `CLAUDE.md`, other agents' config, `.github/workflows/`, `.githooks/`, `.npmrc`, Dependabot.
   Feed each agent hook the JSON its harness would send (with `cwd` and `transcript_path` under a
   home folder) and see what it does. Check whether main is protected on the server (rulesets).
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
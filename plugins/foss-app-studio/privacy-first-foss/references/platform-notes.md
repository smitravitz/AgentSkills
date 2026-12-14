# Platform notes

Part of the privacy-first-foss skill (section 4 of SKILL.md).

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

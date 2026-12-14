# A privacy audit script: design

Read this when a project has no audit script or CI check for its privacy budget and you are
adding one. If the owner already has such a script in another of their projects, ask for it and
adapt it rather than starting over.

## Shape

One file, `scripts/audit_privacy.py`, Python standard library only (so CI needs no install),
plus `tests/test_audit_privacy.py`. Run it from the repository root:

```bash
python3 scripts/audit_privacy.py               # source checks
python3 scripts/audit_privacy.py --apk app.apk # also a built APK's real permissions
```

Exit 0 when everything is in budget, 1 when anything breaks it, 2 when `privacy.toml` is missing
or unreadable. Print one line per finding, worst first, naming the file and the rule it breaks.

## Inputs

- `privacy.toml` (parse with `tomllib`): the allowed Android permissions, iOS usage
  descriptions, network hosts and outbound link hosts.
- Blocklists kept at the top of the script, one constant each: tracker and non-free
  dependencies (the Gradle groups and npm names in `references/f-droid.md`), request APIs, and
  permissions to remove from templates. Keep them as data so updating one is a one-line change.

## Checks (one function each, each returning a list of findings)

1. **Permissions**: collect `<uses-permission>` from the app manifest and every plugin manifest
   (`node_modules/*/android/src/main/AndroidManifest.xml`, Cordova `plugin.xml`), minus those
   marked `tools:node="remove"`; with `--apk`, read the built APK's manifest instead (binary XML:
   use `aapt2 dump permissions` if present, otherwise report that it can't be checked). Anything
   not in `android.permissions` is a finding.
2. **iOS usage keys**: `NS*UsageDescription` keys in every `Info.plist` against
   `ios.usage_descriptions`.
3. **Dependencies**: names in `package.json`, `build.gradle(.kts)`, `Podfile`/`Package.swift`,
   `pubspec.yaml` against the blocklist.
4. **Network**: absolute `http(s)://` URLs and request APIs in source and markup. Sort each URL
   into an outbound link (inside an `href` the user taps) or an automatic request; automatic
   requests need their host in `network.hosts`, links need theirs in `network.links`.
5. **Content Security Policy**: in each HTML entry point, a CSP exists and its `connect-src`
   allows only `'self'`, `'none'` or budgeted hosts.
6. **Build hygiene** (Android): `dependenciesInfo` excluded, no `android:debuggable`, no
   cleartext traffic, an explicit backup rule.
7. **Agent scope** (`references/agent-scope.md`): tracked agent files are exactly `AGENTS.md` plus
   the adapters and settings files the script lists for the tools in use; each adapter only
   imports `AGENTS.md` (Claude Code: `CLAUDE.md` is `@AGENTS.md`); each settings file holds only
   deny rules and switches that remove things; no MCP server files; workflows read-only at the top
   with job writes on an allow-list, no `pull_request_target` or `workflow_run`, actions pinned to
   a SHA and none an AI agent; `.npmrc` sets `ignore-scripts=true`; the pre-push hook refuses main.
8. **Never published**: every tracked text file against `.github/never-publish.txt`, reporting
   only file and line, never the matched text.

## Mock output

```
privacy.toml: hosts [], links ["docs.example.org"], permissions []
FAIL permissions  node_modules/some-haptics-plugin/android/.../AndroidManifest.xml  android.permission.VIBRATE not in budget
FAIL network      src/settings.js:42  fetch("https://api.example.net/ping") is an automatic request to a host not in network.hosts
FAIL agent-scope  <agent settings file>  has "hooks": agent files may only take permissions away
ok   csp          index.html
3 findings
```

## Tests

One small fixture project per rule under `tests/fixtures/` (a manifest with an extra
permission, a `package.json` with a blocked package, an HTML page with a `fetch`, a settings file
with a hook, a `.mcp.json`, a workflow with `pull_request_target`), each asserting the exact
finding, plus one clean fixture that must pass. Break each rule in the script and watch its test
fail before trusting it.

## CI

A job that runs the script on every pull request and on `main`, and fails on exit 1 or 2. With
an Android build in CI, run it again with `--apk` on the built artifact.

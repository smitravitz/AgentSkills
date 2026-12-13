# What F-Droid flags or rejects

Part of the privacy-first-foss skill (section 5 of SKILL.md).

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

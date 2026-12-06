# ADR-XXXX — Glyph Matrix SDK Dependency

| | |
|---|---|
| **Status** | Proposed |
| **Date** | 2026-06-27 |
| **Pends on** | Org-level disposition for closed hardware-vendor SDKs gating a specific physical capability (see `docs/governance-perspective.md` and the corresponding `qm` perspective) |

## Context

qmetronome's entire reason to exist is driving the Glyph Matrix, a proprietary
LED hardware feature on Nothing Phone (3) and Phone (4a) Pro. The only way to
address that hardware is `com.nothing.ketchum.*`, shipped as a closed-source
binary, `glyph-matrix-sdk-2.0.aar`, in the
[GlyphMatrix-Developer-Kit](https://github.com/Nothing-Developer-Programme/GlyphMatrix-Developer-Kit)
under the Glyph SDK End User License Agreement, that kit's `LICENSE.md`. The
agreement licenses use of the SDK for integrating it in an application,
forbids redistributing it except as the agreement authorises, and forbids
commercial use without the vendor's written permission.
The vendor has published a Java/Kotlin API surface and a manifest-permission
contract; it has not published the underlying wire/hardware protocol, and no
independent or open reimplementation exists.

The org's open-license exclusion record requires every runtime-path
component to carry an OSI/FSF-approved license, with no waivers, and provides
exactly one compliant response to a capability gap: upstream contribution
(§3) to "the closest layer of the stack where the capability belongs." That
mechanism presupposes an open project to contribute to. There isn't one here
— the gap is a single hardware vendor's undocumented control surface, not a
missing feature in an otherwise-open stack. The record's own Jibri/Chrome
precedent is the closest analog and the clearest illustration of why it
doesn't transfer cleanly: Jibri's Chrome dependency was *substitutable* (the
project routed around it with OBS/WHIP composition, at the cost of one
composition strategy). The Glyph Matrix SDK dependency is not substitutable
without forgoing the project's entire reason to exist.

## Decision

qmetronome depends on the closed `glyph-matrix-sdk-2.0.aar`, named and bounded
rather than hidden:

1. **Isolation as the mitigant.** Every use of `com.nothing.ketchum.*` is
   confined to `app/src/glyph/`: the two Toy services
   (`GlyphMatrixToyService.kt`, `MetronomeGlyphService.kt`), the manifest
   that declares the SDK's permission, its key and the Toy service, the
   Toy's strings and the SDK's keep rule. The rest of the app asks one
   object, `GlyphToy`, which that directory supplies for a build with the
   SDK and `app/src/noglyph/` for a build without. The tempo engine
   (`engine/`), MIDI clock handling (`midi/`), visualizer algorithms
   (`visualizers/`), and UI (`ui/`) import nothing from the closed SDK and
   would survive the vendor's disappearance, a relicense, or a competing
   open-hardware Glyph-equivalent appearing, unmodified.
2. **No alternative is adopted in its place.** This is not a "proprietary
   components as documented opt-ins" waiver (rejected pattern, per the org
   record) — there is no second vendor, no open substitute, and no feature
   reduction that preserves the product while dropping the dependency.
3. **The boundary is the enforcement mechanism**, in the same spirit as the
   org's SBOM gate: a CI check restricts the vendor's namespace to
   files under `app/src/glyph/`, so a future change that lets the closed dependency
   leak into the engine/visualizer/UI layers fails CI rather than passing
   silently.
4. **The binary is fetched, not kept.** The project's repository does not
   hold the AAR. The build takes it from the Developer Kit at a pinned
   commit and refuses a file whose SHA-256 is not the one written in
   `app/build.gradle.kts`. The project redistributes nothing of the
   vendor's in source form, and a file changed upstream fails the build
   instead of entering it.
5. **The app's licence carries a linking permission.** The app is licensed
   AGPL-3.0-or-later, which alone does not permit conveying it combined
   with a library under the vendor's agreement. Its licence carries an
   AGPL section 7 additional permission with this SDK named, SPDX
   `LicenseRef-Glyph-SDK-linking-exception`, its text in the project's
   `LICENSES/`. The permission is the app's licensors', covers the
   combination with this one library, and grants nothing in the SDK.
6. **The bundle for Google Play holds none of the SDK.** The agreement
   forbids redistribution except as it authorises and does not say that a
   published app may contain the SDK, so the bundle is built with
   `-PwithoutGlyphSdk`: `app/src/glyph/` is neither compiled nor merged, and
   the SDK is neither fetched nor read. CI builds that bundle and
   `scripts/check_build.py` fails the run if any entry names the vendor's
   namespace.
   A Play bundle with the SDK waits on the vendor's written authorisation;
   the project's `docs/glyph-sdk-permission-request.md` is the request.

## Consequences

- The project carries a closed-source binary in its dependency tree,
  unconditionally and by design — a real, accepted departure from the org's
  no-waivers exclusion rule, not a theoretical one.
- The blast radius of that departure is small and checkable: two files, both
  thin glue between the engine's `BeatPhase`/`IntArray` output and the
  vendor's `GlyphMatrixManager.setMatrixFrame()` call. A vendor SDK breaking
  change costs a rewrite of `glyph/`, not the project.
- The app remains fully functional (tempo engine, MIDI sync, click audio, on
  screen matrix preview) with the Glyph Matrix feature entirely absent — the
  closed dependency is additive to a working open core, not load-bearing for
  it. This is the practical version of "ownable if the vendor disappears
  tomorrow": the app downgrades, it does not die.
- A checkout without the AAR needs the Developer Kit reachable for its
  first build. If the vendor removes the file or the kit, no fresh checkout
  builds until the address is moved or the dependency dropped.
- The agreement's text does not settle whether a published APK that
  contains the SDK is within its grant, and a commercial release needs the
  vendor's written permission. Neither is obtained by this record. The APK
  attached to the project's GitHub Release contains the SDK and rests on
  that unsettled reading; the Play bundle does not.
- An install from Google Play has no Glyph Matrix output. The project's
  reason to exist reaches a Play user only once the vendor authorises it.
- No SBOM/digest-pinning/quarterly-scan apparatus exists yet for this
  dependency, because the existing tooling targets server images. A
  dependency-license report for the APK's bundled libraries (e.g. the Android
  Gradle Plugin's own license-report tooling, or a Syft run against the AAR)
  is a reasonable adaptation and is left as follow-up work, not asserted here
  as already done.

## Alternatives considered

1. **Don't build Glyph Matrix support** — rejected: this is the project's
   reason to exist, not a feature among several.
2. **Wait for/contribute an open reimplementation of the protocol** —
   rejected as not currently available: the vendor has not published the
   wire protocol, only a compiled SDK, so there is no upstream to contribute
   to. Revisit if that changes (see revision triggers).
3. **Treat this as a silent, undocumented exception** — rejected: the org's
   own discipline (`decisions-are-documented`, "decisions are documented or they didn't happen")
   is the reason this ADR exists instead of an unremarked Gradle dependency
   line.

## Revision triggers

- Nothing Technology Limited publishes the Glyph Matrix wire protocol or an
  open reference implementation appears — re-evaluate §3 remediation.
- The vendor relicenses the SDK, discontinues it, or it stops working on a
  new Nothing OS version — the isolation boundary in Decision §1 determines
  the actual migration cost; this ADR should be amended with the observed
  cost when/if that happens.
- The Developer Kit stops serving the pinned file, or the vendor replaces
  the agreement - Decision §4's address and the reading of the terms in
  Context are re-established against what the vendor publishes.
- The org ratifies a disposition for closed hardware-vendor SDKs (the pended
  input) — this ADR is rewritten (if still Proposed) or superseded (if
  Accepted) to align.
- The vendor authorises, or refuses, shipping the SDK in a published app —
  Decision §6 is rewritten to match.
- The `app/src/glyph/`-only boundary is violated and the CI check designed to
  catch that fails to catch it — the enforcement mechanism itself needs
  revisiting, not just the violation.

## Amendments

*None.*

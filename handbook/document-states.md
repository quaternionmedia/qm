# Handbook — Document States

**Generated `2026-12-30T22:02:17Z`.** Quotable for 168h. **Do not edit by hand.**

## Where this corpus stands

Working toward **alpha** (`v0.1.0`) — Developers and power users outside QM, onboarded as testers. They read the corpus cold, with none of the session history that built it.

| | Claimed | Measured |
|---|---|---|
| Corpus version | `v0.1.0` is the target | **none.** No `v*` tag, so no release claim — records/DRAFT-version-tags-are-claims.md 4 |
| Records ratified | every requirement below | **0 of 52**; 49 proposed |
| Mandatory reading | under budget | 1238 of 1200 lines — **over** |
| Documents whose state is unknown | none | 0 |

**What the milestone requires**, and where each is measured:

- **`ratification-rehearsed`** — At least one record ratified end to end, so the five-step path has been walked once  
  *measured by:* `status/documents.yaml readiness.records.ratified`
- **`reading-within-budget`** — Mandatory reading before a first edit stays under its budget  
  *measured by:* `status/documents.yaml reading_load.within_budget`
- **`no-unknown-document-states`** — Every governed document's state can be established  
  *measured by:* `status/documents.yaml totals.unknown`
- **`gates-declared-are-built`** — No gate is declared and unbuilt, or the gap is deliberate and named  
  *measured by:* `status/gates.yaml totals.declared_not_built`
- **`semantic-review-done`** — All records read in one sitting for contradiction, which no check can do  
  *measured by:* `not mechanisable -- a human says so, in a handoff or a record`

*This layer does not say whether the milestone is met. It puts the claim and the measurements side by side; the judgement is a human's, and one of the five requirements cannot be measured at all.* milestone, target_version and requires are what a human stated in ci/workspace.yaml. Nothing here is derived from the repository.

Every governed document in this corpus: **345**, unfiltered.

| | |
|---|---|
| **Refresh** | `uv run qm docs generate` |
| **Toggle one state** | `uv run qm docs states --state draft` |
| **Regenerate every document** | `uv run qm docs generate` |

## What each state tells you

A state says whether a page binds you. It never says the content is right — Status tracks whether a human has acted.

| | State | Means |
|---|---|---|
| [R] | `ratified` | a human ratified it. This binds every QM project. |
| [P] | `proposed` | drafted and awaiting a human's ratification. Binds nobody yet. |
| [D] | `draft` | pre-ratification. Rewritten in place, binds nobody, and may change entirely. |
| [??] | `unknown` | the state could not be established, which is not the same as fine. |
| [+] | `responded` | concrete work exists because of it. |
| [a] | `acknowledged` | a maintainer has read it. Logged, no further commitment. |
| [x] | `declined` | a maintainer read it and decided not to act, for a stated reason. |
| [-] | `unreviewed` | written, and no maintainer has looked at it. Opinion, never binding. |
| [G] | `generated` | written by a tool. Do not edit by hand; check its age before quoting. |
| [S] | `standing` | policy or charter with no lifecycle defined for its class. |
| [T] | `transient` | working instructions, deleted when the work lands. |
| [H] | `dated` | a project's dated history, true of the days it names. Never brought up to date; read it for what happened, not for what is. |

## Counts

| State | Documents |
|---|---|
| [P] `proposed` | 49 |
| [D] `draft` | 3 |
| [-] `unreviewed` | 102 |
| [G] `generated` | 59 |
| [S] `standing` | 101 |
| [T] `transient` | 29 |
| [H] `dated` | 2 |

## Documents

| | State | Document | Class | Declared |
|---|---|---|---|---|
| [P] | `proposed` | `records/DRAFT-a-capability-has-four-phases.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-check-is-evidence-only-after-it-has-failed.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-disagreement-is-a-delta.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-family-is-bordered-by-what-it-drives.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-familys-dev-state-is-shared-to-invited-devices.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-hub-is-fired-over-a-route.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-knot-is-a-cycle-of-obligation.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-persons-window-is-one-dock.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-principle-is-addressed-by-its-name.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-project-page-shows-what-was-picked-and-what-was-drawn.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-projects-history-lives-in-the-corpus.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-route-is-an-address.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-semantic-index-is-a-recorded-document.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-service-is-declared-in-its-own-repository.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-service-reports-itself-in-one-shape.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-session-between-people-is-encrypted-end-to-end.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-shared-allowance-is-drawn-on-politely.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-shared-tag-asserts-interoperability.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-stage-is-recorded-and-main-receives-releases.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-a-standing-service-is-kept-by-the-operating-system.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-acts-that-are-a-persons-by-constitution.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-attention-is-a-claim-activity-is-measured.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-build-the-seam-buy-the-engines.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-clis-are-for-machines-and-debugging.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-contribution-and-sponsorship-policy.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-decision-record-discipline.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-deltas-compose.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-durable-text-states-what-is-true.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-few-integers-in-durable-text.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-governance-arrives-as-a-mechanism.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-granularity-is-a-perspective.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-house-stack.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-human-only-contributorship.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-ide-integrated-governance-discovery.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-monitoring-seam-and-instance-identity.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-no-unattended-spending.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-nothing-is-both-a-claim-and-its-own-evidence.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-one-executable-walkthrough.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-open-license-exclusion-and-upstream-remediation.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-outbound-licensing.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-project-phase-ladder.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-seams-on-standard-protocols.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-shrink-the-black-box.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-the-ledger.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-the-read-document-governs.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-three-dimensions-in-a-browser-are-drawn-with-three.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-version-tags-are-claims.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-what-is-not-the-organisation.md` | record | Proposed |
| [P] | `proposed` | `records/DRAFT-work-is-delivered-into-a-repository.md` | record | Proposed |
| [D] | `draft` | `records/DRAFT-a-loose-end-is-carried-or-dismissed.md` | record | Draft |
| [D] | `draft` | `records/DRAFT-going-private-is-an-act-with-obligations.md` | record | Draft |
| [D] | `draft` | `records/DRAFT-the-base-is-the-deliverable.md` | record | Draft |
| [-] | `unreviewed` | `perspectives/2026-07-05-on-human-only-contributorship.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-07-21-verify-before-fixing.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-07-alfred-brownfield-adoption.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-07-verification-discipline-in-assisted-sessions.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-08-a-board-is-an-engine-you-sell.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-08-hardware-onramp-invisible-artifacts.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-08-reading-the-proxy-instead-of-the-thing.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-09-adopting-a-corpus-whose-harness-is-unmerged.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-09-explanation-in-the-wrong-place.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-09-integrating-rad-into-a-web-host.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-09-tests-that-enumerate-around-the-defect.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-09-the-reviewer-is-the-shared-resource.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-11-inflation-deflation-and-what-discovery-looks-like.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-11-measuring-your-own-scaffolding.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-12-nineteen-reversals-and-what-a-clause-cannot-fix.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-13-the-mechanical-governance-loop.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-13-thirteen-breaks-and-the-five-that-became-yours.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-14-before-it-meets-a-stranger.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-14-one-schema-for-intended-work.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-14-precedence-lost-to-readership.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-14-teeth-and-what-the-mutations-said.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-15-a-namespace-with-one-direction.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-15-stating-a-constraint-is-not-enforcing-it.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-15-the-exit-code-was-green.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-15-two-corrections-that-did-not-take.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-15-what-is-shaping-this-tool.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-16-the-base-was-the-deliverable.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-16-the-harness-measured-its-own-cache.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-16-what-the-checks-were-not-checking.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-18-a-ring-in-a-terminal.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-08-18-the-numbers-were-the-distraction.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-19-a-gate-that-never-passed.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-19-the-suite-tested-a-model-of-the-system.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-19-three-fields-and-none-of-them-is-activity.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-19-two-fixtures-that-agreed-with-nothing.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-20-eight-commands-and-a-count.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-20-the-demo-found-what-the-fix-did-not.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-21-a-green-suite-and-eight-holes.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-21-what-a-system-says-about-itself.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-22-found-while-putting-the-topology-on-the-canvas.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-22-what-it-cost-to-get-one-panel-right.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-23-the-rules-with-nothing-behind-them.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-25-defects-between-two-green-suites.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-25-the-suite-that-outgrew-its-loop.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-26-the-plan-was-still-running.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-27-the-precondition-nobody-declared.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-27-two-views-that-go-stale-together.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-08-30-a-guard-that-reads-prose.md` | perspective | Unreviewed |
| [-] | `unreviewed` | `perspectives/2026-09-20-the-consolidation-cycle.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-09-20-the-estate-surveyed-by-many-hands.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-09-20-the-families-delineated.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-09-20-the-web-window-first-slice.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-09-21-landing-the-slice.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-09-27-the-voice-loop.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-09-28-the-loop-lands-its-remains.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-09-28-the-voice-loop-meets-the-field.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-09-a-comment-in-someone-elses-voice.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-10-what-joe-and-vox-remembered.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-10-what-the-corpus-pages-remembered.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-10-what-the-corpus-tooling-remembered.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-10-what-the-rest-of-qmcp-remembered.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-10-what-the-topology-docstrings-remembered.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-11-what-the-harness-was-reading.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-11-what-was-left-on-the-disk.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-12-what-the-push-found.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-13-what-apothecarys-package-remembered.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-13-what-apothecarys-page-and-tests-remembered.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-13-what-apothecarys-pages-remembered.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-13-what-apothecarys-pictures-packages-remembered.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-13-what-apothecarys-walkthrough-remembered.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-15-the-voice-set-landing.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-18-clearing-the-qm-queue.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-19-a-rename-closed-a-pull-request.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-24-the-corpus-read-whole-and-landed.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-25-cathy-read-against-quaternion-media.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-25-the-label-was-not-the-content.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-25-two-sessions-one-checkout.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-25-what-qmcp-said-it-was.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-25-what-whisper-heard.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-26-a-branch-name-is-not-its-commits.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-26-landing-what-was-held-local.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-26-the-graphs-reach-the-pages.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-28-an-allowance-read-as-free.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-29-several-repositories-one-workstation.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-31-a-red-on-main-read-as-the-disk.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-31-cathys-network-guard-routed-around.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-10-31-the-strangers-first-hour.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-11-21-the-evidence-was-in-the-context.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-11-24-a-reader-written-without-its-language.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-11-25-sharing-a-dev-state.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-11-27-the-harness-reached-by-another-program.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/2026-12-13-what-ran-was-not-what-was-changed.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/claude-fable-5-2026-06-09-mathematical-limits.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/claude-fable-5-2026-06-09.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/claude-fable-5-2026-06-09_philosophy.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/claude-opus-5-5-2026-10-24-ci-spent-without-a-budget-retrospective.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/claude-sonnet-4-6-2026-06-27-mobile-cross-platform-governance.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/claude-sonnet-5-2026-07-04-qmetronome-onramp-retrospective.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/claude-sonnet-5-2026-07-08-mobile-timing-precision-perspective.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/claude-sonnet-5-2026-07-09-first-beat-timing-retrospective.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/claude-sonnet-5-2026-07-18-test-timeout-halting-problem-retrospective.md` | perspective | — |
| [-] | `unreviewed` | `perspectives/session-transcript-2026-06-09.md` | perspective | — |
| [G] | `generated` | `docs/families/commons.md` | generated | — |
| [G] | `generated` | `docs/families/core.md` | generated | — |
| [G] | `generated` | `docs/families/games.md` | generated | — |
| [G] | `generated` | `docs/families/index.md` | generated | — |
| [G] | `generated` | `docs/families/infra.md` | generated | — |
| [G] | `generated` | `docs/families/instruments.md` | generated | — |
| [G] | `generated` | `docs/families/irl.md` | generated | — |
| [G] | `generated` | `docs/families/performer-display.md` | generated | — |
| [G] | `generated` | `docs/families/performing.md` | generated | — |
| [G] | `generated` | `docs/families/show-control.md` | generated | — |
| [G] | `generated` | `docs/projects/Cuelist-python.md` | generated | — |
| [G] | `generated` | `docs/projects/QLab-python.md` | generated | — |
| [G] | `generated` | `docs/projects/ShowRunner.md` | generated | — |
| [G] | `generated` | `docs/projects/ShowStopper.md` | generated | — |
| [G] | `generated` | `docs/projects/TheatreMix-python.md` | generated | — |
| [G] | `generated` | `docs/projects/aes.md` | generated | — |
| [G] | `generated` | `docs/projects/alfred.md` | generated | — |
| [G] | `generated` | `docs/projects/alfred/timeline.md` | generated | — |
| [G] | `generated` | `docs/projects/apothecary.md` | generated | — |
| [G] | `generated` | `docs/projects/benchmark.md` | generated | — |
| [G] | `generated` | `docs/projects/carlos.md` | generated | — |
| [G] | `generated` | `docs/projects/cathy.md` | generated | — |
| [G] | `generated` | `docs/projects/cesar.md` | generated | — |
| [G] | `generated` | `docs/projects/codecartographer.md` | generated | — |
| [G] | `generated` | `docs/projects/datum.md` | generated | — |
| [G] | `generated` | `docs/projects/dossier.md` | generated | — |
| [G] | `generated` | `docs/projects/factorio-sysops.md` | generated | — |
| [G] | `generated` | `docs/projects/golfvs.md` | generated | — |
| [G] | `generated` | `docs/projects/hearth.md` | generated | — |
| [G] | `generated` | `docs/projects/holophonor.md` | generated | — |
| [G] | `generated` | `docs/projects/index.md` | generated | — |
| [G] | `generated` | `docs/projects/ira.md` | generated | — |
| [G] | `generated` | `docs/projects/joe.md` | generated | — |
| [G] | `generated` | `docs/projects/leo.md` | generated | — |
| [G] | `generated` | `docs/projects/looksatwords.md` | generated | — |
| [G] | `generated` | `docs/projects/loopwall.md` | generated | — |
| [G] | `generated` | `docs/projects/ludwig.md` | generated | — |
| [G] | `generated` | `docs/projects/midiphonor.md` | generated | — |
| [G] | `generated` | `docs/projects/moat.md` | generated | — |
| [G] | `generated` | `docs/projects/otto.md` | generated | — |
| [G] | `generated` | `docs/projects/qm.md` | generated | — |
| [G] | `generated` | `docs/projects/qmcp.md` | generated | — |
| [G] | `generated` | `docs/projects/qmetronome.md` | generated | — |
| [G] | `generated` | `docs/projects/rad-godot.md` | generated | — |
| [G] | `generated` | `docs/projects/rad.md` | generated | — |
| [G] | `generated` | `docs/projects/scad-chess.md` | generated | — |
| [G] | `generated` | `docs/projects/stomp.md` | generated | — |
| [G] | `generated` | `docs/projects/uPhonor.md` | generated | — |
| [G] | `generated` | `docs/projects/vox.md` | generated | — |
| [G] | `generated` | `docs/projects/waveofhormuz.md` | generated | — |
| [G] | `generated` | `docs/projects/wolf.md` | generated | — |
| [G] | `generated` | `docs/projects/ztgui.md` | generated | — |
| [G] | `generated` | `handbook/document-states.md` | generated | — |
| [G] | `generated` | `handbook/gates.md` | generated | — |
| [G] | `generated` | `status/documents.yaml` | generated | — |
| [G] | `generated` | `status/gates.yaml` | generated | — |
| [G] | `generated` | `status/governance.yaml` | generated | — |
| [G] | `generated` | `status/harness.yaml` | generated | — |
| [G] | `generated` | `status/inventory.yaml` | generated | — |
| [S] | `standing` | `AGENTS.md` | entry | — |
| [S] | `standing` | `PRINCIPLES.md` | entry | — |
| [S] | `standing` | `README.md` | entry | — |
| [S] | `standing` | `docs/about/architecture.md` | reference | — |
| [S] | `standing` | `docs/about/history.md` | reference | — |
| [S] | `standing` | `docs/about/index.md` | reference | — |
| [S] | `standing` | `docs/about/overview.md` | reference | — |
| [S] | `standing` | `docs/catalogue/index.md` | reference | — |
| [S] | `standing` | `docs/catalogue/systems-map.md` | reference | — |
| [S] | `standing` | `docs/index.md` | reference | — |
| [S] | `standing` | `docs/journeys/bring-your-set-up.md` | reference | — |
| [S] | `standing` | `docs/journeys/clone-to-first-demo.md` | reference | — |
| [S] | `standing` | `docs/journeys/index.md` | reference | — |
| [S] | `standing` | `docs/journeys/machines-that-come-and-go.md` | reference | — |
| [S] | `standing` | `docs/journeys/use-a-model-with-an-application.md` | reference | — |
| [S] | `standing` | `docs/ref/addresses.md` | reference | — |
| [S] | `standing` | `docs/ref/ci/demos.md` | reference | — |
| [S] | `standing` | `docs/ref/ci/dock.md` | reference | — |
| [S] | `standing` | `docs/ref/ci/docs-tooling.md` | reference | — |
| [S] | `standing` | `docs/ref/ci/gates-and-checks.md` | reference | — |
| [S] | `standing` | `docs/ref/ci/index.md` | reference | — |
| [S] | `standing` | `docs/ref/ci/measuring-the-suite.md` | reference | — |
| [S] | `standing` | `docs/ref/ci/registries.md` | reference | — |
| [S] | `standing` | `docs/ref/ci/service.md` | reference | — |
| [S] | `standing` | `docs/ref/ci/status-documents.md` | reference | — |
| [S] | `standing` | `docs/ref/glossary.md` | reference | — |
| [S] | `standing` | `docs/ref/handbook.md` | reference | — |
| [S] | `standing` | `docs/ref/index.md` | reference | — |
| [S] | `standing` | `docs/ref/namespaces.md` | reference | — |
| [S] | `standing` | `docs/ref/precedence.md` | reference | — |
| [S] | `standing` | `docs/ref/protocols.md` | reference | — |
| [S] | `standing` | `docs/ref/ratification.md` | reference | — |
| [S] | `standing` | `docs/ref/repo-layout.md` | reference | — |
| [S] | `standing` | `docs/ref/scenes.md` | reference | — |
| [S] | `standing` | `docs/ref/windows.md` | reference | — |
| [S] | `standing` | `docs/usage/add-a-perspective.md` | reference | — |
| [S] | `standing` | `docs/usage/build-these-docs.md` | reference | — |
| [S] | `standing` | `docs/usage/develop-a-family-member.md` | reference | — |
| [S] | `standing` | `docs/usage/draft-a-record.md` | reference | Starts at `Draft` or `Proposed` |
| [S] | `standing` | `docs/usage/first-project.md` | reference | — |
| [S] | `standing` | `docs/usage/getting-started.md` | reference | — |
| [S] | `standing` | `docs/usage/index.md` | reference | — |
| [S] | `standing` | `docs/usage/next-steps.md` | reference | — |
| [S] | `standing` | `docs/usage/propagate-a-change.md` | reference | — |
| [S] | `standing` | `docs/usage/questions-a-new-developer-asks.md` | reference | — |
| [S] | `standing` | `docs/usage/read-status-documents.md` | reference | — |
| [S] | `standing` | `docs/usage/run-ci-locally.md` | reference | — |
| [S] | `standing` | `handbook/adoption-audit-queue.md` | handbook | — |
| [S] | `standing` | `handbook/async-contract.md` | handbook | — |
| [S] | `standing` | `handbook/config-standard.md` | handbook | — |
| [S] | `standing` | `handbook/consolidation-runbook.md` | handbook | — |
| [S] | `standing` | `handbook/design-review-runbook.md` | handbook | — |
| [S] | `standing` | `handbook/forking-a-project.md` | handbook | — |
| [S] | `standing` | `handbook/generated-documents.md` | handbook | — |
| [S] | `standing` | `handbook/governance-rollout.md` | handbook | — |
| [S] | `standing` | `handbook/handoffs/README.md` | index | — |
| [S] | `standing` | `handbook/merge-review.md` | handbook | — |
| [S] | `standing` | `handbook/propagation-runbook.md` | handbook | — |
| [S] | `standing` | `handbook/public-by-default.md` | handbook | — |
| [S] | `standing` | `handbook/research-workspaces.md` | handbook | — |
| [S] | `standing` | `handbook/running-several-repositories.md` | handbook | — |
| [S] | `standing` | `handbook/style-guide.md` | handbook | — |
| [S] | `standing` | `handbook/test-posture.md` | handbook | — |
| [S] | `standing` | `handbook/what-is-not-the-organisation.md` | handbook | — |
| [S] | `standing` | `perspectives/README.md` | index | — |
| [S] | `standing` | `plans/authorship-first-governance.md` | other | — |
| [S] | `standing` | `plans/data-collection-pathways.md` | other | — |
| [S] | `standing` | `plans/first-ratification.md` | other | — |
| [S] | `standing` | `plans/governance-prose-signals.md` | other | — |
| [S] | `standing` | `plans/hil-testing-session.md` | other | — |
| [S] | `standing` | `plans/moat-remediation.md` | other | — |
| [S] | `standing` | `plans/open-work.md` | other | — |
| [S] | `standing` | `plans/org-standards.md` | other | — |
| [S] | `standing` | `plans/qmpm-standardisations.md` | other | — |
| [S] | `standing` | `plans/readme-onramp.md` | other | — |
| [S] | `standing` | `plans/semantic-review-instrument.md` | other | — |
| [S] | `standing` | `plans/the-active-set-and-the-pair.md` | other | — |
| [S] | `standing` | `plans/the-shop-assistant.md` | other | — |
| [S] | `standing` | `plans/the-third-side.md` | other | — |
| [S] | `standing` | `plans/the-triplet.md` | other | — |
| [S] | `standing` | `plans/the-web-window.md` | other | — |
| [S] | `standing` | `plans/thread-archive-access.md` | other | — |
| [S] | `standing` | `plans/v0.0.1-blockers.md` | other | — |
| [S] | `standing` | `plans/v0.0.1-review-packet.md` | other | — |
| [S] | `standing` | `plans/workspace-review-2026-09-21.md` | other | — |
| [S] | `standing` | `protocols/README.md` | index | — |
| [S] | `standing` | `protocols/curriculum.md` | protocol | — |
| [S] | `standing` | `protocols/history-archive.md` | protocol | — |
| [S] | `standing` | `protocols/local-demo.md` | protocol | — |
| [S] | `standing` | `protocols/plain-language.md` | protocol | — |
| [S] | `standing` | `protocols/project-refresh.md` | protocol | — |
| [S] | `standing` | `protocols/runs/2026-08-17-local-demo.md` | protocol | — |
| [S] | `standing` | `protocols/runs/2026-08-19-plain-language.md` | protocol | — |
| [S] | `standing` | `protocols/runs/2026-08-21-trio-demo.md` | protocol | — |
| [S] | `standing` | `protocols/runs/2026-08-23-security-review.md` | protocol | — |
| [S] | `standing` | `protocols/runs/2026-08-27-local-demo.md` | protocol | — |
| [S] | `standing` | `protocols/runs/2026-11-20-project-refresh.md` | protocol | — |
| [S] | `standing` | `protocols/runs/2026-11-21-project-refresh.md` | protocol | — |
| [S] | `standing` | `protocols/security-review.md` | protocol | — |
| [S] | `standing` | `walkthrough/01-two-views-one-dataset.md` | walkthrough | — |
| [S] | `standing` | `walkthrough/02-rollout-by-family.md` | walkthrough | — |
| [T] | `transient` | `handbook/handoffs/a-machine-that-is-orchestrated.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/a-machine-that-orchestrates-others.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/alfred-user-walk.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/apothecary-merge-queue.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/carlos-simultaneous-run.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/design-review-of-the-estate.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/enact-the-stages.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/hil-review-2026-10-31.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/holophonor-simultaneous-run.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/joe-manual-validation.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/joe-simultaneous-run.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/leo-simultaneous-run.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/ludwig-simultaneous-run.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/midiphonor-simultaneous-run.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/performing-family-consolidation.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/private-34-simultaneous-run.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/qm-queue.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/semantic-review-of-the-records.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/share-connection-test.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/showrunner-simultaneous-run.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/showstopper-simultaneous-run.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/simultaneous-performing-family-plan-2026-09-21.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/the-agentic-layer-across-families.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/the-single-pane.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/the-triplet.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/the-voice-loop.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/the-web-window.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/views-declare-what-they-need.md` | handoff | — |
| [T] | `transient` | `handbook/handoffs/wolf-simultaneous-run.md` | handoff | — |
| [H] | `dated` | `docs/projects/alfred/retrospective-0.3.0.md` | history | — |
| [H] | `dated` | `docs/projects/alfred/retrospective-verification-discipline.md` | history | — |

## Reading this document

- **Do not** read `ratified` off a filename alone -- the Status row is the claim.
- **Do not** read `proposed` as reviewed: nothing in this corpus has been ratified.
- **Do not** treat `standing` as a state; it is the absence of one for that class.
- **Do not** quote a count without this document's generated_at.


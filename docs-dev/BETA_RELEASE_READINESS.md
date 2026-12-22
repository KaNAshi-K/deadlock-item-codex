# Controlled beta — Stage 3 readiness

**Verdict: conditional local QA; release is blocked.** PR #20 was merged as `67fc8bfaae404dcefdb150718a7c88ff198feae8`. This is a local synthetic candidate, not an authorized public release. The existing public `docs/` site remains unchanged.

## Technical checklist

| Check | Status | Evidence / remaining work |
| --- | --- | --- |
| Packaging, isolation and integrity | Conditional pass | Deterministic builds and byte verification, disabled sharing/module omission, rejected unexpected files and traversal, independent manifest-seal tampering checks. Critical storage, provenance and demo-label transformations now fail closed on upstream drift. Seal trust still depends on independent safe storage of its digest. |
| Navigation, keyboard and reflow | Conditional pass | Automated desktop Chrome 159, Edge 159 and Playwright WebKit 26.5 checked keyboard activation, storage reload, malformed import, share preview, calculator and 1280/768/390/320 CSS-pixel reflow after content loaded. Viewport simulation is not physical mobile or actual browser zoom. |
| Accessibility | Incomplete | Visible-text contrast sampled against nearest opaque backgrounds; no sample fell below 4.5:1. This heuristic does not cover transparent layers, non-text contrast or all states. Actual zoom, screen readers, high-contrast mode, touch, and user testing remain unperformed. |
| Browser coverage | Incomplete | Firefox unavailable; WebKit automation is not Safari. iOS/Android devices, Safari and mobile browsers were not tested. Windows Narrator is installed but was not exercised; NVDA and JAWS were not found in their standard locations. No screen-reader software session was performed. |
| Security and storage | Conditional pass | Local namespace isolation checked against a sentinel in the existing planner's key; malformed and markup-like imports remain inert and preserve selected items. Existing import and quota tests remain applicable. Not a penetration test. |
| Performance | Conditional pass | Candidate 27 files, 77,791 bytes including manifest; largest 14,118 bytes. Five local Chrome cold-page loads in milliseconds: home 15–73, Build Lab 61–79, calculator 32–36, learning 33–36. Localhost timings are not real-network or low-end-device performance measurements. |
| Deployment and rollback | Blocked | Steps below are a plan only. No live rehearsal or publication, and no owner approval to deploy. |

## Data, rights and accuracy checklist

- Synthetic items and hypothetical formulas remain clearly labeled. No real API acquisition occurred.
- Existing public item data, artwork, extracted text, third-party APIs and community builds require source-specific rights decisions; consult [CONTROLLED_BETA_PLAN.md](CONTROLLED_BETA_PLAN.md) and [PUBLIC_CONTENT_DECISION.md](PUBLIC_CONTENT_DECISION.md).
- Real gameplay values, scaling, game version/patch mapping and statistics remain unqualified. A takedown policy does not supply permission.

## GitHub Pages release and rollback plan — do not execute in this phase

1. Resolve applicable content and technical gates, review the exact allowlisted output and enabled switches, and obtain explicit owner approval for release. Confirm the repository's actual Pages source and protection settings at release time; the established baseline publishes `main/docs`.
2. From reviewed, committed source, produce and verify a fresh local candidate outside the repository. Inspect every generated path and external reference; record commit, feature switches, checksums and manifest seal independently. Validate any Pages subdirectory base paths and storage behavior before considering public hosting.
3. Before any separately approved change, preserve the current published tree and hashes in a private, access-controlled location consistent with content rights; record the current Pages configuration, build identifier and a rollback owner. Do not retain or restore disputed data where prohibited.
4. Prepare a dedicated reviewed change that copies only approved artifact files into the actual Pages source, including removal of stale files. A separate owner-authorized merge or deployment is required. Verify the resulting published bytes, navigation, references and cache behavior against the approved manifest.
5. If validation fails, use the owner's separately authorized recovery process to restore the prior verified and legally retainable tree; verify published bytes, navigation and storage behavior. If a rights dispute affects that tree, use an independently reviewed clean fallback instead. Seal verification proves consistency with a separately retained digest, not permission or successful live rollback.

No configuration change, deploy, public verification, external communication or rollback was performed for this phase.

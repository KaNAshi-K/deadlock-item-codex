# Platform readiness audit

Audit date: 2026-12-20 UTC. Baseline: `origin/main` merge commit `e833b05` (PR #13 merged); tree `b1fa9d9f590930cd8e609e78c262697a73861a21`. **Overall verdict: NOT READY for production expansion.** The current Item Codex is publicly served; the integrated platform is a collection of local prototypes outside `docs/`. Many modules operate correctly in their stated synthetic scope, but source rights, current-client accuracy, publication controls, accessibility and release packaging are unresolved. This audit does not grant legal permission or certify accessibility.

## Release-blocking findings

| Priority | Finding and evidence | Required outcome |
|---|---|---|
| P0 | Existing production already displays API-derived item values, labels and 156 externally hosted icon references. Scope for redistribution, hotlinking, Valve text/art and source terms remains unresolved; public availability is not permission. `README.md` incorrectly says Pages is not deployed. | Owner reviews existing release and rights; record scope, attribution, retention and removal decisions. Correct deployment documentation. Do not silently expand publication. |
| P0 | **Build Lab can report a successful upgrade after its storage write fails.** In an isolated Chrome profile, forcing `Storage.prototype.setItem` to throw `QuotaExceededError` during Extra Charge → Rapid Recharge produced `Upgrade difference: 2,400 souls` and an in-memory total of 3,200, while persisted inventory remained `upgrade_extra_charge`. `build-lab/app.js` catches the write error, then the upgrade handler overwrites its message. Reload loses that change. | Make mutations transactional or clearly unsaved, never replace an error with success, and add quota/private-mode/reload tests for every mutation. |
| P0 | `scripts/check_private_data.py` is a shape heuristic, not a publication boundary. A synthetic API-shaped build-stat array and a normalized build-stat snapshot both returned `False` from `looks_private`; `demo: true` also bypasses checks. The separate `require_demo_publication('synthetic')` is caller-supplied, not proof of origin or rights. No public real-data exporter is enabled, but these guards cannot guarantee a private record stays out of Git or artifacts. | Enforce allowlisted public artifacts and provenance at the publication boundary, review staged files/artifacts and secrets separately, and test bypasses. Keep private stores physically outside Git. |
| P1 | The public item data is pinned to build 6913. Earlier client evidence was build 6916 versus API version 6915, and validates only three cooldown displays across versions. Ability formulas, units, inventory and upgrade mechanics, map coordinates, patch-to-match attribution and current roster are not comprehensively verified. | Establish same-client, mode-specific fixtures and provenance; show freshness and suppress unqualified claims. |
| P1 | Match coverage, historical build revisions, player-level ranks, patch boundaries and threshold calibration are unknown. The 2026-12-13–20 sample used an upstream minimum of 20 and a match-average badge filter; raising the local minimum to 100 left 2, 2 and 3 of the original adjusted top ten in the three unfiltered cohorts. | Keep rankings synthetic; qualify population, revision joins, denominators, bias and calibration before any real ranking. Do not call match-average badge a player's rank. |
| P1 | Integrated modules live outside `docs/`, while GitHub Pages serves `main/docs`. Copying only the shell into `docs/` would break relative paths and could publish uncleared material. No end-to-end release artifact, explicit release approval or rollback procedure exists. | Design and test a self-contained, allowlisted Pages artifact under a subdirectory, with release gates, owner approval and rollback. |
| P1 | Practical keyboard and responsive tests pass, but there is no complete screen-reader, contrast, zoom/reflow, touch, cross-browser or accessibility conformance audit. | Perform documented assistive-technology and WCAG review; fix findings before release. |
| P1 | Independent acquisition, normalization, tracking and ranking exist but are not an end-to-end automatic refresh. Tracking consumes a local normalized snapshot; roster acquisition has a different schema and needs an adapter. Upstream cache age is not source generation time, and no cadence/SLO, notification, locking or off-device backup is established. | Build a private, single-writer scheduled or manually run pipeline with schema adapters, source/cache provenance, bounded retry (including observed 504), monitoring, recovery drills and data-retention policy. |

## Module readiness matrix

`PASS (local)` means tested functionality in its stated scope, not production approval. `CONDITIONAL` means an incomplete or synthetic capability; `BLOCKED` means it must not be presented as qualified real data.

| Module | Local status | Evidence and release gap |
|---|---|---|
| Existing Items / 13 guides | CONDITIONAL; already public | 156-item catalog, search, filters, details, favorites and guides pass existing tests. Build 6913, rights, cross-client accuracy and guide claims need owner review. |
| Integrated shell / navigation | CONDITIONAL | Nine modules load in same-origin iframes; keyboard navigation and 1440/768/390 widths exercised. Preview files are outside the Pages root; no isolated release artifact. Iframes share the origin and storage trust boundary. |
| Heroes | BLOCKED for real profiles | 44 fictional profiles with dynamic pagination; source roster flags and limited client checks do not prove current playable roster, stats, units or text/art rights. |
| Build Lab / advanced plans | CONDITIONAL | Item selection, costs, sequences, comparisons and local saves run. Inventory restrictions, multi-component upgrades and ability progression are prototype assumptions; storage failure bug above blocks release. |
| Sharing / backup | CONDITIONAL | Bounded v1 JSON, 1,800-character links, preview, confirm and tests for malformed inputs, injection-like names, duplicates and storage migration. Names are visible to link recipients/history; URL portability and broader cross-browser testing remain. |
| Build analytics / top builds | BLOCKED for real rankings | Synthetic fixtures and deterministic Wilson lower bound. Published-source coverage, patch/revision attribution and thresholds unqualified; no causal or individual-rank inference. |
| Counter Advisor | CONDITIONAL | Existing editorial guide overlap, budget and inventory filtering; synthetic enemies are context only. Not a measured matchup model and older guide assertions require client review. |
| Combat calculator | BLOCKED as game calculator | Manual fictional inputs and explicitly hypothetical arithmetic; item and hero effects are not applied. Unsupported mechanics must be selected by the user to suppress output; omissions cannot be detected automatically. |
| Patch / meta tracking | CONDITIONAL | Private normalized-file refresh, checksum-linked history, stale rejection and fallback tested. Reported patch IDs are not causal attribution; no automatic ingestion-to-patch mapping or real meta release. |
| Map | BLOCKED for real map | Fictional geometry and markers; pan, zoom, filters, keyboard selection and details tested. Actual geometry, coordinate calibration and artwork rights unknown. |
| Learning Center | CONDITIONAL | Seven searchable short topics distinguish app behavior, editorial guidance and fictional examples. It is not a complete verified gameplay curriculum. |
| Python data engine / private stores | CONDITIONAL | Bounded retrieval, normalization, external store, checksum and last-known-good tests exist. No multi-writer locking, independent durable backup or full automated pipeline. |

## API and permissions register

Evidence is from the prior 2026-12-20 qualification, not a fresh permission grant. See [DATA_SOURCE_QUALIFICATION.md](DATA_SOURCE_QUALIFICATION.md), [BUILD_RANKING_FEASIBILITY.md](BUILD_RANKING_FEASIBILITY.md), [PUBLICATION_DECISION.md](PUBLICATION_DECISION.md), [LICENSING_AND_ATTRIBUTION.md](LICENSING_AND_ATTRIBUTION.md), and [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md). No permission requests were sent.

| Source / content | Established evidence | Open decision |
|---|---|---|
| [Deadlock API and OpenAPI](https://api.deadlock-api.com/docs/) | Anonymous bounded sampling succeeded for three heroes and several analytics endpoints; documented rate limits vary. API software has an MIT license. | Software license does not license returned game, user or asset content. Confirm API terms, authentication, rate limits, caching, redistribution, attribution and takedown scope. |
| Valve data / Steam fan content | Prior review identified a limited non-commercial fan-art provision, subject to its conditions and third-party rights. | Determine whether this site, extracted descriptions, stats, trademarks and art qualify; do not assume video or fan-art rules grant all website rights. |
| Existing published Items (`docs/items.json`, `data/raw.json`) | Data includes item IDs, labels, values, names and component relationships; catalog pinned to 6913. | Review already-public content and source/database terms; verify current accuracy separately. |
| Item art / CDN | All 156 current item image URLs point to `assets-bucket.deadlock-api.com`; icon files are not vendored. Google Fonts are also requested externally. | Hotlinking and displaying assets still require review; confirm Valve/CDN permissions, attribution, caching and fallback/privacy implications. |
| Community build text, author identity and match-derived aggregates | API exposes guide and observational statistics, but guide revisions are not tied to observed matches. | Seek relevant author/operator permissions; establish attribution, removal, retention, privacy and verified player-use policy. |
| Original code and editorial summaries | Project notices describe summaries as independently written; no project open-source license has been selected. | Owner confirms authorship and chooses a code license; factual guide review and third-party exclusions still apply. |
| Synthetic fixtures | Local demo datasets and fictional map do not establish real-world facts. | Keep provenance explicit and prevent accidental mixing with private data; existing item dependencies still carry their own rights issues. |

## Security, accessibility and performance

- Portable import is bounded and preview-first; import names are rendered as text and existing browser tests exercise injection-like names and failed imports. This is not a comprehensive security review. There is no backend or account system. Browser storage is origin-scoped, can be cleared or unavailable, and a shared URL fragment is readable by its recipients and may enter browser history or clipboard.
- Production HTTPS returned `Strict-Transport-Security`; on this request `Content-Security-Policy`, `X-Content-Type-Options` and `Referrer-Policy` were absent. This is a hardening gap, not proof of an exploitable vulnerability. Evaluate compatible Pages headers or a constrained CSP strategy, external URL validation, dependency pinning, and same-origin iframe trust before release.
- Tests cover focus in selected flows, keyboard map markers, pointer drag, reduced motion in the hero view and three viewport widths. They do not establish complete assistive technology coverage, contrast, touch behavior, localization, or cross-browser conformance. The legacy production catalog and several prototypes have extensive dynamically rendered controls; audit focus restoration and status announcements module by module.
- Local Chrome hero test reported a 1.87 s initial 44-fixture load on this machine; this is one test run, not a performance benchmark or production SLO. On-disk checkout sizes: `docs/items.json` 151,877 bytes, `hero-preview/heroes.json` 41,361 bytes, `analytics-preview/demo.json` 685,880 bytes, `meta-preview/demo.json` 1,895 bytes. Establish network/CPU budgets and realistic production data-volume, memory, accessibility and low-end device measurements before shipping.
- Several JavaScript files are compressed into long lines, making review and debugging harder; historical documents still describe earlier phases as unmerged or omit later features. Favor small focused modules, versioned schemas and updated operational docs rather than broad rewrites.

## Validation performed

At 2026-12-20 20:19 UTC, production `index.html`, `app.js`, `style.css` and `items.json` returned HTTP 200 and each matched the `origin/main:docs/` Git blob byte-for-byte. Published JSON contained 156 items. This checks file parity, not a full live behavioral or rights audit. Production HTML still says the snapshot was cross-checked against the current shop count; the current-client claim is not established by this audit.

Windows local commands all exited 0:

- `python scripts/check_private_data.py` (with the guard limitations above); `python tests/validate.py` (156 unique items, 895 stat entries, 63 reciprocal component edges, canonical LF parity and local subdirectory smoke test).
- `python -m unittest discover -s tests -p 'test_*.py'`: **39 tests**.
- Node suites: `logic`, `counter_advisor`, `combat_model`, `map_learning`, `build_lab`, `advanced_build_lab`, `portable_build`.
- Real Chrome suites: `hero_browser`, `integrated_browser`, `build_lab_browser`, `advanced_build_lab_browser`, `portable_build_browser`; integrated checks exercise map, learning and module navigation at 1440, 768 and 390 widths. Their scope is functional smoke/regression, not comprehensive accessibility certification.
- Targeted synthetic probes: the private-data guard misses two representative build-stat shapes; the isolated quota-failure browser probe reproduced the misleading upgrade message and unchanged stored item described above.

The [latest Linux workflow](https://github.com/KaNAshi-K/deadlock-item-codex/actions/runs/50674740695) passed on PR #13 head `f0f5e2b`; `git rev-parse` confirms its tree is identical to audited main (`b1fa9d9f590930cd8e609e78c262697a73861a21`). No repeated CI run was needed for this documentation-only audit. The workflow currently runs only for listed development branches or manual dispatch, not automatically for every PR or main; review required-check policy and CI budget before release.

## Phase 12B–12F remediation

1. **12B — Safety and integrity (P0).** Fix non-transactional storage and misleading success, add failure/reload tests, strengthen staged-file and artifact publication controls, reconcile deployed-site status and inventory existing public content. Owner reviews rights decisions before any expansion.
2. **12C — Platform integration and accessibility (P1).** Establish a reviewed static release artifact, shared navigation boundaries and rollback; complete screen-reader, keyboard, contrast, reflow and cross-browser checks. Set performance budgets and address failing paths.
3. **12D — Private data automation and quality (P1).** Add adapters, explicit schema/provenance and version freshness, single-writer scheduling, retry/limit handling, independent backups and recovery drills. Validate client samples and patch/match identity; keep real data private.
4. **12E — Qualified content and models (P1/P2).** With permissions, verify roster, item data, scaling, inventory/upgrade rules, map geometry and educational content. Calibrate observational analytics and quantify coverage/bias; keep unsupported modules synthetic or suppressed.
5. **12F — Release review (gate).** Independently verify permissions, data accuracy, security, accessibility, performance, artifact contents and rollback. Present a concrete release candidate for owner approval; deploy only with separate authorization.
## Phase 12B status — fixes under review

The former Build Lab storage-write finding is addressed in the Phase 12B branch with rollback on failed mutation writes, recovery retry behavior and quota-failure browser tests. The artifact checker now uses an explicit, separately pinned provenance registry and staged/working checks; it detects the audited build-stat and false-demo examples. This substantially reduces accidental publication risk but does not detect every disguised or embedded dataset, prove provenance or grant rights. Manual review and private storage remain mandatory. Existing public-content choices and unsent permission drafts are in [PUBLIC_CONTENT_DECISION.md](PUBLIC_CONTENT_DECISION.md). Release remains blocked pending owner and rights decisions.

## Phase 12C status — local candidate under review

A deterministic, allowlisted local static candidate and integrity verifier are implemented. The candidate retains existing unqualified item data and is not authorized for publication. Keyboard focus, reduced motion, accessibility-tree/name smoke checks, representative contrast and Chrome/Edge responsive checks passed; actual screen-reader testing, Firefox/Safari, comprehensive WCAG review and release/rollback execution remain outstanding. See [RELEASE_CANDIDATE.md](RELEASE_CANDIDATE.md).

## Phase 12D status — private pipeline under review

The Phase 12D branch connects existing private acquisition and normalization with freshness checks, unqualified ranking suppression, tracking, exclusive locking, backup, explicit retention and non-destructive restore. A previously acquired roster and cached statistics were exercised offline; upstream generation freshness and patch attribution remain unknown. This does not resolve rights, automatic item/stat acquisition, off-device backup or public release. See [PRIVATE_DATA_PIPELINE.md](PRIVATE_DATA_PIPELINE.md).


### Phase 12E qualification update

The local-only candidate now exposes native item details buttons in the integrated shell and preserves item-click targets when a build name is committed. A separately retained manifest seal verifies an older local candidate independently of current staged sources. See [RELEASE_READINESS_12E.md](RELEASE_READINESS_12E.md) for executed tests, Firefox and assistive-technology gaps, real-data automation limits, and unresolved publication blockers. Production files remain unchanged.

# Expansion roadmap

1. **Restore execution and establish baseline.** Inspect the actual local working tree and any local instructions; run `python tests/validate.py` and `node tests/logic.test.cjs`, compare deployed HTML, assets and behavior with the pinned snapshot, and establish Pages source. The remote README says deployment was not authorized; Pages is reported enabled, so neither assumption is sufficient.
2. **Finish source qualification.** Run the live three-hero matrix and exact version/rank/build-revision joins listed in DATA_SOURCE_QUALIFICATION.md. Capture reproducible sanitized evidence, errors, request costs, sample sizes and coverage. Confirm API caching and redistribution terms and Valve/community content rights.
3. **Offline engine prototype.** Add isolated retrieval, cache, normalization, schema and patch detection modules with fixtures and failure tests. Do not change production assets. Review deterministic outputs and last-known-good behavior locally.
4. **Statistical validation.** Test revision attribution, coverage, selection bias, calibration, sparse samples and rank/patch filters. Suppress unsupported categories and fewer-than-ten outputs rather than manufacture rankings.
5. **Owner review and staged implementation.** Decide which content is legally and statistically fit for use. Only then add features, user-facing attribution and schedule. Test accessibility, existing search, counters, item details, favorites and relative Pages paths. Deploy only with separately authorized release.

Dependencies: rights and reliable patch identity precede publishing; verified build selection and revision history precede build rankings; observed player-match joins precede leaderboard claims. One-hour leaderboard updates and hourly analytics cache are source documentation, not guaranteed freshness. Proposed daily jobs and patch-triggered manual refresh are initial estimates pending measurement. No paid services are required by the proposed architecture.

## Recovery progress, 2026-12-20

Production file parity and a browser smoke test passed; baseline tests passed on an LF-normalized Git archive, while the Windows checkout hash test failed on CRLF conversion. A three-hero seven-day API sample and four offline probe tests ran successfully. Finish measuring match inclusion, selected-guide vs purchase discrepancies, historical revisions, exact patch identity, player-level ranks and verifiable professional use before claiming qualification. Complete rights clearance before publishing data. Existing production files remain unchanged.


## Phase 6B development

The local Build Lab adds item comparison, explicitly ordered staged purchase plans, synthetic ability progression and saved-build comparison. Version 1 browser builds migrate non-destructively to version 2; no share/import feature is implemented. Phase 6C remains separate. Current-patch source accuracy, rights, actual inventory rules, production packaging and accessibility audits remain release gates.

## Phase 6C development

The local Build Lab adds bounded static shared links, preview-first JSON import/export and collection backup/restore. Links and backups do not establish licensing or game-data accuracy. Missing references and catalog mismatches block import while preserving exportable previews. Release still requires rights clearance, production packaging and a broader accessibility audit. Phase 7 remains separate.

## Phase 7A — analytics prototype

An offline synthetic ranking preview and deterministic observed-selection, win-rate and Wilson lower-bound engine are under review. Real-data publication remains blocked by source rights, incomplete coverage, revision and patch attribution, and uncalibrated thresholds. See BUILD_ANALYTICS.md.

## Phase 7B — top builds preview

Synthetic roster-wide top-ten views, explicit badge cohorts, Build Lab preview links and a fail-closed real-data publication boundary are under review. Historical private sensitivity evidence and release blockers are recorded in TOP_BUILDS.md.

## Phase 8 — contextual counter advisor

A local editorial advisor uses existing guide lists and synthetic enemy context. Real hero-specific mappings, gameplay effectiveness, updated game data and publication rights remain unqualified. See COUNTER_ADVISOR.md.

## Phase 9 — hypothetical combat calculator

A static arithmetic preview compares user-supplied synthetic scenarios. The real combat and item-scaling model remains unqualified; see COMBAT_CALCULATORS.md.

## Phase 10 — patch and meta tracking

A private, checksum-linked snapshot refresh and synthetic patch/meta dashboard are under review. Reported patch IDs are not causal attribution, and real-data publication remains unqualified. See PATCH_META_TRACKING.md.

## Phase 11 — interactive map and Learning Center

Local previews provide a fictional navigable map and evidence-labeled, searchable learning topics. Real map coordinates, gameplay claims and asset publication remain unqualified. See MAP_LEARNING.md.

## Phases 12B–12F — audit-driven remediation

12B: storage safety, private-data publication controls and existing-release rights review. 12C: static integration, accessibility and performance. 12D: private automation, provenance, source quality and recovery. 12E: independently qualified gameplay content and statistical models. 12F: independent release review and explicit owner approval. Priorities, evidence and acceptance gates are in PLATFORM_AUDIT.md; no production release is authorized by this roadmap.

### 12C local candidate

The local-only allowlisted candidate and its integrity tests are under review. Existing item-content rights and the manual accessibility, cross-engine and release gates remain open; see RELEASE_CANDIDATE.md.

## Phase 12D — independent private automation

A single-writer private pipeline connects opt-in acquisition, schema adapters, freshness, suppressed ranking, tracking, verified backup and guarded retention. Existing private samples were tested offline; source rights, upstream freshness, off-device backup and release remain unresolved. See PRIVATE_DATA_PIPELINE.md.

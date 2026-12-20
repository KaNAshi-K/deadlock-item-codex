# Proposed independent data engine

Planning only. No engine or publishing workflow is enabled in this phase. Keep existing static `docs/`, generator and user behavior intact until owner review and release authorization.

## Modules and contracts

- `retrieve`: standard-library HTTP client with explicit endpoint allowlist, timeouts, bounded concurrency, user agent, retries with exponential backoff and jitter; respect Retry-After on 429/503 and narrow or stop on 504. API keys, if needed, come from environment or CI secrets and are never logged or committed. No scraping.
- `cache`: private local raw responses keyed by endpoint, canonical parameters and source version; record retrieval UTC, HTTP status, ETag/Last-Modified when supplied, digest and expiry. Conditional requests only if supported. Retention and redistribution depend on permission.
- `normalize`: map upstream versioned IDs, optional fields and units to versioned internal hero, ability, item, build revision, match and provenance records. Preserve unknowns as unknown and separate guide selection from purchase events.
- `validate`: schema and cross-reference checks; verify unique IDs, reciprocal item edges, wins <= matches, order/tree consistency, version and bounded timestamps. Fail closed on malformed or unexpectedly incomplete snapshots; retain an audit report.
- `patch`: independently record detected client version, feed entries, UTC boundaries and evidence. A patch note date alone is not proof of an exact match version.
- `rank`: deterministic, separately tested cohort filters and statistical model described in BUILD_RANKING_FEASIBILITY.md. Inputs include counts, revision and cohort provenance; suppress unsupported outputs.
- `update`: incremental windows with overlap and deduplication by stable identifiers; never overwrite revision history. Reconcile backfills and late data periodically.
- `report`: emit machine-readable and human-readable run manifests, request errors, sample coverage, data age, exclusions and changes. Avoid publishing raw restricted payloads.

Write outputs to a temporary directory, validate the entire snapshot, then atomically replace a pointer or file. On failure keep the last-known-good snapshot, timestamp it clearly, alert through a local report and do not call it current. Cache failure is not a successful empty refresh. Record schema version, code revision, source and fetch time on every artifact. Treat incompatible upstream changes as failures requiring review. Set reasonable size caps and never log secrets.

## Execution and cost

Design the same Python CLI for local use and GitHub Actions; pin Python and dependencies, use fixture-based offline tests and opt-in bounded live smoke tests. Start with standard library where practical. No current workflow exists in the inspected remote tree. A future scheduled Action can check versions daily and refresh analytics at most daily initially, with a manual dispatch after patches; this is a proposal, not observed freshness or a guarantee. Keep budget low and adjust after measured run time, coverage, upstream cache and rate limits. Public GitHub Actions may be free subject to current GitHub terms and quotas; no paid infrastructure is assumed. The API's software license does not resolve data rights. Store no unqualified third-party data in public artifacts or logs.

Implement retrieval and validation offline first, then compare sample runs with live responses. Only automate publication after rights, data quality, operational recovery and owner approval are complete.

## Qualification prototype, 2026-12-20

`scripts/qualification/probe.py` is an isolated standard-library probe with a bounded seven-day default window, sequential requests, temporary raw cache, explicit timeouts and bounded Retry-After handling; `tests/test_qualification.py` has four offline synthetic tests. It prints sanitized summaries only. Run `python scripts/qualification/probe.py --days 7` and `python -m unittest discover -s tests -p test_qualification.py -v`. It is not the proposed production engine: no schema contract, incremental reconciliation, atomic recovery, credential handling, publication, rate-budget monitoring or patch detection has been implemented. Its one-hour raw cache must remain private and outside the repository. The test run and observed endpoint response sizes are documented in DATA_SOURCE_QUALIFICATION.md and qualification-evidence.json.

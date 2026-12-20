# Data source qualification — preliminary

Status: **INCOMPLETE — no live response bodies verified**. Research performed 2026-12-20 UTC. The OpenAPI specification was readable; attempts to open the production site, `/v1/assets/heroes` and `/v1/assets/items` returned an access error from the available web tool. Local shell, Node and browser runtimes failed to start (CreateProcessWithLogonW failed: 3). This does not establish that the site or API is down. No live payloads, response headers, latencies, actual sample sizes, roster counts or cross-hero results were obtained. Do not treat documented endpoints as verified data. No production features or data are approved by this document.

## Repository baseline

Remote `main` tree inspected: `docs/` contains a dependency-free browser application and static item JSON; `data/raw.json` and independently written summaries feed `scripts/build_data.py`; `prepare_source_snapshot.py` minimizes a separately obtained export. README states 156 shop items, 895 stat entries, 63 component relationships and build 6913. These are repository claims, not independently run test results. Search/filter/saved items and counter guides exist in the application. The generator hard-codes 156 items and summaries and uses assertions, so patch updates need explicit review. Scaling is reduced to a boolean in the minimized snapshot. Tests include Python baseline hashes, regeneration and relative-path HTTP smoke checks, and Node VM logic tests with DOM/storage stubs; the latter is not visual browser coverage. Neither suite ran in this environment.

The remote tree has no checked-in Actions workflow. README describes branch-based Pages deployment as not yet authorized; GitHub reports Pages enabled, but this does not establish what is actually served. Production baseline and deployment source remain **unverified**. Do not change `docs/` in this phase.

## Documented endpoint inventory

Verdicts below concern readiness for this project, not whether an endpoint exists. CONDITIONAL PASS means plausible from the specification but live data, coverage, semantics and rights require verification; FAIL means the requested dependable output is not yet demonstrated.

| Category | Documented source | Verdict / next evidence |
|---|---|---|
| Playable roster and hero metadata | `/v1/assets/heroes` | CONDITIONAL PASS: verify active/playable flags and version |
| Abilities, upgrades, scaling | hero and ability asset schemas | CONDITIONAL PASS: inspect complete nested values, units and scaling |
| Items and upgrade relationships | `/v1/assets/items` | CONDITIONAL PASS: compare current version and component edges to in-game shop |
| Published builds | `/v1/builds`, individual build endpoint | CONDITIONAL PASS: check pagination, revisions, author and freshness |
| Per-build performance and rank filters | `/v1/analytics/hero-build-stats` | CONDITIONAL PASS: verify counts, selection meaning, rank and time filters |
| Top-ten rankings, current-patch and leaderboard-player builds | builds, analytics and leaderboard | FAIL pending stable identity, coverage, revision and temporal joins; do not infer usage from authorship |
| Item sequence | `/v1/analytics/item-flow-stats`, item permutations, match metadata | CONDITIONAL PASS for aggregate phases only; build-specific sequence unproven |
| Ability order | `/v1/analytics/ability-order-tree`, ability-order-stats | CONDITIONAL PASS: aggregate prefixes; build-specific association unproven |
| Counters and synergies | hero-counter-stats and hero synergy analytics | CONDITIONAL PASS: observational matchup rates with denominators |
| Leaderboards | `/v1/leaderboard/{region}`, hero variant | CONDITIONAL PASS: verify account identity, region and snapshot time |
| Map | `/v1/assets/map` | CONDITIONAL PASS: verify versions, geometry and content rights |
| Patch and game versions | `/v2/patches`, versioned asset endpoints | CONDITIONAL PASS: establish authoritative timestamp-to-client-version mapping |

OpenAPI describes item flow phases of 0–9, 9–20, 20–30 and 30+ minutes in normal mode. An aggregate transition is not evidence that a selected community build caused a purchase. Leaderboard documentation says Valve updates hourly; this is not a guarantee of API freshness. Analytics queries may return 429/503/504; follow Retry-After, narrow expensive filters and avoid parallel uncached requests. Limits vary by endpoint; consult the live specification.

## Required live qualification

From a working environment, query assets and pick at least three currently playable heroes with different roles; record IDs, request URL and parameters, UTC fetch time, HTTP status, selected non-secret response headers, schema and counts. For each hero query published builds, build stats with and without rank and bounded current-patch filters, item flows and ability-order trees; record top rows and denominators without publishing unlicensed raw content. Verify pagination and stable revision identifiers. Check a leaderboard player's account, recent match and selected build with timestamps, or report the join unavailable. Compare a sample of selected builds with actual purchase events and quantify mismatches, missing events and match-coverage denominator. Check patch boundaries and map version. Record every error and rerun only with sensible backoff. The required empirical evidence and an actual production smoke test are outstanding.

Sources: [OpenAPI](https://api.deadlock-api.com/openapi.json), [API documentation](https://api.deadlock-api.com/docs/), [repository](https://github.com/deadlock-api/deadlock-api), [project README](https://github.com/KaNAshi-K/deadlock-item-codex/blob/main/README.md).

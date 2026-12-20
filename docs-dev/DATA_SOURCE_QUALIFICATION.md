# Data source qualification — preliminary

Status: **INCOMPLETE, empirical recovery performed 2026-12-20 UTC**. The production baseline and three-hero API sample now have execution evidence below. Patch-to-match version attribution, player-level rank, individual-match guide/purchase discrepancy and redistribution rights remain unresolved. The local sandbox process launcher failed with CreateProcessWithLogonW error 3; approved execution outside that sandbox succeeded. Do not treat this sample as complete coverage or authorization to publish third-party data.

## Repository baseline

Remote `main` tree inspected: `docs/` contains a dependency-free browser application and static item JSON; `data/raw.json` and independently written summaries feed `scripts/build_data.py`; `prepare_source_snapshot.py` minimizes a separately obtained export. README states 156 shop items, 895 stat entries, 63 component relationships and build 6913. These are repository claims, not independently run test results. Search/filter/saved items and counter guides exist in the application. The generator hard-codes 156 items and summaries and uses assertions, so patch updates need explicit review. Scaling is reduced to a boolean in the minimized snapshot. Tests include Python baseline hashes, regeneration and relative-path HTTP smoke checks, and Node VM logic tests with DOM/storage stubs; the latter is not visual browser coverage. The Node suite passed in the checkout. The Python suite initially failed on the Windows checkout because runtime files use CRLF while its expected SHA-256 values are LF; an LF-normalized Git archive passed all Python checks.

The remote tree has no checked-in Actions workflow. README describes branch-based Pages deployment as not yet authorized; GitHub reports Pages enabled, but this does not establish what is actually served. The public runtime matches main as measured below; the configured Pages source itself remains unverified. Do not change `docs/` in this phase.

## Documented endpoint inventory

Verdicts below concern readiness for this project, not whether an endpoint exists. CONDITIONAL PASS means some capability is demonstrated or documented but coverage, semantics and rights still require verification; FAIL means the requested dependable output is not yet demonstrated.

| Category | Documented source | Verdict / next evidence |
|---|---|---|
| Playable roster and hero metadata | `/v1/assets/heroes` | CONDITIONAL PASS: verify active/playable flags and version |
| Abilities, upgrades, scaling | hero and ability asset schemas | CONDITIONAL PASS: inspect complete nested values, units and scaling |
| Items and upgrade relationships | `/v1/assets/items` | CONDITIONAL PASS: compare current version and component edges to in-game shop |
| Published builds | `/v1/builds`, individual build endpoint | CONDITIONAL PASS: check pagination, revisions, author and freshness |
| Per-build performance and rank filters | `/v1/analytics/hero-build-stats` | CONDITIONAL PASS: verify counts, selection meaning, rank and time filters |
| Top-ten rankings, current-patch and leaderboard-player builds | builds, analytics and leaderboard | FAIL for release pending coverage, revision and temporal joins; do not infer usage from authorship |
| Item sequence | `/v1/analytics/item-flow-stats`, item permutations, match metadata | CONDITIONAL PASS for aggregate phases only; build-specific sequence unproven |
| Ability order | `/v1/analytics/ability-order-tree`, ability-order-stats | CONDITIONAL PASS: aggregate and selected-build prefixes returned; historical revision association unproven |
| Counters and synergies | hero-counter-stats and hero synergy analytics | CONDITIONAL PASS: observational matchup rates with denominators |
| Leaderboards | `/v1/leaderboard/{region}`, hero variant | CONDITIONAL PASS: verify account identity, region and snapshot time |
| Map | `/v1/assets/map` | CONDITIONAL PASS: verify versions, geometry and content rights |
| Patch and game versions | `/v2/patches`, versioned asset endpoints | CONDITIONAL PASS: establish authoritative timestamp-to-client-version mapping |

OpenAPI describes item flow phases of 0–9, 9–20, 20–30 and 30+ minutes in normal mode. An aggregate transition is not evidence that a selected community build caused a purchase. Leaderboard documentation says Valve updates hourly; this is not a guarantee of API freshness. Analytics queries may return 429/503/504; follow Retry-After, narrow expensive filters and avoid parallel uncached requests. Limits vary by endpoint; consult the live specification.

## Required live qualification

From a working environment, query assets and pick at least three currently playable heroes with different roles; record IDs, request URL and parameters, UTC fetch time, HTTP status, selected non-secret response headers, schema and counts. For each hero query published builds, build stats with and without rank and bounded current-patch filters, item flows and ability-order trees; record top rows and denominators without publishing unlicensed raw content. Verify pagination and stable revision identifiers. Check a leaderboard player's account, recent match and selected build with timestamps, or report the join unavailable. Compare a sample of selected builds with actual purchase events and quantify mismatches, missing events and match-coverage denominator. Check patch boundaries and map version. Record every error and rerun only with sensible backoff. The initial three-hero sample and production smoke test are complete below; the remaining joins, coverage and current-patch checks are outstanding.

Sources: [OpenAPI](https://api.deadlock-api.com/openapi.json), [API documentation](https://api.deadlock-api.com/docs/), [repository](https://github.com/deadlock-api/deadlock-api), [project README](https://github.com/KaNAshi-K/deadlock-item-codex/blob/main/README.md).

## Live recovery evidence

All times UTC. Python 3.11.9 and Node v24.18.0 ran in the approved environment. The exact commands and summarized outputs:

- `python tests/validate.py`: exit 1, `AssertionError: index.html`; Git reports `i/lf w/crlf` for the HTML, CSS and JavaScript. Git blob SHA-256 for HTML is `ccfc44631eaa7b4b4a7b9e96ee2b9cc35bcc6c34508618ac39ed667de82f373a`, checkout SHA-256 `6cbe32dc38f9ffdc54ae56c0268103f7e27a1e38827d48b5c7c9bc69f1d18f03`. A temporary `git -c core.autocrlf=false archive HEAD` extraction followed by the same Python command exited 0: baseline hashes, 156 items, 895 stats, 63 reciprocal edges, regeneration and relative-path HTTP smoke all passed. Checkout was not rewritten.
- `node tests/logic.test.cjs`: exit 0; rendering, search, filters, sorting, 13 guides, item details, upgrade navigation and saved storage passed using the suite's DOM stub.
- `python -m unittest discover -s tests -p test_qualification.py -v`: 4 tests passed. `python scripts/qualification/probe.py --days 7`: exit 0, 22 HTTP requests, all 200. Sanitized request-level timestamps, parameters, counts and flow summaries: [qualification-evidence.json](qualification-evidence.json). Responses were cached outside the repository. No API credentials were used.
- Production HTML, CSS, JS and JSON each returned HTTP 200 and matched `origin/main:docs/<file>` byte for byte; the JSON contained 156 records. A headless Chrome session loaded 156 cards; search for Knockdown returned 1; its detail drawer opened; counter navigation showed 13 guides; Spirit filter returned 49; saved navigation showed 0 in a clean browser profile. These are smoke checks, not full cross-browser or visual coverage. No production files were changed.

The API's `only_active=true` roster returned 44 records; Infernus (1), Vindicta (3) and Dynamo (11) were all selectable and not disabled. Their hero-specific asset endpoints each returned 5 ability records, including melee and four named abilities with upgrade fields. Asset properties are present; complete scaling correctness has not been independently established. The probe window was 2026-12-13 09:00 through 2026-12-20 09:00 UTC, `min_matches=20`, with API default normal game mode and default match modes. It is a seven-day interval, **not** a verified patch. Search used `only_latest=true`, `sort_by=favorites`, descending, `limit=10` and starts 0 and 10; both pages returned 10 for each hero. This does not establish total pages, complete indexing or current popularity.

| Hero | Build rows / returned selected-build matches | Average match badge >=80 rows / matches | Ability prefix nodes | Item-flow baseline matches / players |
|---|---:|---:|---:|---:|
| Infernus | 613 / 313,422 | 39 / 6,588 | 14,210 | 489,290 / 195,833 |
| Vindicta | 464 / 259,346 | 36 / 6,389 | 12,655 | 402,728 / 157,268 |
| Dynamo | 434 / 245,818 | 31 / 4,915 | 11,900 | 395,248 / 149,226 |

Summed build matches exclude builds below the 20-match threshold and any unindexed or otherwise excluded observations. The flow baseline is a different endpoint population; these numbers alone cannot establish selected-build coverage. Individual badge >=80 filters the average badge of both teams, not the chosen player's rank. The flow response gives phase-specific nodes and edges, not an ordered guide-specific transaction history. For example, late-phase reach is 342,275 / 489,290 for Infernus: a selected, surviving subset, not the full baseline.

A separate 09:42 UTC query for Infernus build 256053 returned latest version 311, last updated Unix 1795817403. Its build-filtered ability tree for the same window and `min_matches=1000` returned 39 nodes; one-point prefix 1593133799 had 43,729 matches and 21,970 wins. This confirms a selected-build filter is supported, not that those matches used version 311. The patch feed returned 30 entries; first was a Street Brawl hotfix published 2026-12-20 04:47:53Z, within the sampled window, demonstrating that the seven-day window cannot simply be called current patch. Actual match client-version attribution remains unverified.

The original planning matrix above remains conservative. Ranking-specific outcomes are updated in BUILD_RANKING_FEASIBILITY.md. The requirements for match-event discrepancies, full pagination, comprehensive coverage, individual player rank and professional-player verification remain outstanding.

# Full roster and data qualification

Research snapshot: 2026-12-20 UTC. The [Deadlock API OpenAPI specification](https://api.deadlock-api.com/openapi.json) describes hero records parsed from game-client KV3 assets. It is an unofficial intermediary, not a Valve roster endpoint or independent gameplay verification. The reproducible acquisition is `python -m scripts.data_engine.acquire_roster`; it selects the largest available client version, pins that version for roster and ability requests, makes sequential bounded requests, and writes a normalized content-addressed snapshot **outside the repository**. It promotes a snapshot only after all selected profiles normalize successfully. No raw responses or private profiles are committed. The local private store defaults to the OS temp directory `deadlock-full-roster-private`; `current.json` points to the current snapshot and `previous.json` supports verified fallback.

## Roster and coverage

At 2026-12-20 10:07:11 UTC, source version **6915** returned 65 hero records. Classification below applies to API flags, not independently verified game access:

| API-derived classification | Records | Meaning |
|---|---:|---|
| Selectable, not disabled, no development/testing flag | 42 | Candidate playable roster |
| Selectable, not disabled, development or testing flag set | 2 | Candidate playable with unresolved testing status |
| Not selectable/disabled and development or testing flag set | 20 | Inactive development/testing candidates |
| Other inactive records | 1 | Unclassified; not assumed deprecated |

The `only_active=true` endpoint also returned 44 while two had `in_development=true`, despite its documentation saying in-development heroes are hidden. We therefore retain the underlying flags. There is no reliable API evidence here separating all experimental, unreleased and deprecated records. Do not equate 44 with an authoritative permanent roster size. The version-pinned profile acquisition selected the 44 records marked selectable and not disabled.

| Normalized completeness measure | Result | Interpretation |
|---|---:|---|
| Profiles / ability records | 44 / 223 | Includes 44 melee entries; abilities are not all four player skill slots |
| Portrait / icon reference missing | 0 / 0 | URLs present, not proof of permission or availability |
| Hero description / playstyle missing | 0 / 18 | Source fields only, not verified quality |
| Base-stat records / null values | 1,061 / 0 | Presence does not establish accuracy |
| Base-stat units unrecognized by adapter | 1,061 | The adapter did not find a `unit` field; this is a mapping gap, not proof source units do not exist |
| Ability descriptions missing | 54 / 223 | Includes nonstandard and melee entries |
| Abilities without upgrade arrays | 47 / 223 | Not necessarily a defect; some abilities are not upgradable |
| Upgrade levels lacking `tN_desc` | 158 / 528 | Numeric property-upgrade entries may exist even when text is absent |
| Cooldown field/value absent | 0 / 0 | Presence alone does not prove applicability or correctness |
| Ability records with at least one scaling field | 223 / 223 | Includes non-player abilities; metadata shape only, no calculated results |

Private snapshots include per-hero coverage. The generic synthetic preview contains 44 placeholder records to exercise a roster-sized UI, but its names and IDs do **not** map to actual heroes. Regenerate any synthetic size with `python -m scripts.create_roster_demo --count N`, then `python -m scripts.create_hero_preview --demo`. The UI derives counts from the loaded data and paginates 12 at a time.

## Accuracy, versions and freshness

A limited identity comparison used [Valve developer patch notes dated 2024-06-06](https://forums.playdeadlock.com/threads/06-06-2024-update.4096/): the version-6915 private records contain Infernus/Afterburn, Vindicta/Flight and Dynamo/Quantum Entanglement as named there. These are three historical name checks, **not** confirmation of current stats or gameplay behavior. No same-version in-game comparison, official current roster cross-check or complete authoritative stat reconciliation was possible. The [2024-12-31 developer update](https://forums.playdeadlock.com/threads/12-31-2024-update.52769/) illustrates that cooldowns and scaling change; historical patch values cannot validate version 6915.

Version 6915 was the maximum listed by the API at acquisition; it is not proof of the active game build or the exact patch associated with any match. The source does not establish a guaranteed ingestion/update cadence. On 2026-12-20 10:11 UTC, the version and sampled asset responses advertised `max-age=3600`, `stale-while-revalidate=7200`, `stale-if-error=172800`, weak ETags and no Last-Modified header. The observed `Age` values were 89, 1776 and 259 seconds respectively. Retrieval time is not source generation time, and upstream stale serving means a newly fetched response may be old. Recheck headers on later runs and display version and fetch time separately from freshness.

The private data included several scale-function classes, including single-stat, multi-stat, ability charges, recharge time and tech damage/duration/range. They are retained as source metadata; their semantics and units have not been independently established. The UI never evaluates or presents them as calculated values.

## Rights and usage

| Content | Finding / status |
|---|---|
| Project-created demo code, placeholder names and CSS silhouettes | Synthetic materials created for this project may be reviewed in this PR; hero/game affiliation remains unofficial. |
| API software | The [API repository](https://github.com/deadlock-api/deadlock-api) identifies MIT for its software. This does not grant rights to all returned content or hosted artwork. |
| Valve art, portraits and game descriptions | [Steam Subscriber Agreement §2.D](https://store.steampowered.com/subscriber_agreement/) permits certain non-commercial Fan Art incorporating Valve game content, subject to its terms and third-party rights. Whether the planned site, extracted descriptions and images fall within the grant, and any Deadlock-specific terms, remain unresolved. No blanket permission to redistribute is established. |
| Statistics and normalized metadata | API access is confirmed; permission for systematic caching, derived data, public redistribution and required attribution remains unresolved. Seek written clarification from the operator and rights holders. |
| Community-authored material and trademarks | Separate author/Valve rights and non-endorsement requirements remain unresolved. Do not assume service access grants reuse rights. |

No new source artwork, descriptions or real profiles should be published without clearance. Existing project notices identify Valve and the API; attribution alone is not permission. Valve's video policy is not assumed to license website images or text.

## Validation and release gate

The synthetic full-size preview, private acquisition, automated tests and screenshots are reported in [HERO_CODEX_PROTOTYPE.md](HERO_CODEX_PROTOTYPE.md). The [Linux GitHub Actions run](https://github.com/KaNAshi-K/deadlock-item-codex/actions/runs/50611993896) passed its Python baseline/fixture and JavaScript item/browser steps on commit `c3f8fcd`. This is a private qualification and local usability prototype. Production integration requires source/rights clearance, authoritative current-patch reconciliation, a documented unit/scaling model, accessibility review and explicit release approval.

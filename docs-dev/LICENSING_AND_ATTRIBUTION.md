# Licensing and attribution — preliminary

This is a research record, not a rights clearance. Do not publish additional third-party data or enable new asset use before the owner resolves these questions.

| Subject | Confirmed / observed | Unresolved action |
|---|---|---|
| API software | [Deadlock API repository](https://github.com/deadlock-api/deadlock-api) identifies MIT for its software; comply with its license when using that code. | MIT does not establish a license for Valve game content, data returned by a service, community guides or artworks. |
| API access | [OpenAPI](https://api.deadlock-api.com/openapi.json) documents endpoint-specific anonymous IP limits, optional higher key budgets for some routes, load shedding and Retry-After. It describes itself as a free API. | Confirm present service terms, acceptable scheduled use, caching duration, bulk downloads, public redistribution, hotlinking and any required attribution directly with the operator. Limits and access can change. |
| Community builds | Builds have authors and potentially user-authored text. | Obtain permission or an applicable explicit license for text, structure and attribution; establish revision and removal policy. An API response is not a grant. Linking or using derived metrics also requires review. |
| Valve names and artwork | Existing [project notices](https://github.com/KaNAshi-K/deadlock-item-codex/blob/main/THIRD_PARTY_NOTICES.md) identify Valve ownership and unofficial status; icons are CDN references. | Determine the actual applicable Valve terms for game assets, branding, hotlinking, caching and redistribution. Do not assume a video policy grants website artwork rights. |
| Public cache / data | Repository already contains a minimized data snapshot and compiled item data. | Existing presence is not proof of permission. Seek explicit permission for new raw snapshots, normalized records, derived aggregates, cache retention and public distribution. Review existing release separately. |

Proposed notice, subject to clearance: name the API and link its service, give build authors credit where authorized, identify Valve trademarks and state the site is unofficial and not endorsed. Attribution alone does not grant rights. Record source URLs, dates, permission scope, contact and conditions in an owner-maintained ledger; do not reproduce personal account data unnecessarily.

## Recovery note, 2026-12-20

Live API access succeeded without credentials for the sampled endpoints. This establishes access, not a redistribution license. The qualification probe stores raw responses only in a local temporary cache; the checked-in evidence contains selected field counts and numerical summaries, not full guide text or artwork. Confirm with the API operator and rights holders whether this evidence, future derived statistics, raw caches, guide text, player information and asset display are permitted before any production release. The existing public site and its existing notices were not altered.

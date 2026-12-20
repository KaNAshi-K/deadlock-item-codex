# Publication decision and Item Codex audit

Research 2026-12-20. This is a practical release matrix, not a legal opinion. Existing production remains unchanged; do not treat existing public availability as clearance for new distribution.

| Content | Existing use / source | Decision and unresolved issue |
|---|---|---|
| Gameplay facts and numerical statistics | Existing `data/raw.json` and `docs/items.json` contain API-derived values, identifiers, labels and component relationships pinned to build 6913. | **Review before additional publication.** Facts and expressive text can have different treatment, but database rights, contracts, jurisdictions and source terms may apply. Confirm API redistribution and validate version/accuracy. |
| Original editorial summaries and guides | `data/summaries.txt` supplies independently written summaries; `docs/app.js` contains 13 authored counter guides. | **Conditionally usable** after the owner confirms authorship/rights and factual review. Avoid copying API or wiki text and do not imply unverified recommendations. |
| Extracted game text and stat labels | Minimized item snapshot retains upstream labels and properties; generated item sections display those labels. Future hero records include extracted descriptions and upgrades. | **Permission/scope unresolved.** A public API is not a license to reproduce Valve text. Preserve existing baseline pending owner review; do not add extracted text. |
| Valve artwork and CDN links | Existing items reference `assets-bucket.deadlock-api.com` icons rather than bundling the files. | **Permission and hotlink terms unresolved.** Hotlinking displays and causes requests for assets even without bundling. Confirm Valve and CDN terms, caching, attribution and removal requirements. New hero art stays private. |
| Community-authored guides/builds | Not newly included in this preview. | **Permission unresolved:** author content, attribution, revision, takedown and platform terms need review. |
| Synthetic UI/fixtures | Integrated shell and synthetic hero profiles are project-created; existing item module loads its already checked-in data. | **Usable for local review**, subject to existing item-data audit. No synthetic gameplay claims are displayed as real. |

[Steam Subscriber Agreement §2.D](https://store.steampowered.com/subscriber_agreement/) permits certain non-commercial Fan Art incorporating Valve game content under its terms and subject to third-party rights; whether this website, extracted text and asset use qualify, and whether Deadlock-specific terms apply, is unresolved. The [Deadlock API software license](https://github.com/deadlock-api/deadlock-api/blob/master/LICENSE) is MIT for the software, not an explicit license for all returned data or Valve/community content. The [OpenAPI](https://api.deadlock-api.com/openapi.json) documents rate limits and provides a Discord contact, but we did not find an explicit comprehensive redistribution and attribution grant.

For context, [Deadlocker](https://www.deadlocker.gg/api) identifies Deadlock API as its data source and the API CDN for artwork; [Deadlock Statistics](https://deadlockstatistics.com/) attributes data to Deadlock API; [Lockdex](https://lockdex.io/privacy) says its match statistics are aggregated from that API. These are their stated practices, not evidence that this project has permission, and we have not inferred any private agreement.

## Unsent permission requests

**API operator — proposed channel:** the Discord contact in the [OpenAPI documentation](https://api.deadlock-api.com/docs/). Draft, not sent:

> We maintain a non-commercial static Deadlock fan reference. May we cache, normalize and publicly redistribute item and hero metadata and derived aggregate statistics obtained from your API? Are there restrictions on snapshots, retention, GitHub Pages/CDN hosting, update frequency, icon hotlinking, attribution wording, user-created build content or removal requests? Does permission extend to assets supplied by Valve or third parties? Please identify any separate terms and rights holders.

**Valve/Deadlock team — proposed routing:** [Steam Support](https://help.steampowered.com/) or an official Deadlock feedback channel, asking to be directed to the appropriate permissions contact. Draft, not sent:

> We maintain an unofficial, non-commercial Deadlock reference. Does Valve permit us to display and cache game item/hero names, numerical statistics, ability descriptions and artwork on a public static fan website, including CDN-hosted images? Are there Deadlock-specific restrictions, attribution, versioning, distribution or takedown conditions? If another team handles these requests, please direct us to the appropriate contact.

Contact individual build authors separately for any community-authored text or illustrations. Neither draft has been sent; owner review and explicit instruction are needed before messaging anyone.

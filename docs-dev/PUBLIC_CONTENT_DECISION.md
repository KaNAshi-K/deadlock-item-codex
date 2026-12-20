# Existing public content — owner decision record (pending)

The existing GitHub Pages Item Codex is already public. The 2026-12-20 audit found the four runtime files matched `main/docs`; 156 item icon references pointed to the API asset CDN. Public availability, an attribution notice or the API software's MIT license does not itself establish permission for game content, data, database rights or asset hotlinking. This is a risk and decision record, not legal advice or a conclusion that a particular use is unlawful. No production changes or external messages are authorized by this document.

| Existing content | Evidence | Owner decision needed |
|---|---|---|
| `docs/items.json`, `data/raw.json`: item names, labels, values, identifiers, relationships | API-derived snapshot pinned to build 6913; exact source and current-client accuracy not fully qualified | Confirm acceptable continued use, caching/redistribution terms, retention, update and removal policy; review factual accuracy separately. |
| 156 icon references to API CDN | Images are hotlinked, not bundled; users' browsers contact the third party | Confirm Valve and CDN/operator scope, hotlinking, caching, attribution, privacy and takedown requirements. |
| Existing item summaries and 13 counter guides | Project records describe the summaries and guides as editorial | Owner confirms authorship, rights and current factual review; assess whether any source text was incorporated. |
| Names, stat labels and trademarks | Existing output includes Valve-associated terminology | Clarify Valve-specific terms, use of game text and branding, non-endorsement and any removal requirements. |
| Community-authored guides, author information and observed statistics | Not newly published by the local prototypes | Separate author/operator and privacy review before new use; verify attribution, revision, consent and removal requirements. |

## Options for owner review

1. Continue the existing site unchanged while documenting the unresolved risks and seeking written clarification; do not expand content meanwhile.
2. Prepare a reduced-content candidate that retains only owner-cleared material and locally authored placeholders, with a reversible rollback plan. Review the actual diff before any publication decision.
3. Prepare a temporary restriction or withdrawal of disputed content while clarification is pending, with a documented recovery and communication plan.

These are choices for the owner, not recommendations that a specific legal outcome is certain. This phase implements none of them and does not change `docs/` or Pages settings.

## Permission-request drafts — not sent

**API operator**, via the contact listed in its documentation:

> We maintain a non-commercial Deadlock reference that already displays item values, names, labels and CDN-hosted icons from the API. May we continue to display, cache and redistribute these existing materials? What terms apply to retention, refresh frequency, derived data, icon hotlinking, attribution and takedown? Does your permission cover Valve or community-authored materials, or should we contact those rights holders separately?

**Valve / Deadlock team**, routed through an official support or feedback channel:

> We maintain an unofficial, non-commercial Deadlock reference that currently displays item names, numerical values, game-derived labels and externally hosted item icons. What terms apply to continued display, caching and redistribution, including attribution, branding and removal? Are there Deadlock-specific restrictions or a more appropriate permissions contact?

**Community authors**, if future features use their content:

> May we display or link your build content, including its revisions and attribution, in an unofficial reference? Please identify any restrictions and how you would like corrections or removal requests handled.

These drafts require owner review and explicit instruction before sending. See [PUBLICATION_DECISION.md](PUBLICATION_DECISION.md) and [LICENSING_AND_ATTRIBUTION.md](LICENSING_AND_ATTRIBUTION.md) for prior research; the API software license does not extend automatically to returned content.

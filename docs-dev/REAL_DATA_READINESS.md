# Stage 4A data integration readiness

| Surface | Offline evidence | Remaining gate |
| --- | --- | --- |
| Hero Encyclopedia | Verified cached roster and tracking stores both report build 6915, retrieved December 20, 2026 at 10:07 UTC. Each has 44 profiles with stats and abilities, 223 ability records and 176 records with upgrades. Neither passed the 24-hour retrieval threshold. | Upgrade presence does not establish completeness. Verify playable roster, stat units, scaling and current client build. Artwork and extracted descriptions require separate review. |
| Item Encyclopedia | No item records in the verified tracking snapshot or roster. Existing legacy catalog is pinned to 6913. | Obtain a qualified same-version item snapshot with provenance and check reciprocal relationships and prices against the client. |
| Build Lab | Existing beta remains usable with fictional data, its own storage and portable identifiers. Offline adapter checks both source versions and rejects missing relationship targets. | Real catalog, slot and duplicate rules, upgrade purchase behavior, ability prerequisites and point costs remain open. No real builds are imported or migrated. |
| Publication | Real adapter is in memory only and requires explicit permission confirmation. | Confirm applicable restricted use and asset/text rights. The beta packager has no real-data input route. |
| Visual integration | Homepage and information pages remain unstyled. | Future visual integration task. |

Run offline with Python from the repository root:

    python -m scripts.data_engine.integration_readiness roster <private-roster-store>
    python -m scripts.data_engine.integration_readiness tracking <private-pipeline-snapshots>

Use the existing synthetic integrated preview while the real gate is closed. The adapter returns catalog-shaped data for future consumers. The existing browser modules still need explicit real-mode wiring, restricted local serving, separate real-mode storage and a portable version migration policy. The current Hero and Build Lab frontends deliberately reject non-demo input. The private adapter omits portrait and icon references; its private text is still subject to the source access conditions.

Existing qualification identifies /v1/assets/client-versions, /v1/assets/heroes, /v1/assets/items and /v1/assets/items/by-hero-id/{id} as candidate endpoints after access review. Ability-order analytics is observational and cannot establish progression rules. No endpoint was called during this phase. Retrieval timestamps do not establish upstream freshness or current patch attribution.

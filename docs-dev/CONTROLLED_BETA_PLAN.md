# Controlled beta preparation — owner review required

The current GitHub Pages site already publishes the 156-item catalog; its rights and accuracy risks are recorded in [PUBLIC_CONTENT_DECISION.md](PUBLIC_CONTENT_DECISION.md). This change does not alter it. The separate beta information builder creates an **unpublished local preview**, not an authorized public artifact. The owner confirmed `kanashiux@gmail.com` for contact and removal requests. No messages have been sent.

## Source and feature eligibility

| Source / content | Features affected | Eligibility and gate |
| --- | --- | --- |
| Project-authored beta information pages | About, attribution, contact, removal | Prepared for owner review; no third-party dataset. Do not deploy without owner approval. |
| Existing API-derived item values, names, relationships and extracted descriptions | Items, Build Lab, advisor, learning, calculators | Excluded. Factual claims, selection/compilation, extracted text and database rights are distinct; current client accuracy and redistribution scope require review. Existing public catalog remains an outstanding owner decision. |
| Valve artwork, icons, extracted assets and trademarks | Items, heroes, map, branding | Excluded from the beta bundle pending scope-specific authorization and branding review. Non-commercial fan-art provisions do not automatically authorize distribution of extracted assets. |
| Synthetic hero profiles, map geometry and analytics | Heroes, map, rankings, meta, ability planning | Excluded pending feature-specific review, labeling and dependencies; synthetic labels alone do not authorize a feature or its dependent data. |
| API-derived aggregate statistics and patch data | Rankings, meta, counters | Excluded pending source and underlying-content permissions, provenance, sample coverage, revision and patch qualification. Aggregate computation does not establish publication rights. |
| Community-created builds and authorship | Build Lab, rankings | Excluded pending author and platform permissions, privacy, revision and attribution review. |
| Original editorial recommendations | Advisor and learning | Excluded pending owner authorship and source review, accuracy checks and clearance of item dependencies. |

## Current primary terms reviewed

- [Deadlock API documentation](https://api.deadlock-api.com/docs/) describes service usage and backoff; public access is not a blanket content redistribution license. Confirm per-endpoint terms, caching, attribution, and third-party rights with the operator before acquisition or publication.
- [Deadlock API software license](https://github.com/deadlock-api/deadlock-api/blob/master/LICENSE) is MIT for the licensed software and requires preservation of its notice; it does not establish rights in Valve or community content returned by the service.
- The [Steam Subscriber Agreement](https://store.steampowered.com/subscriber_agreement/) contains a non-commercial fan-art permission subject to its scope and terms, and separately restricts other use of Valve content. Applicability to any particular dataset or asset is unresolved.
- [Valve's video policy](https://store.steampowered.com/video_policy) concerns videos and states that separately distributing game assets is not permitted under that policy. It is not a general website-data license.

## Artifact and removal procedure

`python -m scripts.build_beta_info --output <new-external-path> --enable about --enable attribution --enable contact --enable removal` creates an isolated, local-only information preview. Each information page is independently switched; all gameplay feature names fail closed. No existing runtime, source dataset, external asset or user storage is copied. Review source, links, output inventory and byte contents before any later owner-authorized publication. The owner must explicitly approve a future release configuration and hosting action.

For disputed material: record the request and affected versions privately; disable the relevant source and dependent feature, rebuild into a fresh directory, inspect the entire artifact for the disputed data and external references, verify navigation and user-data implications, and preserve a private audit record. Under a separately authorized deployment process, replace the public artifact, invalidate relevant caches, verify live bytes and notify the requester only with explicit authorization. A takedown procedure does not establish permission. Retain prior artifacts privately only as legally appropriate; do not restore a disputed release as rollback.

## Next gates

Resolve rights per dataset, check actual client values and patch mapping, complete Firefox/Safari and assistive-technology testing, real zoom/reflow, performance and security reviews. Add a gameplay feature only after its full dependency graph is allowlisted and tested with permitted data; switching navigation alone is not data isolation. No permission inquiries or acquisition are authorized by this plan.

# Patch and meta tracking foundation

The integrated Patch & Meta preview is entirely fictional: version labels, reported patch labels, observations and changes are synthetic. It displays source and retrieval time, a local-clock freshness indicator, observation window and unqualified coverage. The demo generator `python -m scripts.generate_meta_demo` uses the existing normalizer and ranking engine; it accepts no real-data input and calls the separate synthetic publication boundary.

`scripts.data_engine.tracking` compares validated normalized snapshots. It reports source-version changes independently of a **reported** patch ID change. A different reported ID is not proof that the patch caused any snapshot or match change; absent IDs or incompatible sources remain unknown. Hero, ability and item counts describe differences between snapshots, not confirmed game changes. Missing item collections remain unknown, not empty. Statistical rows are compared only when source, exact observation window, badge filter, build revision and match-patch indicator are known and equal. Otherwise they are marked incomparable. Coverage and selection bias are not inferred.

## Private refresh and history

The standalone command consumes a local, normalized engine snapshot (the same `schema_version`, `provenance`, `heroes` and `build_stats` shape accepted by `scripts.data_engine.report.validate_snapshot`, with optional `source_version`, `reported_patch: {id, source}` and `items`):

```text
python -m scripts.data_engine.refresh_tracking --input <private-normalized.json> --store <external-private-directory> --as-of <UTC-timestamp> --max-age-seconds 86400
python -m scripts.data_engine.refresh_tracking --history --store <external-private-directory>
```

The existing acquisition and normalization tools run independently; this command does not make network requests or equate an asset version to a patch. An acquisition roster snapshot requires adaptation to the normalized tracking shape; unavailable item, patch and build-stat information must not be invented. Store paths inside the repository are rejected. Validate and freshness-check the entire input before updating; stale, malformed, future-dated or out-of-order input leaves pointers untouched. The content-addressed store uses atomic promotion and verified last-known-good fallback. Each newly promoted snapshot links the previous checksum; `--history` follows only verified links, reports a partial chain if a blob is missing or corrupt, and ignores unpromoted orphan files. Repeated identical inputs do not create new versions. Initial historical snapshots without links cannot be reconstructed as a verified chain.

Real snapshots, detailed diffs and reports remain private and outside Git and CI artifacts. The current API evidence does not establish revision-to-match linkage, a patch boundary, complete coverage or redistribution rights. No public real-data refresh or automated publication is enabled. Validate client versions and licensing independently before any release.

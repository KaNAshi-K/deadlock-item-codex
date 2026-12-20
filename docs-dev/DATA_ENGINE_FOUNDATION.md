# Data engine foundation — offline prototype

The engine is separate from the deployed `docs/` site. It does not update the website, schedule jobs, create rankings or publish snapshots. All example records are deliberately **synthetic**, apart from the three hero names and IDs used to identify the target scope. Ability IDs, descriptions, statistics, build IDs and match counts in the examples are invented test data, not game claims.

## Run offline

From the repository root, using Python 3.11+ with no third-party packages:

```powershell
python -m scripts.data_engine --input tests/fixtures/synthetic_engine.json --store "$env:TEMP\deadlock-engine-example" --as-of 2026-01-03T00:00:00Z
python -m unittest discover -s tests -p "test_*.py" -v
python tests/validate.py
node tests/logic.test.cjs
```

On Linux replace the store argument with e.g. `/tmp/deadlock-engine-example`. Cache and snapshot directories must be outside this repository because real upstream responses and derivatives are not cleared for public redistribution. The CLI reads a local API-shaped JSON bundle: provenance, a UTC observation window, hero records with hero-specific ability arrays, and build-stat rows. For an authorized private export use the same structure as the synthetic fixture; the CLI does not collect it automatically. The 4A probe remains separate and can collect private raw data into the OS temporary directory; it is not an ingestion or publishing pipeline.

The CLI prints a human-readable report followed by a single JSON report. It writes canonical sorted UTF-8 JSON snapshots named by SHA-256, with `current.json` and `previous.json` pointers in the private store. The digest includes provenance and timestamps. Freshness uses the explicit `--as-of` UTC time and `--max-age-seconds` (default 86400); if omitted it is explicitly unassessed. Two identical inputs, times and previous states produce identical results. Report differences compare hero records, not a causal explanation of changes. [Synthetic snapshot](examples/synthetic-snapshot.json), [human report](examples/synthetic-report.txt), and [JSON report](examples/synthetic-report.json) were generated from the fixture.

## Modules and boundaries

- `http.py` limits requests to the API's HTTPS host and `/v1/` paths, rejects query credentials, supports bounded retries and `Retry-After`, and fails rather than retrying earlier than a long server-requested wait. Pagination is bounded; hitting the cap before a short final page raises an error rather than declaring completion. No concurrent requests or automatic scheduled collection are enabled.
- `cache.py` stores private, checksummed JSON envelopes using atomic replacement; corruption, expired entries and future-dated entries are misses. Cache age is controlled by callers. API headers/HTTP retrieval timestamps are not yet attached automatically to normalized records; the caller must supply accurate provenance.
- `normalize.py` validates stable positive IDs, ability names and optional descriptions, enumerates ordered upgrade levels, retains property values, units and scale-function representations, and rejects incompatible structures. It does not evaluate formulas or sanitize upstream HTML descriptions for rendering. Hero payloads are normalized from the hero and `/v1/assets/items/by-hero-id/{id}` responses; upstream optional and unknown fields are not necessarily retained.
- Build records preserve counts, sample size, observation interval, source, UTC retrieval time and **match-average** badge threshold. `revision` and `patch` are explicitly null: neither is inferred from a current guide or a date range. No ranking is generated.
- `snapshot.py` validates before writing, hashes canonical bytes, atomically writes snapshot and pointers, and falls back to the previous verified snapshot if the current one is corrupt. It is designed for a single writer on a local filesystem; no multi-process locking or remote storage durability guarantee is implemented. A failed validation or write must not promote the candidate; offline tests exercise these cases.
- `report.py` emits the same data in human and JSON form, tracks changes by hero ID and requires supplied UTC time for deterministic freshness. It is not a comprehensive schema-drift detector or an alerting service.

## Cross-platform baseline policy

`tests/validate.py` canonicalizes CRLF to LF only for the three text runtime files before comparing against the existing fixed SHA-256 baseline; lone carriage returns and every other content change fail. `items.json` remains byte-exact. The checkout may contain the normal root `.git` directory, but nested Git metadata, `.env`, and `.openai` remain prohibited in project files. Use `python tests/validate.py --published-dir PATH` against a separately downloaded set of four production files to compare their actual bytes to the exact baseline hashes without normalization. The ordinary local HTTP test still compares the served bytes to the checkout bytes. The fixture suite exercises LF, CRLF and unexpected line endings; this run was performed on Windows, not on a Linux host.

## Readiness and validation

On 2026-12-20 the Python baseline suite, Node logic suite and 12 offline qualification/engine tests passed on Windows. The separate exact-byte check fetched the production HTML, CSS, JS and JSON with HTTP 200 and passed. An offline run against private cached API responses normalized five ability records for each of Infernus, Vindicta and Dynamo; no content from those payloads is included in the sample. Two fresh synthetic stores produced the same snapshot digest and reports. The fixture tests cover malformed/missing data, changed schema, pagination caps, 429/503 and retry exhaustion, cache corruption, failed updates, fallback and both line endings.

**Conditional readiness:** the engine is a local foundation for further private experimentation. It does not establish accuracy of scaling formulas, completeness of real ability schemas, match inclusion, patch attribution, individual player rank, historical guide revisions or publication rights. There is no production deployment or automatic refresh. Test Linux on a real runner, validate full live schemas and acquisition provenance, address multi-writer locking and obtain rights before production integration. The existing GitHub Pages site can continue serving its unchanged static `docs/` directory.

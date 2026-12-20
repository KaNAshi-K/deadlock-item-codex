# Independent private data pipeline

This standard-library Python pipeline connects the existing roster acquisition, hero/profile normalization, build-stat normalization, validation, ranking suppression, tracking snapshots, verified backups and recovery. It does not publish data, deploy, use an AI runtime or require a paid service. Real records, derived reports and backups must remain outside Git and CI artifacts. API and Valve redistribution rights, match coverage, build revisions and patch-to-match attribution remain unresolved.

## Run locally

From the repository root, an offline synthetic exercise (the output directory must be outside the repository):

```powershell
python -m scripts.data_engine.pipeline refresh --bundle tests/fixtures/synthetic_engine.json --root "$env:LOCALAPPDATA\DeadlockCodex\pipeline-demo" --as-of 2026-01-04T00:00:00Z --max-age-seconds 2592000
```

The `--as-of` override is for deterministic historical tests; normal operation should omit it so freshness is checked against the current UTC clock. The root defaults to the persistent OS private-data location plus `pipeline`; `DEADLOCK_CODEX_DATA_DIR` can override the private base. The pipeline rejects roots inside or above the repository. Repository inputs are limited to pinned synthetic fixtures; real input files must be outside the repository.

For an already acquired private roster:

```powershell
python -m scripts.data_engine.pipeline refresh --roster-store "$env:LOCALAPPDATA\DeadlockCodex\private-data\roster" --root "$env:LOCALAPPDATA\DeadlockCodex\private-data\pipeline"
```

Optionally pass `--stats <private-file>`, `--items <private-file>` and `--patch-metadata <private-file>`. A refresh accepts one explicitly scoped statistics window and badge filter at a time. Statistics input has `provenance` (`source`, `retrieved_at_utc`), `window` (`start_utc`, `end_utc`, explicit `match_average_badge_min`, with `null` meaning unfiltered), and API-shaped `build_stats`. Item input has `provenance` (`source`, `retrieved_at_utc`, `source_version`) and `records`; its explicit source version must equal the roster version. Patch metadata has `id`, `source`, `retrieved_at_utc`. Missing sources remain unknown; a supplied patch ID is merely a reported feed value, never a match-patch or causal attribution. Build revision and match patch stay unknown for API-shaped statistics. All real ranking rows are suppressed by the existing unqualified ranking gate; no top-ten output is published or inferred.

Each retrieval timestamp and statistics window end must be no older than `--max-age-seconds` (default 86,400) and not in the future. This is **retrieval/window age only**: upstream generation time and cache age are unknown and remain marked unknown. It does not establish that the API represents the current client. The private snapshot contains source provenance, unknown indicators and normalized records. `last-report.json` contains counts, times, version, observation windows, status, snapshot identifiers and exclusion summaries, not raw records; it is still private.

## Optional live acquisition and rate limits

No live request was made for Phase 12D. Previously acquired private inputs were used. Live roster acquisition is an explicit opt-in only after the operator has independently confirmed applicable current access terms, rate limits and permission:

```powershell
python -m scripts.data_engine.pipeline refresh --live-roster --confirm-api-terms --root "$env:LOCALAPPDATA\DeadlockCodex\private-data\pipeline"
```

`--confirm-api-terms` records an operator acknowledgement; it does not itself grant or verify permission. The existing anonymous API client is used without credentials. The pipeline permits at most 150 logical requests per acquisition, spaces them by at least one second, and the existing client allows at most three attempts each. It honors `Retry-After`, aborts if the requested delay exceeds 60 seconds, and handles 429, 500, 502, 503, 504 and network failures with bounded retries; 429 uses at least one second of backoff. These local limits are not a guarantee of upstream compliance: recheck the service's current terms before any live run. Statistics, item data and patch metadata are not fetched automatically by this command.

## Lock, backup and recovery

A per-root atomic exclusive lock covers acquisition, normalization, snapshot promotion, backup and optional retention. A second writer fails immediately. The lock is for this pipeline root on a local filesystem; separately invoked older acquisition scripts and external tools are not coordinated by it. A crash may leave `pipeline.lock`: investigate the recorded PID and process identity, verify no writer is active, then remove the stale lock manually. Do not clear an active lock or rely on PID alone.

Validated snapshots use the existing checksum-linked, atomic current/previous store. Invalid, stale or failed acquisition leaves the last known good snapshot available; a corrupted current pointer falls back to the previous verified snapshot. After promotion, a verified backup is created under `backups/<snapshot-sha256>`; `last-report.json` reports `ok`, `failed`, or `partial`. `partial` means promotion occurred but a later backup/retention operation failed: do not assume a fresh backup exists, inspect the store and retry. A report-write failure itself may leave a promoted snapshot; inspect the current pointer and backups before retrying.

Restore is deliberately non-destructive and requires a **new, separate external directory**:

```powershell
python -m scripts.data_engine.pipeline restore --root "$env:LOCALAPPDATA\DeadlockCodex\private-data\pipeline" --backup <snapshot-sha256> --output "$env:LOCALAPPDATA\DeadlockCodex\restored-pipeline-snapshots"
```

The complete linked chain and checksums are verified before restoring; an incomplete or corrupt backup is rejected. Inspect the restored data before changing any operational configuration. Backups are retained indefinitely by default. `--retain-backups N` is an explicit opt-in to delete older **verified pipeline backup directories**, keeping at least two including the current one. Candidate directories, file names and resolved paths are validated; unexpected contents abort pruning. A filesystem error can interrupt pruning, so inspect `partial` results. Backup copies currently include all snapshot blobs in each backup and can grow substantially. They reside on the same filesystem unless the operator makes an independently verified, access-controlled off-device copy; this code does not perform off-device backup or enforce Windows ACLs.

## Optional Windows scheduling

No scheduled task is installed by this phase. After the owner confirms the source permissions, data location, account ACLs and refresh cadence, Windows Task Scheduler can run the same offline command under the same user account. Set **Program/script** to the absolute path of the intended `python.exe`, **Start in** to the repository root, and **Arguments** to `-m scripts.data_engine.pipeline refresh --roster-store "<absolute-private-roster-store>" --root "<absolute-private-pipeline-root>"`. Do not put credentials in the task or arguments. Schedule acquisition separately only when explicitly permitted; an unchanged source will eventually fail freshness checks. Configure local monitoring of exit status and the private report; no service, alerting endpoint or AI dependency is provided.

## Executed evidence and limitations

Synthetic tests cover success, explicit metadata, mismatched versions, stale/malformed input, network and 429/504 retry failures, concurrent writers, stale locks, partial backup failure, verified restore, corrupted history, fallback and explicit retention. A private offline run reused an earlier roster and cached statistics sample; all statistic rows were suppressed as unqualified, the backup verified, and patch attribution and upstream freshness remained unknown. No new API request or public data output was made. Cache files in that historical sample lack an independent integrity envelope. Full real-world source validation, licensing, off-device backups, telemetry and production publishing remain separate gates.

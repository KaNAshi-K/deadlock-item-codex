# Functional beta candidate — local only

This candidate is not authorized for publication. It reuses project code with generated fictional items and an empty synthetic hero list. No API content, existing item catalog, extracted artwork or private snapshots are included. Builds created here use separate `deadlock-beta-demo-builds-*` storage and a distinct synthetic portable catalog; existing planner saves are not migrated or overwritten. The three demo items, categories, prices and calculations do not represent actual gameplay.

| Switch | Candidate status | Dependencies and publication gates |
| --- | --- | --- |
| `about`, `attribution`, `contact`, `removal` | Local review | Owner-confirmed contact; owner approval before publication. |
| `build-lab` | Functional synthetic preview | Three fictional items; no actual hero or item records; unverified game rules remain labeled. |
| `sharing` | Functional with Build Lab | Requires `build-lab`; disabling omits portable scripts and sharing controls. Demo format is intentionally incompatible with the real catalog. |
| `combat` | Manual hypothetical arithmetic | Includes only the minimal synthetic catalog and isolated storage adapter needed for optional context; no real mechanics claim. |
| `learn` | One original editorial article | No unqualified guides or links to disabled modules. |
| Items, Heroes, Rankings, Advisor, Meta, Map | Blocked | Rights, correctness and dependency qualification remain open; their module files and datasets are not included. |

## Build and verification

Run from the repository root with all runtime files matching the staged Git index:

```text
python -m scripts.build_functional_beta --output <new-external-path> --enable about --enable attribution --enable contact --enable removal --enable build-lab --enable sharing --enable combat --enable learn
python -m scripts.build_functional_beta --output <new-external-path> --enable about --enable attribution --enable contact --enable removal --enable build-lab --enable sharing --enable combat --enable learn --verify
python -m http.server 8768 --bind 127.0.0.1 --directory <external-parent>
```

Open the candidate directory under localhost. Omit a feature switch to remove its module and data except for explicitly shared synthetic dependencies; unknown switches and sharing without Build Lab fail before writing. Artifact verification compares all paths, bytes and manifest against staged sources and deterministic transforms. This verifies consistency, not licensing or production authorization.

For rollback, record the SHA-256 of `manifest.json` separately after current-source verification and preserve the candidate unchanged. Later use `--verify-sealed <digest>` on that retained directory. The seal detects changes only if the digest is stored independently and trusted; it does not establish authorship, rights or validate a deployed rollback. Never restore an artifact containing disputed content. No hosting or release procedure is executed here.

## Remaining gates

Gameplay accuracy and client/patch mapping, actual item and community content rights, comprehensive accessibility including assistive technology and actual zoom, Firefox/Safari testing, real-device performance, and a separately authorized deployment and rollback process remain open. Existing `docs/` and its published content remain unchanged and subject to the owner decision in PUBLIC_CONTENT_DECISION.md. Do not treat this synthetic candidate or a takedown policy as authorization to publish real data.

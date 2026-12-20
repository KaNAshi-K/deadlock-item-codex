# Deadlock Item Codex

Independent, unofficial reference for Deadlock's standard shop. The static application contains 156 items, 895 numerical stat entries, 63 component relationships, and 13 situational counter guides. Data is pinned to game build 6913, checked on 2026-12-19. It is not a live patch feed.

## Local review (Windows)

1. Extract the review archive. Open a terminal inside the `deadlock-item-codex` folder.
2. Run `py -m http.server 8000 --bind 127.0.0.1 --directory docs` (or use `python` in place of `py`).
3. Open http://127.0.0.1:8000/ in a browser.
4. Stop the local server with Ctrl+C.

Opening index.html directly using file:// may block the JSON fetch; use the local HTTP server instead. No npm install or ChatGPT account is required to run it.

## Project structure

- `docs/`: deployable static website (HTML, CSS, JavaScript, compiled JSON, .nojekyll).
- `data/`: minimal source snapshot and independently written summaries.
- `scripts/`: Python tools for preparing the snapshot and building the database.
- `tests/`: dependency-free local checks.

## Regenerate and test

From the repository root:

```
python scripts/build_data.py
python tests/validate.py
node tests/logic.test.cjs
```

Python is required only for maintenance/preview/testing; Node.js is required only for the optional JavaScript logic tests. The runtime is browser-only.

When a new patch lands, retrieve the new source snapshot independently from Deadlock API, then run `python scripts/prepare_source_snapshot.py PATH_TO_FULL_API_EXPORT`. Review additions, removals, rebalances, item names, summaries and counter guide names before updating the fixed 156-item validation expectations and build number. Do not label a new patch current until it has been verified.

## GitHub Pages status and release

The existing Item Codex is publicly served at https://kanashi-k.github.io/deadlock-item-codex/ from `main/docs`. The Phase 12A audit verified the four production runtime files against main on 2026-12-20. The integrated platform previews live outside `docs/` and are not part of that site. Existing publication does not establish rights clearance; item data, labels and icon hotlinking remain under owner review.

Do not treat this repository update as approval to deploy new features. A future release needs a reviewed, allowlisted static artifact, source and rights decisions, validation, rollback and explicit owner authorization. Changes merged to `main/docs` can affect the live site.

## External dependencies and privacy

Items are loaded from the included local items.json. Icons use the Deadlock API asset CDN and fonts use Google Fonts. Item/source/wiki hyperlinks are optional reference links. If the icon CDN is unavailable, existing text-initial fallbacks are used. Local saved items belong to the browser's origin; favorites from the original private site will not transfer automatically.

See THIRD_PARTY_NOTICES.md and LICENSE-REVIEW.md before website deployment. The original source and existing private website have not been modified.

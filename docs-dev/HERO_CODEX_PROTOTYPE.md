# Hero Codex — local prototype

This work is based on the Phase 4A/4B branch and depends on draft [PR #1](https://github.com/KaNAshi-K/deadlock-item-codex/pull/1). It does not modify `docs/`, deploy a site, or merge either pull request. Hero Codex is a separate preview under `hero-preview/`; it reuses the existing stylesheet and links back to the unchanged item encyclopedia. It adds no storage or duplicate persistence layer. The item link is a general encyclopedia link: no hero-specific item recommendation or relationship has been established.

## Preview and checks

From the repository root, start a local server that exposes the parent directory:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory ..
```

Open `http://127.0.0.1:8765/deadlock-item-codex/hero-preview/`. The parent directory must be named `deadlock-item-codex` for this exact path; otherwise use the checkout directory name. Relative links work under that project subdirectory. This preview is outside the production Pages `docs/` directory; deploying it would require a separately reviewed packaging and rights decision.

```powershell
python -m scripts.create_hero_preview --demo
python -m unittest discover -s tests -p "test_*.py" -v
python tests/validate.py
node tests/logic.test.cjs
node tests/hero_browser.test.cjs
```

The browser test expects the server above and Chrome at the default Windows location; set `CHROME_PATH` and optionally `HERO_PREVIEW_URL` to override. Set `HERO_SCREENSHOT_DIR` to an existing directory to capture screenshots. Chrome DevTools is used locally without third-party packages. On Linux, use `python3`, a Chrome executable such as `/usr/bin/google-chrome`, and the same relative preview path. The Python standard-library code and browser test are designed to be portable, but this phase was executed on Windows only; a real Linux run remains outstanding.

## Data and rights

The API roster previously returned Infernus (1), Vindicta (3), and Dynamo (11) as selectable. This phase processed the private cached hero and ability responses with `scripts.data_engine.hero_profile.profile`: each profile had five ability records, 24 base-stat fields and both portrait and icon references. Those private normalized records were written outside the repository in the operating system temporary directory `deadlock-hero-codex-private/profiles.json`; source version is **unknown**. Roster and ability retrieval times are recorded separately. They are private working records, not a cleared public dataset or a claim that every stat, scaling formula or description has been independently verified in game.

`tests/fixtures/hero_demo.json` and `hero-preview/heroes.json` contain synthetic values, fictional ability IDs and placeholder descriptions. Hero names and IDs are used solely to identify the three previously observed roster entries. The preview labels this as demo content and displays unknown gameplay values. Generic silhouette cards are locally drawn CSS, not Valve portraits. Live CDN portrait/icon references are retained only in private normalized records and are intentionally not rendered or fetched. The interface accepts only `demo: true` data. A private profile export is not a public release or a license grant.

The adapter preserves source descriptions, optional role/playstyle, portrait and icon references, starting-stat values and units where present, ability descriptions, upgrade descriptions, cooldown fields, and scaling metadata. Missing data remains null. Scaling formulas are not evaluated. For security the UI inserts content as text and does not render embedded source HTML. To prevent accidental public output, `scripts.create_hero_preview` only permits the checked-in synthetic fixture to write `hero-preview/heroes.json`; other exports must be outside the repository. Manual Git review remains necessary; this guard is not a rights-management system.

Valve and community content rights, API data redistribution, artwork caching/hotlinking and any required attribution remain unresolved; see [LICENSING_AND_ATTRIBUTION.md](LICENSING_AND_ATTRIBUTION.md). Do not replace the demo dataset with real API content, enable external artwork, or deploy before permissions and source/version verification are complete.

## Verification and next steps

On Windows, 16 Python tests, the existing item baseline validator, and existing Node item tests passed. Headless Chrome exercised the project-subdirectory path at 1440×1000 and 390×844: three cards, Vindicta search, selection, detail and upgrade display, unknown cooldowns, uncalculated scaling, missing data, invalid-record omission and the relative item link. There was no horizontal overflow at either tested viewport. [Desktop screenshot](screenshots/hero-desktop.png) and [mobile screenshot](screenshots/hero-mobile.png) show only synthetic data. Responsive behavior at other sizes, accessibility audits and a Linux-host browser run remain to be tested.

To expand to the full live roster, resolve data and artwork rights; establish a versioned, complete schema and authoritative timestamps; handle upstream HTML and scaling carefully; provide reliable source freshness and last-known-good fallbacks; test keyboard/screen-reader behavior, different viewports and Linux; and integrate navigation and packaging into `docs/` only after review. No ranking, hero matchup, strategy or item recommendation is inferred by this prototype.


## Phase 5B update

The preview now uses 44 entirely synthetic, unmapped placeholder identities to exercise a roster-sized directory; the count is loaded dynamically and paging limits rendered cards to 12. It does not expose the private roster. The latest version-pinned API acquisition and limitations are documented in [FULL_ROSTER_QUALIFICATION.md](FULL_ROSTER_QUALIFICATION.md). `python -m scripts.data_engine.acquire_roster` writes a private complete snapshot and per-hero coverage outside the repository. `python -m scripts.create_roster_demo --count N` creates a synthetic fixture of any requested size; then run `python -m scripts.create_hero_preview --demo`. The previously described three-hero fixture is superseded by this roster-sized fixture.

On Windows, the updated Chrome test checked 1440, 768 and 390 CSS-pixel layouts; search, pagination, keyboard Enter selection and retained focus; reduced-motion CSS; loading error/retry; empty results; malformed and incomplete records; and the relative item link. A single observed 44-profile cold page load was around 1.3 seconds including headless startup/navigation, not a benchmark or performance guarantee. Updated screenshots show only placeholders. No comprehensive screen-reader audit was performed. WSL reported no installed distributions and Docker was unavailable. The [Linux GitHub Actions run](https://github.com/KaNAshi-K/deadlock-item-codex/actions/runs/50611993896) passed its Python baseline and fixtures plus JavaScript item and headless browser steps on commit `c3f8fcd`.

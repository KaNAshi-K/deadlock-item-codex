# Integrated local preview and private storage

Run from the repository root:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory ..
```

Open `http://127.0.0.1:8765/deadlock-item-codex/integrated-preview/`. The parent directory must contain the checkout under that name. Items, Heroes and a nonfunctional Build Lab placeholder share local navigation. The shell embeds the existing item and hero modules using relative paths, retaining their original URLs and browser-origin local storage; it hides duplicate child branding only within this preview. The item subnavigation remains available. This iframe-based assembly is a preview, not production packaging, and nested scrolling/assistive-technology behavior needs further user testing before integration into `docs/`.

Hero content is synthetic. The item module reads the existing baseline item data, whose source rights remain under review in [PUBLICATION_DECISION.md](PUBLICATION_DECISION.md); no additional source data or artwork is committed. Browser checks cover module switching, keyboard activation, current-page state, item search, preserved saved items, the hero-to-item link and desktop/tablet/mobile widths. A full screen-reader, contrast and accessibility audit is still required.

`DEADLOCK_CODEX_DATA_DIR` optionally selects an absolute private root outside the repository. Without it, Windows uses `%LOCALAPPDATA%/DeadlockCodex/private-data`; Linux uses `$XDG_DATA_HOME/deadlock-codex/private-data` or `~/.local/share/deadlock-codex/private-data`. `python -m scripts.data_engine.acquire_roster` defaults to its `roster` subdirectory; `--store` overrides it. The two temporary roster snapshots, current/previous pointers and earlier three-hero archive were migrated and verified by checksum; source temporary snapshot files were removed after verification. The separate temporary raw API qualification cache was not migrated or removed. The store is persistent relative to OS temp cleanup, not encrypted or backed up; its access controls inherit the user's filesystem permissions. Keep backups private.

The external-path guard rejects storage within this checkout (including resolved symlinks); `.gitignore` ignores common private paths, and `python scripts/check_private_data.py` scans tracked/staged JSON for recognizable private roster shapes. CI runs that check and does not upload artifacts. These are safeguards, not proof against manual copies, altered data structures, another worktree, disabled checks or arbitrary CI changes. Review `git diff --cached` and avoid manually copying private content into the repository.

Snapshot files are content-addressed SHA-256; current and previous pointers support verified last-known-good recovery. Migration detects corruption and conflicting destinations, copies immutable snapshots before pointers and validates both. No production publishing or scheduled data acquisition is enabled.

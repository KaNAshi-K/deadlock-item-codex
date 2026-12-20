# Local static release candidate — not authorized for publication

This Phase 12C artifact is a **local review candidate**, not a cleared public release. The existing Item Codex catalog is copied from the build-6913 baseline and remains `existing-unqualified`; hero profiles, rankings, map and meta fixtures remain synthetic. Existing editorial guide accuracy and all public-content rights questions remain open. No deploy command is included. `docs/` and GitHub Pages settings are unchanged.

## Build and verify

From the repository root, after staging/reviewing changes and running the provenance check, use a **new, non-existent directory outside this repository**. The parent must already exist:

```text
python scripts/check_private_data.py
python -m scripts.build_release_preview --output <external-parent>/candidate
python -m scripts.build_release_preview --output <external-parent>/candidate --verify
python -m http.server 8766 --bind 127.0.0.1 --directory <external-parent>
# Open http://127.0.0.1:8766/candidate/integrated-preview/
```

The builder copies 46 explicitly named tracked runtime files, generates a small root entry page, `.nojekyll` and a locally authored placeholder icon, and records byte sizes and SHA-256 values in `manifest.json`. It validates the existing staged/working artifact policy, requires each runtime source to match its staged Git blob, checks synthetic fixture markers and output budgets, canonicalizes text line endings, and refuses an existing output, symlink or path inside/above the repository. It strips the Google Fonts import, replaces external item icon URLs with a local placeholder and compacts repeated synthetic ranking fields. Optional external reference links still require a network connection when deliberately opened; ordinary module loads do not. The generated item-page source note is corrected to identify build 6913 and unknown current accuracy. No source production files are changed.

Verification rejects extra, missing, symlinked or altered files, qualification-label changes and even a recomputed manifest when the bytes differ from the current reviewed source/transforms. This checks consistency, not legal rights, malicious changes to the builder, or independently signed provenance. Re-run the staged artifact review and owner rights review before considering any future distribution. The candidate contains existing unqualified item data and must not be uploaded, deployed or attached as a CI artifact until separately cleared.

## Performance budgets and observed size

The build fails above **2 MiB total runtime payload** or **720 KiB per file**, excluding the small manifest. The local synthetic candidate measured 709,411 payload bytes across 49 files, largest file 376,909 bytes; its manifest was 7,212 bytes. Synthetic rankings were reduced from 685,880 to 376,909 bytes without changing displayed counts or values. These are size budgets, not latency or low-end-device performance guarantees; measure real network, memory and CPU against separately approved data before release.

## Accessibility and compatibility

The shell skip link now moves focus without changing the selected route; item search receives an accessible name; keyboard focus returns to regenerated item filter/save/guide controls when appropriate. The shell wraps navigation and respects reduced-motion preference in loaded modules. Existing marker controls have a keyboard-operable list and pan/zoom buttons. Automated checks exercised visible control names, Chrome's accessibility tree, representative text contrast pairs, keyboard activation, focus, 320/390/768/1440 CSS widths, search, module navigation and storage/sharing. Chrome and Microsoft Edge passed on Windows; both use Chromium and do **not** substitute for independent browser-engine testing.

Not performed: actual NVDA, JAWS, VoiceOver or other screen-reader sessions; Firefox or Safari; comprehensive WCAG contrast and non-text contrast; 200–400% zoom/reflow, high-contrast mode, switch control, touch-device, localization and low-vision user testing. The integrated preview replaces nested card button semantics with separate details buttons. The unchanged standalone production item page still has nested controls; manual screen-reader testing remains necessary. Automated accessible-name checks are smoke tests, not accessibility certification.

## Release and rollback procedure (planning only)

1. Resolve the owner/rights decisions in [PUBLIC_CONTENT_DECISION.md](PUBLIC_CONTENT_DECISION.md), validate current-client data and complete the remaining accessibility, security, cross-browser and performance gates.
2. Produce a fresh candidate in a new directory, run `--verify`, compare the complete allowlist and manifest to the reviewed sources, inspect the actual Pages-subdirectory build, and document explicit owner approval. Do not copy unqualified data into a public artifact.
3. For any separately authorized deployment, retain an independently verified previous release and its manifest, document the exact published tree and storage compatibility, and use the hosting platform's controlled release process. The current repository does not yet implement a production publishing or rollback command.
4. If a release fails validation, preserve the current public version and candidate for diagnosis; never overwrite it with an unverified output. If an already authorized release must be rolled back, restore the separately verified previous artifact under the owner's deployment procedure and verify public bytes and navigation. The builder's refusal to overwrite an existing destination and its tamper tests protect local candidates; they do not prove a live rollback.

No network publishing, paid service, backend, external communication or production change occurs in this phase.

## Phase 12E: independently sealed local rollback

After `--verify` succeeds against the reviewed staged sources, record the returned `manifest_sha256` independently of the artifact. Retain the verified directory unchanged. When the checkout later changes, verify that retained candidate with `python -m scripts.build_release_preview --output <old-candidate> --verify-sealed <recorded-manifest-sha256>`. This verifies the old manifest and its listed bytes, sizes, safe paths and budgets; it does not revalidate the old source, establish authorship, prove rights, or authorize publication. A seal stored only beside a mutable candidate provides no independent trust. `--verify` remains the stronger current-source comparison.

A fixture test built two local versions, rejected the old one against changed sources, verified the independently sealed old version, detected corruption in the newer one and rejected a modified old manifest and traversal path. No hosting rollback or deployment was performed.

On Windows, Playwright WebKit 26.5 exercised the local candidate's keyboard item details, focus restoration, hero search, Build Lab save/reload, fictional map controls, learning search, reduced motion and 640/320 CSS-pixel reflow; no external runtime requests were seen. This is not a Safari or assistive-technology test, and CSS-pixel viewport checks do not prove actual browser zoom. Firefox was unavailable. The Build Lab name edit no longer redraws the item directory before a pointer click completes.

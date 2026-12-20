# Phase 12E release readiness

**Verdict: conditional for local review; not cleared for release.** PR #17 was merged; this branch is based on main at `ccd6882`. The candidate remains local-only and explicitly marked publication not authorized.

| Area | Status | Evidence and remaining work |
| --- | --- | --- |
| Static candidate and rollback | Conditional | The allowlisted candidate verifies against staged sources; independent manifest seals support checking a retained older local artifact. Automated two-version corruption and traversal tests pass. No hosted rollback was attempted. |
| Accessibility and compatibility | Conditional | Chromium local regression and Playwright WebKit 26.5 smoke, keyboard activation, focus restoration, reduced-motion and 320/640 CSS-pixel reflow checks ran. Integrated item-card nested controls were replaced with native details buttons. Firefox, Safari, physical devices, actual zoom, high contrast, comprehensive contrast and screen-reader sessions remain untested. The standalone production item page remains unchanged. |
| Storage and security | Conditional | Existing quota, corrupt-storage, import and transaction regression tests run locally. Release manifest bounds, sealed tampering and traversal tests added. These checks are not a penetration test. |
| Performance | Conditional | Local artifact: 49 files, 710,530 payload bytes; largest 376,909 bytes, within 2 MiB / 720 KiB budgets. Real-device latency, memory and production workloads remain unmeasured. |
| Private data isolation | Conditional | Existing staged and working provenance guard and external snapshot store apply. Synthetic fixtures only in tests; no API acquisition was performed in this phase. The policy cannot establish legal permission or defend against deliberately altered validation code. |
| Acquisition and accuracy | Blocked for real release | Pipeline accepts bounded local private inputs and separately confirmed opt-in roster retrieval. Items, statistics and patch inputs require prepared private files; no new autonomous live adapters were added without settled endpoint rights and schema/version mapping. Client build and patch mapping, scaling, freshness and real ranking attribution remain unqualified. |
| Licensing and existing public content | Blocked | Valve assets/game text, API-derived content and existing published catalog require the separate owner decisions and permissions in PUBLIC_CONTENT_DECISION.md. Public API access or source-code licensing does not settle content redistribution. |

The mock fixture pipeline and synthetic preview do not establish permission to retrieve or redistribute real data. Do not copy this candidate to `docs/` or publish it without owner authorization and resolution of these gates.

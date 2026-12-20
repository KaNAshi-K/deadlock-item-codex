# Build ranking feasibility — preliminary

**Three-hero live statistics were obtained on 2026-12-20; see DATA_SOURCE_QUALIFICATION.md and qualification-evidence.json.** Release-quality top-ten, player-rank-specific, patch-specific and professional-player outputs are not yet qualified. The API specification describes community build search and hero-build analytics; it does not by itself prove that selected builds map to immutable revisions or purchases. Do not present any ranking as validated until the joins and sample coverage are measured.

| Requested result | Verdict | Gate |
|---|---|---|
| Top 10 adjusted win rate per hero | FAIL | Recover reliable wins and games by hero, build revision, comparable mode/rank and patch, with adequate samples |
| Top 10 most popular per hero | CONDITIONAL PASS | Establish whether metric counts selections, matches, subscribers or search popularity; distinguish each |
| High-rank builds | CONDITIONAL PASS | Verify rank-filter semantics, missing ranks, sample size and revision linkage |
| Leaderboard-player builds | FAIL | Join a timestamped leaderboard account to an observed match and selected build; authorship alone is insufficient |
| Current-patch ranking | FAIL | Confirm game version in matches and exact patch boundary; do not silently use a rolling window |
| Ability upgrade orders | CONDITIONAL PASS | Aggregate prefixes and a selected-build-filtered tree were returned; revision and recommendation validity remain unverified |
| Early/mid/late purchases | CONDITIONAL PASS | Item flow provides observed aggregate phases; demonstrate event coverage and don't imply a fixed path or causal effect |

## Candidate methodology after gates pass

Define a population (hero, game mode, server/region if available, rank definition and precise patch interval). Deduplicate matches and player-match observations; reject unknown wins, invalid build identifiers and unresolved revision ambiguity. Show count of eligible observations, known selected-build coverage and exclusions. Attribute each match to the revision actually selected at match time only where an immutable revision or verified historical snapshot permits it; otherwise label revision unknown or suppress. Never attach the current text of a revised guide retroactively to old matches.

For a comparable cohort, use a predeclared Beta prior centered on the cohort baseline. If the prior mean is μ and strength is m, posterior mean is `(wins + m*μ)/(games + m)`; rank by a conservative posterior lower credible bound, retaining raw win rate, wins, games, interval and prior settings. Choose m and minimum sample size before evaluation and validate through time-split calibration; no arbitrary threshold is established yet. Report fewer than ten when evidence is insufficient. Popularity ranks selection counts within the same eligible cohort, with coverage and ties disclosed. Neither selection frequency nor observational win rate establishes causation.

Players may pick guides because of skill, matchup, game state, survivorship, content age or exposure; match inclusion is incomplete and non-random. A rank-filtered population can be sparse; patch changes and build revisions create data leakage. Results across modes, ranks or versions must not be mixed silently. Purchases after a lead or before a loss carry time and survivorship bias. Evaluate item flows conditional on earlier purchases and elapsed time, not one independently chosen top item per phase. Clearly distinguish selected guide, observed purchases, sold/replaced items and inferred aggregate order; quantify missing match events and discrepancies.

For ability prefixes show number reaching each node and conditional frequencies; do not string together independent most-popular nodes into a purported full path without verifying that the path exists. For leaderboard labels record region, rank, snapshot time and match time, and verify exact account linkage. A published build by a leaderboard player is only author attribution unless match selection is observed.

## Validation to complete

Extend the completed three-hero sample to compare verified current-patch vs broader counts, revision changes and actual item/ability events for sampled matches. The existing badge filter describes match-average badge, not individual player rank. Test low-sample suppression, ties, unknown revisions, negative or inconsistent counts, missing ranks, boundary timestamps and sparse prefixes. Measure coverage against the eligible match population; if a denominator is unavailable, state that coverage cannot be calculated. No invented values or backfilled patch labels.

## Observations from the live sample

The API reports first selected guide at match start, not mid-match changes or purchases, and only builds present in its database. It returned wins, losses, matches and distinct players for hundreds of builds per hero; counts are usable for a descriptive ranking of this observed dataset, but are not an unbiased census. At `min_matches=20`, Infernus's largest row had 44,311 matches and 22,236 wins; with `min_average_badge=80`, it had 1,464 matches and 654 wins. This filter is both teams' average match badge, not individual rank. Two ten-item pages sorted by all-time favorites were returned for each hero; many top favorites had 2024 update timestamps, so favorites are not current match selections. Snapshot revisions exist but analytics rows contain build ID rather than revision. The separately tested selected-build ability tree is feasible as an observed prefix distribution, not proof of guide adherence. The item-flow endpoint offers conditional phase transitions but its documented parameters do not include selected build ID.

No statistically adjusted ranking was produced: no prior or sample threshold has been calibrated, and patch, revision and coverage evidence is incomplete. No professional identity/usage join or purchase-vs-guide comparison was performed. See evidence for parameters and counts. Keep all release verdicts conditional or failed until those gates are met.

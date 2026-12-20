# Build ranking feasibility — preliminary

**No live hero or build statistics were obtained.** Top-ten, high-rank, patch-specific and leaderboard-player outputs are not qualified. The API specification describes community build search and hero-build analytics; it does not by itself prove that selected builds map to immutable revisions or purchases. Do not present any ranking as validated until the joins and sample coverage are measured.

| Requested result | Verdict | Gate |
|---|---|---|
| Top 10 adjusted win rate per hero | FAIL | Recover reliable wins and games by hero, build revision, comparable mode/rank and patch, with adequate samples |
| Top 10 most popular per hero | CONDITIONAL PASS | Establish whether metric counts selections, matches, subscribers or search popularity; distinguish each |
| High-rank builds | CONDITIONAL PASS | Verify rank-filter semantics, missing ranks, sample size and revision linkage |
| Leaderboard-player builds | FAIL | Join a timestamped leaderboard account to an observed match and selected build; authorship alone is insufficient |
| Current-patch ranking | FAIL | Confirm game version in matches and exact patch boundary; do not silently use a rolling window |
| Ability upgrade orders | CONDITIONAL PASS | Aggregate order tree provides prefixes, not necessarily a specific build recommendation |
| Early/mid/late purchases | CONDITIONAL PASS | Item flow provides observed aggregate phases; demonstrate event coverage and don't imply a fixed path or causal effect |

## Candidate methodology after gates pass

Define a population (hero, game mode, server/region if available, rank definition and precise patch interval). Deduplicate matches and player-match observations; reject unknown wins, invalid build identifiers and unresolved revision ambiguity. Show count of eligible observations, known selected-build coverage and exclusions. Attribute each match to the revision actually selected at match time only where an immutable revision or verified historical snapshot permits it; otherwise label revision unknown or suppress. Never attach the current text of a revised guide retroactively to old matches.

For a comparable cohort, use a predeclared Beta prior centered on the cohort baseline. If the prior mean is μ and strength is m, posterior mean is `(wins + m*μ)/(games + m)`; rank by a conservative posterior lower credible bound, retaining raw win rate, wins, games, interval and prior settings. Choose m and minimum sample size before evaluation and validate through time-split calibration; no arbitrary threshold is established yet. Report fewer than ten when evidence is insufficient. Popularity ranks selection counts within the same eligible cohort, with coverage and ties disclosed. Neither selection frequency nor observational win rate establishes causation.

Players may pick guides because of skill, matchup, game state, survivorship, content age or exposure; match inclusion is incomplete and non-random. A rank-filtered population can be sparse; patch changes and build revisions create data leakage. Results across modes, ranks or versions must not be mixed silently. Purchases after a lead or before a loss carry time and survivorship bias. Evaluate item flows conditional on earlier purchases and elapsed time, not one independently chosen top item per phase. Clearly distinguish selected guide, observed purchases, sold/replaced items and inferred aggregate order; quantify missing match events and discrepancies.

For ability prefixes show number reaching each node and conditional frequencies; do not string together independent most-popular nodes into a purported full path without verifying that the path exists. For leaderboard labels record region, rank, snapshot time and match time, and verify exact account linkage. A published build by a leaderboard player is only author attribution unless match selection is observed.

## Validation to complete

Select three different playstyles from the live roster, record explicit query parameters and UTC times, compare all-rank vs high-rank and current-patch vs broader counts, revision changes and actual item/ability events for sampled matches. Test low-sample suppression, ties, unknown revisions, negative or inconsistent counts, missing ranks, boundary timestamps and sparse prefixes. Measure coverage against the eligible match population; if a denominator is unavailable, state that coverage cannot be calculated. No invented values or backfilled patch labels.

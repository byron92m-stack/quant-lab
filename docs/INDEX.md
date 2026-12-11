# Documentation index

## Start here
- [Executive summary](EXECUTIVE_SUMMARY.md) — problem, result, and limits.
- [Portfolio results](PORTFOLIO_RESULTS.md) — full sample, attribution, and OOS.
- [Methodology](METHODOLOGY.md) — data, metrics, and validation.
- [Selection bias](SELECTION_BIAS.md) — PBO, OOS rank, and policy optimum.
- [Base robustness](research/BASE_ROBUSTNESS.md) — 20/50/30 vs lower-BTC bases.
- [Allocation grid](ALLOCATION_GRID.md) — 5% BTC/GLD/SPY grid and heatmaps.
- [Trio validation](TRIO_VALIDATION.md) — walk-forward, bootstrap, sensitivity.
- [Paper portfolio](PAPER_PORTFOLIO.md) — SQLite paper bot and backfill/forward.
- [Release notes](RELEASE_NOTES.md) — latest public release summary.

## Engineering
- [Architecture](ARCHITECTURE.md) — two execution tracks, four data routes.
- [Data pipeline](DATA_PIPELINE.md) — four routes, sources, catalog, storage.
- [Data folder](../data/README.md) — local paths and what is versioned.
- [Decisions](DECISIONS.md)
- [Roadmap](ROADMAP.md)

## Bot track
- [Bot index](bot/README.md) — Freqtrade case study, data, strategy, status, runbook.

## Portfolio research
- [Research index](research/README.md) — BTC pairs/trio/allocation, DCA, event study.

## Risk and manual trading
- [Risk index](../risk/README.md) — bot protections, playbook, post-mortem, journal.

## Historical archive
- [Archive index](archive/README.md) — grid, Donchian, regime, EMA/RSI, levels,
  Monte Carlo, ruin, stress, funding, F&G DCA, market making, timeframe.

## Repo map
- `docs/` — writeups, results, dashboard, images, and research summaries.
- `research/` — executable scripts that generate the results (not duplicate docs).
- `src/quantlab/` — library code.
- `data/`, `state/`, `user_data/data/` — local data, ignored by Git.

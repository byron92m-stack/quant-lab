# AGENTS.md

Operational contract for coding agents. Keep it short; canonical detail lives in
the linked docs.

## Project

Multi-asset quant lab: a research/portfolio track (BTC/GLD/SPY + macro) and a
Freqtrade bot track. Three data routes: bot OHLCV, research ETL, manual external.
**Demo/paper only.** Start with [`README.md`](README.md) and
[`docs/INDEX.md`](docs/INDEX.md).

## Non-negotiables

- No live trading, exchange keys, real money or personal P&L in the repo.
- Never commit `.env`, `data/`, `state/`, secrets, emails or local paths.
- Never fabricate data, fills or results. If a source is missing, say so.
- No look-ahead: respect publication time and the as-of rules in
  [`risk/JOURNAL.md`](risk/JOURNAL.md).
- Do not change `RESEARCH_START`, `TRAIN_END` or headline metrics without an
  explicit request.
- Do not add DuckDB, OpenBB, SEC/Postgres or paid data without a decision.
- Docs in English, US number formatting, working links. Preserve negative results.

## Commands

```bash
make help
make test                 # full suite in the research container
make check-research       # research regression checks
make verify-data          # price/macro + ETF + positioning manifests
make ingest-data          # Binance + Yahoo + FRED -> Parquet + manifests
make positioning-refresh  # funding/basis/OI/F&G + manifests
make etf-flows            # Farside manual CSV analysis + manifest
make journal-context      # as-of context into state/manual_journal.csv
make journal-stats        # journal performance
make position-size EQUITY=100000 RISK=1 ENTRY=45000 STOP=40000 LEV=3
make download             # Freqtrade bot OHLCV only
```

## Map

| Path | Role |
|---|---|
| `src/quantlab/` | Library: data, portfolio, paper bot, CLI |
| `research/` | Executable research scripts (not docs) |
| `tests/` | Unit tests |
| `docs/` | Writeups, dashboard, research summaries |
| `risk/` | Playbook, journal, post-mortems, experiments |
| `data/`, `state/` | Local data and paper state, gitignored |

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and
[`docs/DATA_PIPELINE.md`](docs/DATA_PIPELINE.md).

## Data

- Do not mix Freqtrade feather with portfolio Parquet.
- Manual external CSVs need a manifest; generate it with the route command, do
  not hand-edit manifests.
- OBM is stale and non-incremental: research-only, not the paper loop.
- ETF flows and positioning are overlays, never portfolio weights or backtest
  inputs.

## Research and writing

- Say **full sample** for 2018-2026 results and **selection window** for
  2018-2024. OOS means returns with date > 2024-12-31.
- Report window, dates and costs. No cherry-picking; keep discarded strategies.
- Keep `docs/` and `research/` distinct and update links/indexes after moves.

## Trading and paper

- Follow [`risk/PLAYBOOK.md`](risk/PLAYBOOK.md): 0.5-1% risk, 2-3x, max 2%
  concurrent, one position.
- The TradingView paper account is fixed at 10x; record that deviation.
- Limits/brackets only. No market entries. Check the stop is executable.
- Experiments are pre-registered in [`risk/EXPERIMENT_2026-12.md`](risk/EXPERIMENT_2026-12.md);
  mid-flight changes need an Amendment and must preserve the original.
- Journal context is as-of: daily series lag one day for intraday entries.

## Definition of done

- `make test`, `make check-research`, `make verify-data`, and a Markdown link check.
- Do not claim CI/Pages green without checking the run.
- Small commit, no secrets, no force-push or history rewrite without approval.
- Update `CHANGELOG.md` and tag `v0.1.x-portfolio` when appropriate.

## Stop and ask

Live trading, paid data, architecture changes, history rewrites, deleting docs,
or changing the research window/metrics.

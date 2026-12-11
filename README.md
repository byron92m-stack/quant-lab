# Multi-Asset Quant Lab

[![CI](https://github.com/byron92m-stack/quant-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/byron92m-stack/quant-lab/actions/workflows/ci.yml)
[![Dashboard](https://img.shields.io/badge/dashboard-live-76b900)](https://byron92m-stack.github.io/quant-lab/)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Demo only](https://img.shields.io/badge/trading-demo--only-76b900)

**Reproducible BTC/GLD/SPY portfolio research, validation and paper trading.**

I built a multi-asset lab that tests allocation hypotheses out-of-sample, discards
what fails, and runs the survivors in paper. Headline: **20% BTC / 50% GLD / 30%
SPY, monthly rebalancing, 17.2% CAGR, Sharpe 0.94, max DD -29.7%** (2018-2026).
The honest OOS check is weaker: **8.1% / 0.50 / -24.5%** in 2025-26, while SPY did
**12.5% / 0.76**. The repo documents both, including what failed.

**Demo only.** No exchange keys, no live orders, no real money.

[Dashboard](https://byron92m-stack.github.io/quant-lab/) ·
[Executive summary](docs/EXECUTIVE_SUMMARY.md) ·
[Results](docs/PORTFOLIO_RESULTS.md) ·
[Methodology](docs/METHODOLOGY.md) ·
[Docs index](docs/INDEX.md)

## Dashboard

[![Paper portfolio dashboard](docs/img/dashboard_preview.png)](docs/dashboard.html)

Self-contained HTML: equity, drawdown, allocation, monthly returns, trades and
validation. Source: [`docs/dashboard.html`](docs/dashboard.html). Published with
GitHub Pages from `main` / `/docs`.

The dashboard shows the **2018-2026 research backfill**. A separate forward
$10,000 paper track runs from 2026-12-07 and is intentionally not shown there.
Details: [`docs/PAPER_PORTFOLIO.md`](docs/PAPER_PORTFOLIO.md).

## Choose your path

| If you have | Read |
|---|---|
| **2 minutes** (recruiter) | [Dashboard](https://byron92m-stack.github.io/quant-lab/) → [Executive summary](docs/EXECUTIVE_SUMMARY.md) → [Results](docs/PORTFOLIO_RESULTS.md) |
| **10 minutes** (engineer) | [Methodology](docs/METHODOLOGY.md) → [Architecture](docs/ARCHITECTURE.md) → [`src/`](src/quantlab/) and [`tests/`](tests/) |

## What it demonstrates

- **Data engineering:** direct ETL (Binance + Yahoo + FRED) → Parquet + checksummed
  manifests; manual external data (ETF flows, funding/OI/F&G) with its own
  manifests.
- **Validation:** train/holdout, costs, walk-forward, bootstrap, PBO and OOS rank.
- **Portfolio and risk:** allocation, rebalancing premium, drawdown budgets,
  position sizing and liquidation checks.
- **Paper operations:** SQLite state, heartbeat, systemd, watchdog and a hard kill
  switch.
- **Communication:** executive summary, methodology, decision log and documented
  negative results.

## Scope

- Research and paper only: no live orders, exchange keys or real money.
- Not HFT, market making or directional ML.
- Not a profitability promise: the OOS is weaker than the full sample and is
  documented as such.

## Main result

**20% BTC / 50% GLD / 30% SPY**, monthly rebalancing, 10 bps, 2018-2026:

| Portfolio | CAGR | Sharpe | Max DD | Holdout Sharpe |
|---|---:|---:|---:|---:|
| **20/50/30** | **17.2%** | **0.94** | **-29.7%** | 0.50 |
| 100% BTC | 14.0% | 0.53 | -81.0% | -0.60 |
| 100% GLD | 12.1% | 0.75 | -34.9% | 0.86 |
| 100% SPY | 13.4% | 0.75 | -33.7% | 0.76 |
| 60/40 SPY-TLT | 7.5% | 0.66 | -27.6% | 0.68 |

What the table does **not** say:

- **~4.3 pp of the CAGR is rebalancing premium** (buy & hold: 12.9%), not alpha.
- **OOS 2025-26 is weaker:** 20/50/30 did 8.1% / 0.50 / -24.5%; SPY did 12.5% /
  0.76; BTC did -29.7% / -0.60 / -63.5%.
- **PBO ≈ 0.50-0.60** and the trio ranks **81st/231** by OOS Sharpe.
- Robust alternatives: **5/50/45** (14.5% / 1.03, holdout 0.89) or **10/50/40**
  (15.5% / 1.02, holdout 0.76). 20/50/30 was selected as the maximum CAGR under
  a -30% DD budget; it is not the OOS winner.
- 10-year DCA: 12,100 → 34,003 USD, XIRR 19.7%, account DD -24.4%.

Details: [`docs/PORTFOLIO_RESULTS.md`](docs/PORTFOLIO_RESULTS.md) and
[`docs/SELECTION_BIAS.md`](docs/SELECTION_BIAS.md).

## Architecture and data

Two execution tracks and four data routes. They share public data, Docker and
tests, but not files.

```mermaid
flowchart LR
    subgraph DATA["Automated public data"]
        B[Binance]
        Y[Yahoo Finance]
        F[FRED]
    end
    subgraph R["Research / portfolio"]
        E[Direct ETL] --> P[("Parquet<br/>+ manifests")]
        P --> BT[Portfolio backtest]
        P --> V[Validation]
        V --> DASH[Dashboard]
        PB[Paper bot<br/>SQLite]
        PB --> DASH
    end
    subgraph Q["Crypto bot"]
        FD[Freqtrade download] --> OH[("feather")]
        OH --> ST[VT7.5]
        ST --> DRY[Dry-run]
        DRY --> WD[Watchdog]
    end
    B --> E
    Y --> E
    F --> E
    B --> PB
    Y --> PB
    B --> FD
```

| Route | Objective | Command | Output |
|---|---|---|---|
| **Bot OHLCV** | Bot backtest/dry-run; volume profile | `make download` | `user_data/data/binance/*.feather` |
| **Research ETL** | Portfolio returns, risk and validation | `make ingest-data` / `verify-data` | `data/processed/*.parquet` + manifests |
| **Paper prices** | Paper account mark-to-market | `make paper-run` / `paper-check` | `state/portfolio-paper.sqlite` |
| **Manual external** | ETF flows, positioning, on-chain and sentiment context | `make etf-flows` / `positioning-refresh` | `data/external/...` + manifests |

The bot does not read the portfolio Parquet. The paper bot fetches Binance/Yahoo
directly and is validated by `make paper-check`; ETF flows and positioning are
overlays, never portfolio weights. Full detail:
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and
[`docs/DATA_PIPELINE.md`](docs/DATA_PIPELINE.md).

## Portfolio and bot tracks

| Track | What it is | Evidence | Status |
|---|---|---|---|
| **Portfolio** (main) | BTC/GLD/SPY allocation, validation, paper bot | 17.2% CAGR / 0.94 / -29.7%; OOS 8.1% / 0.50 | [`docs/PORTFOLIO_RESULTS.md`](docs/PORTFOLIO_RESULTS.md) |
| **Crypto bot** (secondary) | Freqtrade BTC spot, VT7.5, no leverage | +15.1% CAGR / DD -15.7% | Paper only; [`docs/bot/STATUS.md`](docs/bot/STATUS.md) |

The bot is a sandbox, not the main product. It runs in paper; the active
protections and kill switch are documented in
[`docs/bot/RUNBOOK.md`](docs/bot/RUNBOOK.md).

## Negative results

Grid 1h/4h, active DCA, Donchian, SMA200/ADX filters, EMA/RSI and directional
softmax failed in holdout. They are kept as documentation; they are not promoted
nor used in paper. That is part of the method, not an appendix.

## Quickstart

```bash
make ingest-data          # Binance + Yahoo + FRED → Parquet + manifests
make verify-data
make portfolio-backtest
make btc-trio
make validate-trio
make paper-init
make paper-run
make paper-check
make dashboard
```

Bot track: `make download`, then see [`docs/bot/RUNBOOK.md`](docs/bot/RUNBOOK.md).
`make help` lists every command. Requirements: Docker + Docker Compose; no
exchange keys are needed for paper.

## Repo map

| Path | Contents |
|---|---|
| `src/quantlab/` | Library: data, portfolio, paper bot, CLI |
| `research/` | Executable research scripts (not docs) |
| `tests/` | Unit tests |
| `docs/` | Writeups, dashboard, research summaries |
| `docs/bot/` | Freqtrade track: case study, status, runbook |
| `risk/` | Playbook, post-mortems, experiments, journal |
| `data/`, `state/` | Local data and paper state (gitignored) |
| `config/`, `user_data/` | Freqtrade configuration and strategies |
| `ops/` | systemd services and watchdog |
| `AGENTS.md` | Agent instructions and repo guardrails |

## Documentation

| Document | Contents |
|---|---|
| [`docs/EXECUTIVE_SUMMARY.md`](docs/EXECUTIVE_SUMMARY.md) | **One-page summary for employers** |
| [`docs/PORTFOLIO_RESULTS.md`](docs/PORTFOLIO_RESULTS.md) | **Results, attribution and OOS** |
| [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) | Data, metrics and validation |
| [`docs/SELECTION_BIAS.md`](docs/SELECTION_BIAS.md) | PBO, OOS rank and policy optimum |
| [`docs/research/BASE_ROBUSTNESS.md`](docs/research/BASE_ROBUSTNESS.md) | 20/50/30 vs lower-BTC bases |
| [`docs/ALLOCATION_GRID.md`](docs/ALLOCATION_GRID.md) | 5% BTC/GLD/SPY grid and heatmaps |
| [`docs/PAPER_PORTFOLIO.md`](docs/PAPER_PORTFOLIO.md) | Paper bot and forward track |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Tracks and data flow |
| [`docs/DATA_PIPELINE.md`](docs/DATA_PIPELINE.md) | Four routes, sources and catalog |
| [`docs/RELEASE_NOTES.md`](docs/RELEASE_NOTES.md) | Public release summary |
| [`risk/PLAYBOOK.md`](risk/PLAYBOOK.md) | Manual trading limits and journal |

Full index: [`docs/INDEX.md`](docs/INDEX.md).

## Reproducibility

- `make test` — unit tests; `make check-research` — regression checks against
  pinned expected values; `make verify-data` — manifest checksums.
- Raw data, manifests and paper state are local and gitignored; the commands
  regenerate them.
- Freqtrade image is pinned by digest; `.env` is local and never committed.
- CI runs the test suite on every push; the research check runs weekly and on demand.

## Limitations

- One historical window with changing regimes; no proven directional edge.
- Simplified costs/slippage; no order book.
- Paper only. No live trading.

## Disclaimer

This is a research lab, not financial advice. It is not moved to real money
without an honest backtest, walk-forward, costs and paper trading.

**Contact:** [github.com/byron92m-stack](https://github.com/byron92m-stack)

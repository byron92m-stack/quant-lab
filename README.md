# Multi-Asset Quant Lab

[![CI](https://github.com/byron92m-stack/quant-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/byron92m-stack/quant-lab/actions/workflows/ci.yml)
[![Dashboard](https://img.shields.io/badge/dashboard-live-76b900)](https://byron92m-stack.github.io/quant-lab/)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Demo only](https://img.shields.io/badge/trading-demo--only-76b900)

Two execution tracks and three data routes in one repo. The **research track**
covers a multi-asset portfolio (BTC, GLD, SPY, plus macro series) with a direct
ETL to Parquet and checksummed
manifests. The **crypto bot track** is a Freqtrade spot bot (1d, long/flat, one
position, no leverage). A third, **manual data route** adds ETF flows, on-chain
and sentiment series for analysis and risk context; it does not feed the
portfolio backtest. The goal is not "a bot that wins", but **to build, validate,
and discard strategies without self-deception**.

## Dashboard

[![Paper portfolio dashboard](docs/img/dashboard_preview.png)](docs/dashboard.html)

Self-contained HTML generated from the paper bot: equity, drawdown, allocation,
monthly returns, trades, and validation.

**Live:** https://byron92m-stack.github.io/quant-lab/ · source:
[`docs/dashboard.html`](docs/dashboard.html) · full screenshot:
[`docs/img/dashboard.png`](docs/img/dashboard.png).

Published with **GitHub Pages** from `main` / `/docs`.

## How to read this repo (2 minutes)

**Quick view:** [dashboard](docs/dashboard.html) · [executive summary](docs/EXECUTIVE_SUMMARY.md) · [results](docs/PORTFOLIO_RESULTS.md) · [5% grid](docs/ALLOCATION_GRID.md).

1. **[docs/EXECUTIVE_SUMMARY.md](docs/EXECUTIVE_SUMMARY.md)** — problem, what I built,
   result and limits in one page.
2. **[docs/PORTFOLIO_RESULTS.md](docs/PORTFOLIO_RESULTS.md)** — results with charts,
   DCA and validation.
3. **[docs/METHODOLOGY.md](docs/METHODOLOGY.md)** — method, metrics and validation
   protocol.
4. **[docs/TRIO_VALIDATION.md](docs/TRIO_VALIDATION.md)** — walk-forward, bootstrap
   and sensitivity.
5. **[docs/PAPER_PORTFOLIO.md](docs/PAPER_PORTFOLIO.md)** — the paper bot that runs
   the portfolio day to day (SQLite, heartbeat, systemd).
6. **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** and
   **[docs/DATA_PIPELINE.md](docs/DATA_PIPELINE.md)** — tracks, three data
   routes and ETL.
7. **[docs/SELECTION_BIAS.md](docs/SELECTION_BIAS.md)** — why 20/50/30 is not the
   OOS winner (PBO, rank, attribution).
8. **[docs/ALLOCATION_GRID.md](docs/ALLOCATION_GRID.md)** — full 5% grid of
   BTC/GLD/SPY with heatmaps and holdout.
9. **[docs/bot/CASE_STUDY.md](docs/bot/CASE_STUDY.md)**, **[docs/bot/STRATEGY.md](docs/bot/STRATEGY.md)**
   and **[docs/bot/RUNBOOK.md](docs/bot/RUNBOOK.md)** — crypto bot track and operations.

### Highlighted result

**20% BTC / 50% GLD / 30% SPY**, monthly rebalancing: **17.0% CAGR, Sharpe 0.93,
max DD -29.8%** (full 2018-2026 sample). But:

- **~4.2 pp of the CAGR is rebalancing premium** (buy & hold: 12.9%). It is not alpha.
- **OOS 2025-26:** the trio returns 8.3% / Sharpe 0.51 / max DD -24.3%;
  **SPY 12.5% / 0.76 / -18.8%**.
- **PBO ≈ 0.50-0.60** and the trio ranks **81st/231** by OOS Sharpe.
- Robust base: **5/50/45** (14.4% / 1.02, holdout 0.89) or **10/50/40**
  (15.4% / 1.02, holdout 0.76). 20/50/30 only if the objective is maximum in-sample
  CAGR with -30% DD.

In 10-year DCA: 12,100 → 34,003 USD, XIRR 19.7%, account DD -24.4% (backfill).
All demo, no live and no keys. Details: [`docs/SELECTION_BIAS.md`](docs/SELECTION_BIAS.md).

## Objective

Build a **reproducible multi-asset quant lab** that makes it possible to:

- formulate measurable allocation and trading hypotheses;
- validate them out-of-sample after costs;
- discard those without edge;
- keep in paper those that survive;
- operate with risk controls and traceability.

It is not an execution product nor an income source. It is research and validation
infrastructure.

## Non-goals

- Not a Bloomberg terminal, broker, or execution platform: research and paper only.
- Not a discretionary signal service: the systematic track is rules-based;
  manual trades are journaled separately and never feed the portfolio backtest.
- Not HFT, market making nor latency arbitrage.
- Not a directional ML platform.
- Not live with real money until the validation and paper gates are complete.
- Does not promise profitability nor an edge that is not proven out-of-sample.

## Success criteria

- Reproducible research with `make` and public data.
- Strategies discarded with evidence, not opinions.
- Paper tracks run for 3–6 months without discretionary changes.
- Drawdown within the configured budget (documented per track).
- Watchdog, flatten, backups and reconciliation tested.
- No move to live without positive holdout, stable paper and risk review.

## What it demonstrates

- Reproducible ETL (Binance + Yahoo + FRED → Parquet + manifests), backtesting and paper trading.
- Honest validation: train/holdout, costs, walk-forward, bootstrap and PBO.
- Simulation: Monte Carlo, trade bootstrap, ruin/leverage, regimes.
- Level research: volume profile, swings, ATR, confluence.
- Operations: watchdog, flatten via API, alerts, systemd.
- Multi-asset paper portfolio bot: 20/50/30 with SQLite, heartbeat and systemd.
- Risk process: position sizing, liquidation checks, trade journal and event study.
- Documented negative results: grid, DCA, Donchian, filters, EMA/RSI, softmax.

## Architecture

```mermaid
flowchart LR
    subgraph DATA["Public data"]
        B[Binance]
        Y[Yahoo Finance]
        F[FRED]
    end
    subgraph R["Research / portfolio"]
        E[Direct ETL] --> P[("Parquet<br/>+ manifests")]
        P --> BT[Portfolio backtest]
        P --> V[Validation]
        BT --> PB[Paper bot<br/>SQLite]
        V --> DASH[Dashboard]
    end
    subgraph Q["Crypto bot"]
        FD[Freqtrade download] --> OH[("OHLCV")]
        OH --> ST[VT7.5]
        ST --> DRY[Dry-run]
        DRY --> WD[Watchdog]
    end
    B --> E
    Y --> E
    F --> E
    B --> FD
```

### Data routes

| Route | Objective | Command | Output | Feeds |
|---|---|---|---|---|
| **Bot OHLCV** | Backtest/dry-run the BTC strategy; volume profile | `make download` | `user_data/data/binance/*.feather` | Bot, volume profile |
| **Research ETL** | Multi-asset returns, risk and validation | `make ingest-data` / `verify-data` | `data/processed/*.parquet` + manifests | Portfolio, research, paper portfolio, dashboard |
| **Manual external** | ETF flow, positioning, on-chain and sentiment context | `make etf-flows` / `positioning` + checks | `data/external/...` + manifests | ETF analysis, positioning regime, risk context |

The routes share public data but not files: the bot does not read the portfolio
Parquet, and ETF flows never become a portfolio weight. `make etf-flows` covers
the ETF analysis only; OBM and F&G/funding are static or manual. Full detail:
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and
[`docs/DATA_PIPELINE.md`](docs/DATA_PIPELINE.md).

## Main results

| Line | Result |
|---|---|
| 20/50/30 portfolio | Full +17.0% CAGR, Sharpe 0.93, DD -29.8%; DCA 12,100→34,003, XIRR 19.7% (`docs/PORTFOLIO_RESULTS.md`) |
| VT7.5 paper | Full +15.1% CAGR, DD -15.7%; 2018/2020/2022 stress with DD ≤15.7% |
| Trade bootstrap | Historical +300.8%/DD -8.1%; DD p5 -24.8%, streak p95 21 |
| Ruin/leverage | BTC 2x: 20% ruin at 1 year; VT7.5 10x: DD>50% in 74% |
| Funding carry | 6.93% annualized net at 3x, DD -1.55%; it is not Freqtrade |
| Direction/softmax | No out-of-sample skill; not used |

## Negative results

Grid 1h/4h, active DCA, Donchian, SMA200/ADX filters, EMA/RSI and directional
softmax failed in holdout. They are kept as documentation; they are not promoted
nor used in paper.

## Structure

The root has one folder per responsibility: `docs/` is writeups, `research/` is
executable code, and the rest are data, operations, and tests.

| Path | Contents |
|---|---|
| `src/quantlab/` | Library: data, portfolio, paper bot, CLI |
| `tests/` | Unit tests |
| `.github/workflows/` | CI: tests and research check |
| `AGENTS.md` | Agent instructions and repo guardrails |
| `research/` | Executable research scripts (not duplicate docs) |
| `docs/` | Writeups, dashboard, images, research summaries |
| `docs/bot/` | Freqtrade bot docs |
| `docs/research/` | Portfolio research docs |
| `docs/archive/` | Historical research notes |
| `config/` | Freqtrade configuration (paper/live) |
| `user_data/strategies/` | Freqtrade strategies |
| `user_data/data/` | OHLCV downloaded by Freqtrade |
| `data/external/etf_flows/` | Manual Farside ETF flow CSV (local, ignored) |
| `data/external/obm_capa3/` | On-chain series from the `obm` audit (read-only) |
| `risk/` | Risk rules, manual playbook, post-mortem and journal |
| `ops/` | systemd service and operations |
| `docker-compose.yml` | Freqtrade and research services |
| `Makefile` | Reproducible commands |
| `data/`, `state/` | Local data, manifests and paper state (ignored by Git) |

## Documentation

Start here:

| Document | Contents |
|---|---|
| `docs/EXECUTIVE_SUMMARY.md` | **Executive summary for employers** |
| `docs/PORTFOLIO_RESULTS.md` | **Main result, attribution, and OOS** |
| `docs/METHODOLOGY.md` | **Data, metrics, and validation** |
| `docs/SELECTION_BIAS.md` | **PBO, OOS rank, and policy optimum** |
| `docs/ALLOCATION_GRID.md` | **5% BTC/GLD/SPY grid and heatmaps** |
| `docs/TRIO_VALIDATION.md` | **Walk-forward, bootstrap, sensitivity** |
| `docs/PAPER_PORTFOLIO.md` | **Paper portfolio bot** |
| `docs/ARCHITECTURE.md` | Two execution tracks, three data routes |
| `docs/DATA_PIPELINE.md` | Three data routes, sources, catalog, storage |
| `docs/DECISIONS.md` | Decisions and rationale |
| `docs/ROADMAP.md` | Next steps |
| `risk/PLAYBOOK.md` | Manual trading limits, checklist and journal |
| `risk/POSTMORTEM_2026-12.md` | Anonymized review of a 10x paper trade |
| `docs/research/BTC_EVENT_STUDY.md` | Sell-off and low-sweep study |
| `docs/research/ETF_FLOWS.md` | US spot BTC ETF flows and regimes |
| `docs/research/BTC_POSITIONING.md` | Funding, basis, OI, F&G and flags |
| `docs/dashboard.html` | Self-contained HTML dashboard |

Full index: [docs/INDEX.md](docs/INDEX.md) — bot track, portfolio research, and historical archive.

## Requirements

- Docker and Docker Compose.
- The research track runs in the pinned `research` container (pandas/numpy/scipy).
  Storage is Parquet + manifests; there is no database.
- ETF flows use a manual Farside CSV, not the ETL. See
  `data/external/etf_flows/README.md`.
- The Freqtrade image is pinned by digest in `docker-compose.yml`.
- No exchange keys are needed for paper trading: the data is public and Freqtrade runs in `dry_run`.
- Create `.env` from `.env.example`; it contains the credentials for the local watchdog API.

## Quickstart

`make help` lists all commands. Everything runs in the pinned Docker images.

**Research / portfolio track**

```bash
make ingest-data          # Binance + Yahoo + FRED → Parquet + manifests
make verify-data
make portfolio-backtest
make btc-trio
make validate-trio
make attribution
make pbo-trio
make paper-init
make paper-run
make dashboard
```

**Crypto bot track**

```bash
cp .env.example .env      # local, ignored by Git
make download
make backtest
make baselines
make validate
make validate-entry
make up
make logs
```

Equivalent without `make` (bot track):

```bash
docker compose run --rm freqtrade download-data --exchange binance --pairs BTC/USDT --timeframes 1d 4h --timerange 20170101-
docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-paper-sma50-vol.json --strategy SmaVolTargetStrategy --timerange 20170817-
docker compose run --rm research /freqtrade/research/baselines.py
docker compose run --rm research /freqtrade/research/validate.py
docker compose run --rm research /freqtrade/research/validate_entry.py
docker compose up -d
docker compose logs -f freqtrade
```

## Paper portfolio bot (20/50/30)

Portfolio simulator independent of Freqtrade: public prices (Binance + Yahoo),
monthly rebalancing, costs, SQLite state and heartbeat. No keys and no real execution.
The bot runs a **clean forward of $10,000 since 2026-12-07**, separate from the
dashboard. The dashboard shows only the **2018-2026 research backfill** (10 years).

```bash
make paper-init
make paper-run
make paper-status
make dashboard     # regenerates docs/dashboard.html
```

Details, configuration and systemd timer: `docs/PAPER_PORTFOLIO.md`.

## Bot strategies

- `SmaVolTargetStrategy` (active in paper): long when the close is above SMA50;
  volatility sizing (target 7.5% annual on entry, cap 1x, no daily rebalancing). It is the `SMA50 + VT7.5` combination.
- `SmaTrendStrategy` (baseline): SMA50/200 crossover. It is kept for comparison with
  `make backtest-trend`.

## Bot track status

- Harness aligned (entry-sized): VT7.5 train 2017-08-17 → 2024-12-31 Sharpe 1.185,
  max DD -15.7%, holdout 2025-01-01 → 2026-10-08 Sharpe 0.513, ann_log 0.034,
  max DD -7.4%. VT10 sits on the edge (-20.1%).
- On-chain CDD/fees/hashrate z30: tested as filter/sizing; no material improvement and
  PBO 0.900; not promoted.
- Donchian entry-sized (2017-10-16 → 2026-11-12): negative holdout; not promoted.
- SMA200/ADX filters on VT7.5: they lower DD but worsen holdout; PBO 1.000; not promoted.
- Entry-sized variants: VT7.5 train DD -15.7%, holdout Sharpe 0.513/-7.4%; VT5
  -11.2%/0.518 but weak; VT10 -20.1% on the edge. Paper uses VT7.5 since
  2026-11-13.
- Freqtrade backtest of `SmaVolTargetStrategy` VT7.5 (2017-10-16 to 2026-11-12,
  with protections): 89 trades, +300.80%, wallet daily Sharpe 1.21,
  wallet max underwater 15.27%, absolute drawdown 12.94%, win rate 23.6%.
- Baselines 2017-2026: `DONCH20` Sharpe 0.773, `VOLTGT20` 0.674, `MOM90` 0.502,
  `SMA200` 0.496, `HODL` 0.453.
- Active protections: `DailyLossGuard` (3% daily), `MaxDrawdown` (20%, 30 days),
  `StoplossGuard` (3 stops, 30 days) and the watchdog hard kill switch (stale data > 3d,
  daily loss > 3%, drawdown > 20%).
- Conclusion: **paper trading only**. The candidate does not have enough evidence
  for live. Next step: 3-6 months of paper and a drawdown/operations review.

## Official learning strategies

In `user_data/strategies/learning/` are `Strategy001` to `Strategy005` from the
official Freqtrade repository. 5m backtest 2024-2026: all lose
(-23% to -68%) with drawdowns of 34-74%. They are not used in paper/live; they are kept
as study material. `make official` reproduces them. DeepAlpha and FreqAI are not
installed in this phase.

## External data

`data/external/obm_capa3/` contains the 23 daily series from the OBM audit,
copied from the external OBM audit at commit `3efb1e0`. `research/onchain.py`
computes CDD/fees/hashrate z30 point-in-time for research; they are not used in paper.
NUPL/MVRV Z require realized value, which is not in the audit-only copy.

## Paper and live

- Paper: `dry_run: true`, SQLite `tradesv3.sma50vol.dryrun.sqlite`, no keys.
- External watchdog: `ops/watchdog.py`, systemd timer every 5 minutes; state in
  `state/watchdog.json`. It checks heartbeat, `data_through`, local API, equity, drawdown and daily
  loss. Hard kill switch: if there is stale data > 3 days, daily loss > 3% or drawdown
  > 20%, it attempts flatten via the local API, stops the bot and does not restart it. Alerts in
  `state/alerts.jsonl` and optionally Telegram/webhook. Resume after a kill: `make resume`.
- Live: only after the validation and paper gates; trade-only keys, no withdrawal,
  IP allowlist, subaccount and 2FA. See `docs/bot/RUNBOOK.md`.

## Reproducibility

- Freqtrade image pinned by digest.
- `.env.example` without secrets; local `.env` is ignored.
- Raw data, DBs, logs and backtests are not versioned.
- `make test-watchdog` and `make test` validate critical pieces.
- `make charts` regenerates `docs/img/` (installs matplotlib in the container; the DCA panel uses Yahoo).
- `make check-research` validates attribution + PBO against `docs/data/expected.json`
  (requires data; window 2018-01-02 → 2026-12-07).
- `research-check` workflow manual/weekly in `.github/workflows/research-check.yml`.
- Results are in `docs/` and scripts in `research/`.

## Limitations

- Finite historical sample and changing regimes.
- Simplified costs/slippage; no order book.
- No proven directional edge.
- Paper trading only; no live.

## Disclaimer

This repository is a research lab. It is not financial advice.
It is not moved to real money without an honest backtest, walk-forward, costs and paper trading.

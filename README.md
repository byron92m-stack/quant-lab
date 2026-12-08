# Quant BTC Lab

[![CI](https://github.com/byron92m-stack/quant-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/byron92m-stack/quant-lab/actions/workflows/ci.yml)
[![Dashboard](https://img.shields.io/badge/dashboard-live-76b900)](https://byron92m-stack.github.io/quant-lab/)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Demo only](https://img.shields.io/badge/trading-demo--only-76b900)

Systematic research lab for BTC/USDT, built on Freqtrade.
Scope: spot, 1d, long/flat, one position, no leverage. The goal is not
"a bot that wins", but **to build, validate, and discard strategies without self-deception**.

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
   **[docs/DATA_PIPELINE.md](docs/DATA_PIPELINE.md)** — architecture and ETL.
7. **[docs/SELECTION_BIAS.md](docs/SELECTION_BIAS.md)** — why 20/50/30 is not the
   OOS winner (PBO, rank, attribution).
8. **[docs/ALLOCATION_GRID.md](docs/ALLOCATION_GRID.md)** — full 5% grid of
   BTC/GLD/SPY with heatmaps and holdout.
9. **[docs/CASE_STUDY.md](docs/CASE_STUDY.md)**, **[docs/STRATEGY.md](docs/STRATEGY.md)**
   and **[docs/RUNBOOK.md](docs/RUNBOOK.md)** — crypto bot track and operations.

### Highlighted result

**20% BTC / 50% GLD / 30% SPY**, monthly rebalancing: **17.0% CAGR, Sharpe 0.93,
max DD -29.8%** (2018-2026, **in-sample**). But:

- **~4.2 pp of the CAGR is rebalancing premium** (buy & hold: 12.9%). It is not alpha.
- **OOS 2025-26:** the trio returns 8.3% / Sharpe 0.51; **SPY 12.5% / 0.76**.
- **PBO ≈ 0.50-0.60** and the trio ranks **81st/231** by OOS Sharpe.
- Robust base: **5/50/45** (14.4% / 1.02, holdout 0.89) or **10/50/40**
  (15.4% / 1.02, holdout 0.76). 20/50/30 only if the objective is maximum in-sample
  CAGR with -30% DD.

In 10-year DCA: 12,100 → 34,003 USD, XIRR 19.7%, account DD -24.4% (backfill).
All demo, no live and no keys. Details: [`docs/SELECTION_BIAS.md`](docs/SELECTION_BIAS.md).

## Objective

Build a **reproducible quant lab for BTC** that makes it possible to:

- formulate measurable trading hypotheses;
- validate them out-of-sample after costs;
- discard those without edge;
- keep in paper those that survive;
- operate with risk controls and traceability.

It is not an execution product nor an income source. It is research and validation
infrastructure.

## Non-goals

- Not a Bloomberg terminal nor a multi-asset product.
- Not a bot to "recover" losses nor for discretionary trading.
- Not HFT, market making nor latency arbitrage.
- Not a directional ML platform.
- Not live with real money until the validation and paper gates are complete.
- Does not promise profitability nor an edge that is not proven out-of-sample.

## Success criteria

- Reproducible research with `make` and public data.
- Strategies discarded with evidence, not opinions.
- VT7.5 in paper for 3–6 months without discretionary changes.
- Drawdown within budget (≤20%).
- Watchdog, flatten, backups and reconciliation tested.
- No move to live without positive holdout, stable paper and risk review.

## What it demonstrates

- Reproducible data, backtesting and paper trading with Docker/Freqtrade.
- Honest validation: train/holdout, costs, walk-forward, bootstrap and PBO.
- Simulation: Monte Carlo, trade bootstrap, ruin/leverage, regimes.
- Level research: volume profile, swings, ATR, confluence.
- Operations: watchdog, flatten via API, alerts, systemd.
- Multi-asset paper portfolio bot: 20/50/30 with SQLite, heartbeat and systemd.
- Documented negative results: grid, DCA, Donchian, filters, EMA/RSI, softmax.

## Architecture

```mermaid
flowchart LR
    B[Binance / public data] --> F[Freqtrade]
    F --> P[Paper trading]
    F --> R[Research / validation]
    R --> M[Monte Carlo / bootstrap]
    P --> W[Watchdog]
    W --> A[Alerts / flatten]
    R --> D[docs / results]
```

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

| Path | Contents |
|---|---|
| `config/` | Freqtrade configuration (paper/live) |
| `user_data/strategies/` | Freqtrade strategies |
| `user_data/data/` | OHLCV downloaded by Freqtrade |
| `research/` | Baselines and validation harness |
| `data/external/obm_capa3/` | On-chain series from the `obm` audit (read-only) |
| `risk/` | Risk rules and documentation |
| `ops/` | systemd service and operations |
| `docs/` | Architecture and runbook |

## Documentation

| Document | Contents |
|---|---|
| `docs/EXECUTIVE_SUMMARY.md` | **Executive summary for employers** |
| `docs/PORTFOLIO_RESULTS.md` | **Main result in one page (with charts)** |
| `docs/METHODOLOGY.md` | **Method, metrics and validation** |
| `docs/SELECTION_BIAS.md` | **PBO, OOS rank and selection bias** |
| `docs/ALLOCATION_GRID.md` | **5% BTC/GLD/SPY grid + heatmaps** |
| `docs/PAPER_PORTFOLIO.md` | **20/50/30 portfolio paper bot** |
| `docs/dashboard.html` | Self-contained HTML dashboard |
| `docs/ARCHITECTURE.md` | Two tracks and data flow |
| `docs/CASE_STUDY.md` | Case study of the BTC/Freqtrade track |
| `docs/TIMEFRAME_TEST.md` | 1d/4h/1h test |
| `docs/PORTFOLIO_TEST.md` | Multi-asset backtest |
| `docs/DCA_10Y.md` | 10-year monthly BTC DCA |
| `docs/DCA_PORTFOLIOS_10Y.md` | 10-year DCA BTC vs 60/40 vs risk budget |
| `docs/DCA_TRIO.md` | 10-year DCA 20/50/30 vs BTC/gold/SPY |
| `docs/BTC_ALLOCATION.md` | Optimal BTC weight in the portfolio |
| `docs/BTC_PAIRS.md` | BTC vs gold, bonds, cash and SPY |
| `docs/BTC_TRIO.md` | BTC + gold + SPY trio |
| `docs/TRIO_VALIDATION.md` | Walk-forward, bootstrap and sensitivity of the trio |
| `docs/STRATEGY.md` | Active strategy, baseline, protections and limitations |
| `research/README.md` | Baselines, costs, walk-forward, DSR/PBO |
| `docs/DATA.md` | Sources, coverage and external data |
| `docs/DATA_PIPELINE.md` | Direct Binance/Yahoo/FRED ETL |
| `docs/DECISIONS.md` | Decisions and their rationale |
| `docs/ROADMAP.md` | Alerts, dashboard and pending operations |
| `docs/DCA_TEST.md` | DCA benchmark vs lump sum |
| `docs/DONCHIAN_TEST.md` | Donchian entry-sized vs SMA50 |
| `docs/REGIME_TEST.md` | SMA200/ADX filters on VT7.5 |
| `docs/DOWNSIDE.md` | Conditional BTC drawdown analysis |
| `docs/UPSIDE.md` | Conditional BTC rebounds |
| `docs/DIRECTION.md` | Directional softmax: no skill |
| `docs/EMA_RSI_TEST.md` | EMA + RSI direction/momentum |
| `docs/FUNDING_CARRY.md` | Funding/basis carry: research |
| `docs/VOLUME_PROFILE.md` | Approximate Volume Profile from OHLCV |
| `docs/SUPPORT_CONFLUENCE.md` | Volume profile + swings + ATR confluence |
| `docs/ALL_LEVELS.md` | Levels from 0 to max |
| `docs/LEVEL_PROBABILITIES.md` | Probabilities by level (small sample) |
| `docs/MONTECARLO.md` | BTC and VT7.5 Monte Carlo |
| `docs/MONTECARLO_REGIME.md` | Regime-conditional Monte Carlo |
| `docs/MONTECARLO_SOFT.md` | Soft regime + pooling + 1h |
| `docs/MONTECARLO_NESTED.md` | Nested bootstrap + historical CIs |
| `docs/RUIN_LEVERAGE.md` | Ruin and leverage |
| `docs/TRADE_BOOTSTRAP.md` | VT7.5 trade bootstrap |
| `docs/STRESS_TEST.md` | VT7.5 stress test by regime |
| `docs/FUNDING_CARRY_SIM.md` | Funding carry simulation |
| `docs/FNG_DCA_TEST.md` | DCA with extreme fear/greed |
| `docs/FNG_DCA_BOOST_TEST.md` | Base DCA + boost on fear |
| `docs/MARKET_MAKING.md` | Market making: not viable retail |
| `docs/RUNBOOK.md` | Operations, watchdog, systemd and checklist |
| `risk/README.md` | Risk rules and protections |

## Requirements

- Docker and Docker Compose.
- The Freqtrade image is pinned by digest in `docker-compose.yml`.
- No exchange keys are needed for paper trading: the data is public and Freqtrade runs in `dry_run`.
- Create `.env` from `.env.example`; it contains the credentials for the local watchdog API.

## Quickstart

`make help` lists the main commands.

```bash
cp .env.example .env   # local, ignored by Git; needed for docker compose
make download
make backtest
make baselines
make validate
make validate-entry
make up
make logs
```

Equivalent without `make`:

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

## Strategies

- `SmaVolTargetStrategy` (active in paper): long when the close is above SMA50;
  volatility sizing (target 7.5% annual on entry, cap 1x, no daily rebalancing). It is the `SMA50 + VT7.5` combination.
- `SmaTrendStrategy` (baseline): SMA50/200 crossover. It is kept for comparison with
  `make backtest-trend`.

## Current status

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
copied from `<obm>/capa3` at commit `3efb1e0`. `research/onchain.py`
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
  IP allowlist, subaccount and 2FA. See `docs/RUNBOOK.md`.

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

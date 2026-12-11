# Architecture

The repo has **two execution tracks** and **four data routes**. They share
public data, Docker and tests, but not files.

**Execution tracks**

1. **Research / portfolio:** direct ETL → Parquet → backtest and validation →
   dashboard.
   - The paper portfolio is a separate price route inside this track:
     Binance/Yahoo → paper SQLite → dashboard.
2. **Crypto bot (Freqtrade):** OHLCV → VT7.5 strategy → dry-run → watchdog.

Keeping them separate avoids mixing a multi-asset portfolio engine with a per-pair bot.

**Data routes**

| Route | Objective | Output | Feeds |
|---|---|---|---|
| Bot OHLCV (Freqtrade) | Backtest/dry-run the BTC strategy; volume profile | `user_data/data/binance/*.feather` | Bot, volume profile |
| Research ETL (Binance/Yahoo/FRED) | Multi-asset returns, risk and validation | `data/processed/*.parquet` + manifests | Portfolio, research, dashboard |
| Paper prices (Binance/Yahoo direct) | Daily closes for the paper account | `state/portfolio-paper.sqlite` | Paper bot, dashboard |
| External manual (Farside, OBM, F&G/funding) | ETF flow, on-chain and sentiment context | `data/external/...` | ETF analysis, risk context |

The portfolio does **not** use the bot feather; the bot does **not** use the
portfolio Parquet. The paper bot fetches Binance/Yahoo directly and does **not**
read the research Parquet; `make paper-check` validates its local state, while
`make verify-data` covers the research Parquet. ETF flows are joined to BTC daily
by date in `research/etf_flows.py` and never become a portfolio weight. Details:
[`DATA_PIPELINE.md`](DATA_PIPELINE.md).

```mermaid
flowchart LR
    FD[Freqtrade download] --> OH[("feather")] --> BOT[Bot / volume profile]
    ETL[quantlab.data.ingest] --> PQ[("Parquet")] --> PORT[Portfolio]
    PQ --> EF[etf_flows.py]
    CSV[Farside CSV] --> EF --> CTX[Risk context]
```

## Overview

```mermaid
flowchart LR
    subgraph S["Automated public data"]
        B[Binance]
        Y[Yahoo Finance]
        F[FRED]
    end

    subgraph R["Research / portfolio"]
        ETL["Direct ETL<br/>quantlab.data.ingest"] --> P[("Parquet<br/>+ manifests")]
        P --> BT["Portfolio backtest<br/>quantlab.portfolio.backtest"]
        P --> RES["Research<br/>pairs · trio · DCA · validation"]
        PB["Paper portfolio bot<br/>SQLite + heartbeat"]
        PB --> DASH["HTML dashboard"]
        BT --> DOCS["docs/*.md + charts"]
        RES --> DOCS
    end

    subgraph Q["Crypto bot (Freqtrade)"]
        FD["download-data"] --> OH[("OHLCV<br/>feather")]
        OH --> ST["VT7.5 strategy"]
        ST --> DRY["dry-run / paper"]
        DRY --> WD["Watchdog + alerts"]
    end

    B --> ETL
    Y --> ETL
    F --> ETL
    B --> PB
    Y --> PB
    B --> FD
```

Equivalent text for the two portfolio routes:

```text
Research: Binance / Yahoo / FRED
        │
        ▼
Direct ETL (src/quantlab/data)
        │
        ▼
data/processed/*.parquet + data/catalog/manifests
        │
        ├── portfolio backtest (src/quantlab/portfolio/backtest.py)
        ├── research (pairs, trio, DCA, walk-forward, bootstrap)
        └── dashboard research cards

Paper: Binance / Yahoo (direct)
        │
        ▼
paper portfolio bot (src/quantlab/portfolio/paper.py → SQLite)
        │
        ▼
dashboard (research/make_dashboard.py → docs/dashboard.html)
```

## Components

| Component | Responsibility | Path |
|---|---|---|
| ETL | Downloads Binance/Yahoo/FRED and writes Parquet + manifests | `src/quantlab/data/` |
| Config | Research window (`RESEARCH_START`, `TRAIN_END`) and the canonical paper target | `src/quantlab/config.py`, `src/quantlab/portfolio/target.py` |
| Portfolio engine | Weights, rebalancing, costs, metrics | `src/quantlab/portfolio/backtest.py` |
| Research | Pairs, trio, frontier, DCA, validation, attribution, PBO | `research/` |
| Paper engine | Pure rebalance, cost and mark-to-market accounting | `src/quantlab/portfolio/paper_engine.py` |
| Paper store | SQLite schema, account, positions, history and trades | `src/quantlab/portfolio/paper_store.py` |
| Paper bot | Fetch, orchestration, heartbeat and reporting | `src/quantlab/portfolio/paper.py` |
| Paper CLI | `init / run / status / check / reset` | `src/quantlab/cli/paper_portfolio.py` |
| Dashboard data | Read-only paper/backfill snapshot and research cards | `src/quantlab/portfolio/snapshot.py` |
| Dashboard | Self-contained HTML from a snapshot | `research/make_dashboard.py` |
| Freqtrade | OHLCV download, backtest and dry-run | `user_data/`, `config/` |
| ETF flows | Manual Farside CSV, flow metrics and regimes | `research/etf_flows.py` |
| Operations | Watchdog, systemd, alerts | `ops/` |
| Tests/CI | Rebalancing, costs, idempotency, watchdog | `tests/`, `.github/` |

The headline weights are owned by `TARGET_WEIGHTS` in
`src/quantlab/portfolio/target.py`. `config/portfolio-paper.json` remains the
runtime input for the paper bot, and a test keeps the shipped config equal to the
canonical constant.

The dashboard reads a read-only `DashboardSnapshot` from
`src/quantlab/portfolio/snapshot.py`; `research/make_dashboard.py` only renders
it. `PaperPortfolio` now composes the pure `paper_engine` and the SQLite
`paper_store`, so the dashboard, accounting and persistence have separate seams.

## Data contracts

`data/processed/prices_daily.parquet`:

```text
date, open, high, low, close, adj_close, volume, asset, source
```

`data/processed/macro_daily.parquet`:

```text
date, value, series
```

Rules:

- Dates in UTC normalized to day.
- ETFs use `adj_close`; BTC uses `close` (Binance does not pay dividends).
- The portfolio aligns by **common dates**; no forward-fill for trading.
- Manifests store source, rows, range and checksum.
- `data/`, `state/` and `research/out/` are outside Git.

## Runtime

| Service | Command | Notes |
|---|---|---|
| Freqtrade paper | `make up` / `make logs` | `dry_run`, no keys |
| Research | `docker compose run --rm research …` | Image pinned by digest |
| Paper portfolio | `make paper-run` or systemd timer | Writes `state/` |
| Attribution | `make attribution` | Rebalancing vs buy & hold + OOS |
| Selection | `make pbo-trio` | PBO CSCV and OOS rank |
| Policy | `make policy-optimum` | Optimal buy & hold vs rebalanced |
| Data | `make verify-data` | Manifest checksums |
| Dashboard | `make dashboard` | Static HTML in `docs/` |
| Tests | `make test` | Watchdog + research unittest |
| Research close | `make check-research` | Attribution + PBO against `docs/data/expected.json` |

Systemd:

- `quant-freqtrade.service`: brings up the bot.
- `quant-watchdog.timer`: checks health every 5 min.
- `quant-portfolio-paper.timer`: runs the paper portfolio every hour.

These units are for a single-user local machine. The `docker` group is
root-equivalent on the host; for a shared host, use rootless Docker or a
restricted socket proxy instead of `SupplementaryGroups=docker`.

## Security and scope

- **Demo only:** there are no real orders or exchange keys in research.
- `.env` is gitignored; `.env.example` contains no secrets.
- Live keys, if ever used: trade-only, no withdrawal, IP allowlist,
  subaccount and 2FA.
- The paper portfolio is a **simulation**; the dashboard is a snapshot of that state.

## Gates

Nothing moves to more risk unless it meets:

- backtest with costs and without look-ahead;
- walk-forward with an OOS window;
- comparison against 60/40, 100% BTC and equal weight;
- max drawdown within budget;
- stable paper and tested operations.

## Boundary with `obm`

`obm` is a separate on-chain audit. The lab does not modify it; it only reads
a versioned copy in `data/external/obm_capa3/` with hashes. Those series are not
used in the portfolio or in paper.

# Executive summary — multi-asset quant lab

**For:** portfolio review / technical interview.
**In one line:** reproducible lab that builds, validates and discards systematic
portfolios with public data, runs them in paper and documents also what does
not work.

**Dashboard live:** https://byron92m-stack.github.io/quant-lab/ ·
**Repo:** https://github.com/byron92m-stack/quant-lab

> Demo only. No keys, no orders, no real money.

## 1. The problem

How to allocate **BTC, gold and SPY** to maximize return per unit of drawdown,
and how to know whether the result holds out-of-sample instead of being overfitting?

## 2. What I built

| Layer | What it does | Where |
|---|---|---|
| ETL | Binance + Yahoo + FRED → Parquet + verified manifests | `src/quantlab/data/`, `docs/DATA_PIPELINE.md` |
| Research | Pairs, trio, frontier, DCA, walk-forward, bootstrap, PBO | `research/`, `docs/research/BTC_TRIO.md`, `docs/TRIO_VALIDATION.md` |
| Portfolio engine | Weights, rebalancing, costs, metrics | `src/quantlab/portfolio/backtest.py` |
| Paper bot | 20/50/30 account in SQLite, monthly rebalancing, heartbeat | `src/quantlab/portfolio/paper.py`, `docs/PAPER_PORTFOLIO.md` |
| Dashboard | Self-contained HTML with equity, DD, heatmap, trades and honest reading | `docs/dashboard.html` |
| Operations | Docker, tests, CI, systemd timer | `Makefile`, `tests/`, `.github/`, `ops/systemd/` |

## 3. Main result (full sample)

Portfolio **20% BTC / 50% GLD / 30% SPY**, monthly rebalancing, 10 bps, 2018-2026:

| Portfolio | CAGR | Sharpe | Max DD | Holdout Sharpe |
|---|---:|---:|---:|---:|
| **20/50/30** | **17.2%** | **0.94** | **-29.7%** | 0.50 |
| 100% BTC | 14.0% | 0.53 | -81.0% | -0.60 |
| 100% GLD | 12.1% | 0.75 | -34.9% | 0.86 |
| 100% SPY | 13.4% | 0.75 | -33.7% | 0.76 |
| 60/40 SPY-TLT | 7.5% | 0.66 | -27.6% | 0.68 |

**This is a full-sample backtest.** Weights were selected on 2018-2024; the
2025-26 holdout is shown separately and was not used in selection. It is not a
forward expectation nor proven alpha.

## 4. What the full sample does not say

### 4.1 The 17% is, to a large extent, rebalancing premium

| Portfolio | CAGR | Sharpe | Max DD |
|---|---:|---:|---:|
| 20/50/30 rebalanced | 17.2% | 0.94 | -29.7% |
| 20/50/30 buy & hold | 12.9% | 0.69 | -39.7% |
| 20/50/30 without costs | 17.3% | 0.94 | -29.7% |

**+4.3 pp of CAGR, +0.25 Sharpe and +10.0 pp of DD** come from rebalancing/diversification,
not from choosing assets. Costs explain 0.09 pp.

### 4.2 Out-of-sample 2025-26: the trio does not win

| Portfolio | CAGR | Sharpe | Max DD |
|---|---:|---:|---:|
| 20/50/30 | 8.1% | 0.50 | -24.5% |
| 100% SPY | **12.5%** | **0.76** | **-18.8%** |
| 100% GLD | **20.4%** | **0.86** | -34.9% |
| 60/40 SPY-TLT | 7.7% | 0.68 | -11.4% |
| 100% BTC | -29.7% | -0.60 | -63.5% |

In 2025-26 **SPY dominates the trio in return, Sharpe and DD**. The phrase "beats gold and
SPY in return and DD" is only true in the full sample.

### 4.3 Selection bias

- 20/50/30 is the argmax of **231 portfolios** with DD ≤ -30% in train.
- **PBO CSCV ≈ 0.50-0.60**; the trio ranks **81st/231** by OOS Sharpe.
- The best train Sharpe is **10/55/35**, with holdout **13.0% / 0.76 / -23.4%**
  (rank 39/231), better than 20/50/30.
- Conclusion: 20/50/30 is a selection-window candidate; for a robust base,
  **5/50/45** (14.5% / 1.03, holdout 0.89) or **10/50/40** (15.5% / 1.02, holdout
  0.76). Without BTC, 0/55/45 has holdout 1.01.

### 4.4 The optimum depends on the policy

The 12.9% is buy & hold 20/50/30, not a drop from the rebalanced 17.2%.

| Policy | Objective | Portfolio | CAGR | Sharpe | DD | Holdout |
|---|---|---|---:|---:|---:|---:|
| Buy & hold | Max CAGR DD ≤ 30% | 5/15/80 | 13.2% | 0.80 | -29.3% | 0.60 |
| Buy & hold | Max Sharpe | 0/55/45 | 12.7% | 0.94 | -21.7% | 0.94 |
| Rebalanced | Max CAGR DD ≤ 30% | 20/50/30 | 17.2% | 0.94 | -29.7% | 0.50 |
| Rebalanced | Max Sharpe | 5/50/45 | 14.5% | 1.03 | -20.6% | 0.89 |

Detail: `docs/SELECTION_BIAS.md`, `docs/PORTFOLIO_RESULTS.md` and the full grid
in `docs/ALLOCATION_GRID.md`.

## 5. What it demonstrates (for an employer)

- **Data engineering:** direct ETL, Parquet, manifests with checksum, FRED with retry,
  coverage and warnings.
- **Portfolio & risk:** weights, caps, vol target, drawdown, Calmar, DCA/XIRR,
  rebalancing vs buy & hold attribution.
- **Validation:** train/holdout, walk-forward, block bootstrap, sensitivity,
  PBO and OOS rank.
- **Software:** Docker, CLI, SQLite, tests, CI, systemd, self-contained HTML.
- **Judgment:** documents negative results, selection bias, partial data
  and limits; does not sell an edge that does not exist.

## 6. Limits

- Backtest and paper, **not live**; a single historical window (2018-2026).
- The 17% depends on the start: with data from 2017-08, ~20.5%.
- The -30% can be -40% in a bad sequence (bootstrap).
- No taxes, no real slippage, no order book.
- The bot runs a **$10,000 forward since 2026-12-07**, separate from the dashboard.
  The dashboard shows the 2018-2026 research backfill.
- There is no directional alpha; it is asset allocation and risk management.

## 7. Where to look

| Document | What for |
|---|---|
| [`docs/dashboard.html`](dashboard.html) | Visual view of the paper bot |
| [`docs/PORTFOLIO_RESULTS.md`](PORTFOLIO_RESULTS.md) | Results, attribution and OOS |
| [`docs/METHODOLOGY.md`](METHODOLOGY.md) | Method, metrics and validation |
| [`docs/SELECTION_BIAS.md`](SELECTION_BIAS.md) | PBO, OOS rank and selection |
| [`docs/TRIO_VALIDATION.md`](TRIO_VALIDATION.md) | Walk-forward, bootstrap and sensitivity |
| [`docs/PAPER_PORTFOLIO.md`](PAPER_PORTFOLIO.md) | Paper bot (backfill + forward) |
| [`docs/ARCHITECTURE.md`](ARCHITECTURE.md) | Architecture and data flow |
| [`docs/DATA_PIPELINE.md`](DATA_PIPELINE.md) | ETL, sources and storage |

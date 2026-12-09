# Portfolio & risk results — one page

**Interactive dashboard:** [live](https://byron92m-stack.github.io/quant-lab/) ·
[dashboard.html](dashboard.html) · **Paper bot:** [PAPER_PORTFOLIO.md](PAPER_PORTFOLIO.md)

**Question:** what mix of BTC, gold and SPY maximizes return per unit of
drawdown, and does the result hold out-of-sample?

## Short answer (honest)

**Decision (2026-12-08):** the author keeps **20/50/30** as the paper base for
maximum CAGR in the 2018-2024 selection window, accepting a -30% target DD and
-40% stress. It is not live.

**20/50/30 is the best in the selection window under DD ≤ -30%, but it is not
the best OOS.**
The 17.0% includes **~4.2 pp of rebalancing premium**, not alpha. In 2025-26 the
trio did **8.3% / Sharpe 0.51**; **SPY did 12.5% / 0.76** and **gold 20.4% / 0.86**.
The selection of 231 portfolios has **PBO ≈ 0.50-0.60** and the trio ranks **81st/231**
by OOS Sharpe. For a robust base: **5/50/45** (14.4% / 1.02, holdout 0.89)
or **10/50/40** (15.4% / 1.02, holdout 0.76). 20/50/30 only if the objective is
maximum selection-window CAGR.

## 1. The portfolio vs alternatives (full sample)

![Equity and drawdown](img/equity.png)

| Portfolio | CAGR | Vol | Sharpe | Max DD | Holdout Sharpe |
|---|---:|---:|---:|---:|---:|
| **20/50/30** | **17.0%** | 18.8% | **0.93** | **-29.8%** | 0.51 |
| 100% BTC | 14.0% | 63.7% | 0.53 | -81.0% | -0.60 |
| 100% GLD | 12.1% | 17.3% | 0.75 | -34.9% | 0.86 |
| 100% SPY | 13.4% | 19.1% | 0.75 | -33.7% | 0.76 |
| 60/40 SPY-TLT | 7.4% | 12.1% | 0.65 | -27.7% | 0.68 |

2018-01-02 → 2026-12-07, monthly rebalancing, 10 bps. Holdout = 2025-2026.
Weights were selected on 2018-2024; the holdout was not used in selection.

**Note:** "beats gold and SPY in return and DD" is true **in the full sample**. In the
2025-26 holdout, SPY dominates on all three metrics. See §3.

## 2. Attribution: the 17% is not alpha

| Portfolio | CAGR | Sharpe | Max DD |
|---|---:|---:|---:|
| 20/50/30 rebalanced | **17.0%** | **0.93** | **-29.8%** |
| 20/50/30 buy & hold | 12.9% | 0.69 | -39.7% |
| 20/50/30 without costs | 17.1% | 0.94 | -29.7% |

- **Rebalancing premium: +4.2 pp of CAGR, +0.24 Sharpe, +9.9 pp of DD.**
- Costs: 0.09 pp of CAGR. They are not the problem.
- The excess over buy & hold is **diversification/rebalancing**, not asset
  selection nor timing. It is real, but it is a risk premium, not alpha.

## 3. OOS reality check 2025-26

| Portfolio | CAGR | Sharpe | Max DD |
|---|---:|---:|---:|
| 20/50/30 | 8.3% | 0.51 | -24.3% |
| 100% SPY | **12.5%** | **0.76** | **-18.8%** |
| 100% GLD | **20.4%** | **0.86** | -34.9% |
| 60/40 SPY-TLT | 7.7% | 0.68 | -11.4% |
| 100% BTC | -29.7% | -0.60 | -63.5% |
| 20/50/30 buy & hold | -0.5% | 0.09 | -28.0% |

In 2025-26, **SPY beats the trio in return, Sharpe and DD**. Gold has more
return but worse DD. The trio is not "the best portfolio" out of sample; it is a
diversified portfolio that reduces BTC's DD, nothing more.

### 3.1 The optimum depends on the policy and the objective

The 17% is the **rebalanced** portfolio; the 12.9% is the same portfolio **without
rebalancing**. They are different policies and the optimum is not the same.

| Policy | Objective | Portfolio | CAGR | Sharpe | Max DD | Holdout Sharpe |
|---|---|---|---:|---:|---:|---:|
| Buy & hold | Max CAGR with DD ≤ 30% | 5/15/80 | 13.2% | 0.80 | -29.3% | 0.60 |
| Buy & hold | Max Sharpe | 0/55/45 | 12.7% | 0.94 | -21.7% | **0.94** |
| Rebalanced | Max CAGR with DD ≤ 30% | **20/50/30** | **17.0%** | 0.93 | -29.8% | 0.51 |
| Rebalanced | Max Sharpe | **5/50/45** | 14.4% | **1.02** | -20.8% | **0.89** |
| Rebalanced | Max Sharpe without BTC | 0/55/45 | 13.2% | 0.98 | -20.8% | **1.01** |

Finalists, full / holdout:

| Portfolio | BH CAGR | BH Sharpe | BH hold. Sharpe | REB CAGR | REB Sharpe | REB hold. Sharpe |
|---|---:|---:|---:|---:|---:|---:|
| 20/50/30 | 12.9% | 0.69 | 0.09 | **17.0%** | 0.93 | 0.51 |
| 15/45/40 | 12.9% | 0.75 | 0.24 | 16.3% | 0.98 | 0.63 |
| 10/50/40 | 12.8% | 0.83 | 0.44 | 15.4% | 1.02 | 0.76 |
| **5/50/45** | 12.8% | 0.90 | 0.68 | 14.4% | **1.02** | **0.89** |
| 0/55/45 | 12.7% | 0.94 | 0.94 | 13.2% | 0.98 | **1.01** |

Reading:

- **If you rebalance**, the maximum CAGR with DD ≤ 30% is 20/50/30, but the maximum
  Sharpe is **5/50/45** (14.4% / 1.02 / -20.8%, holdout 0.89) or **0/55/45**
  (13.2% / 0.98 / -20.8%, holdout 1.01). Less CAGR, much better OOS and less DD.
- **If you do not rebalance**, the optimum is mostly SPY: 0/55/45 for Sharpe,
  5/15/80 for CAGR with DD ≤ 30%. The 20% BTC is not buy & hold optimal.
- **The 12.9% is not "your return dropped"**: it is the 20/50/30 without rebalancing. The
  rebalanced portfolio still gives 17% over the full sample, but its OOS is 8.3%.
- For a robust base: **5/50/45** or **10/50/40**; 20/50/30 only if the explicit
  objective is maximum selection-window CAGR accepting -30% DD and weak OOS.
- Reproduce: `make policy-optimum` (`research/policy_optimum.py`).

## 4. How much BTC to add

![Risk-return frontier](img/frontier.png)

| Objective | Best portfolio | CAGR | Sharpe | Holdout Sharpe |
|---|---|---:|---:|---:|
| DD ≤ 25% | 10/35/55 | 15.5% | 0.99 | 0.74 |
| DD ≤ 30% | **20/50/30** | **17.0%** | **0.93** | 0.51 |
| DD ≤ 40% | 30/30/40 | 18.4% | 0.83 | 0.22 |
| Maximum CAGR | 50/30/20 | 19.5% | 0.70 | -0.13 |

The maximum CAGR is at **50-55% BTC**, but it pays -54% DD and negative holdout.
The 50% is a ceiling on return, not on risk.

Full table in 5% steps and heatmaps: [ALLOCATION_GRID.md](ALLOCATION_GRID.md).

**100 USD invested at the start (2018-01-02):** 20/50/30 → **$407**; 5/50/45 → $332;
0/50/50 → $304; 100% BTC → $323. In 2025-26, 100 USD → **$117 / $131 / $136 / $51**.
All rebalanced monthly, 10 bps.

## 5. DCA 100 USD/month for 10 years

![DCA](img/dca.png)

| Portfolio | Invested | Final value | ROI | XIRR | Account DD |
|---|---:|---:|---:|---:|---:|
| 100% BTC | 12,100 | **66,523** | 450% | **32.1%** | -79.4% |
| 100% GLD | 12,100 | 24,560 | 103% | 13.6% | -32.5% |
| 100% SPY | 12,100 | 23,231 | 92% | 12.6% | -32.6% |
| **20/50/30** | 12,100 | **34,003** | **181%** | **19.7%** | **-24.4%** |

2016-12 → 2026-12, 121 months. The trio beats gold and SPY in return and DD in this
window; BTC wins in absolute return with -79% drawdown. The window includes the 2017
BTC bull: do not extrapolate the 19.7%.

## 6. Does it hold out-of-sample?

![Validation](img/validation.png)

- **Rolling 3 years:** 12 windows, **100% with positive CAGR**, worst DD -29.8%.
- **Bootstrap (1,500 resamples):** CAGR p5-p95 = 5.4%-32.2%; Sharpe median 0.95;
  **~50% probability of breaking -30%** and **15-21% of reaching -40%**.
- **Walk-forward with annual reselection:** 14.1% OOS vs **15.0% with fixed weights**.
  Re-optimizing every year **worsens** the result.
- **Selection bias (PBO):** **0.60 / 0.50 / 0.55** for S=6/8/10; the trio ranks
  **81st/231** by OOS Sharpe. The best train Sharpe is **10/55/35**, and its holdout
  is **13.2% / 0.76 / -23.3%** (rank 38/231), better than 20/50/30.
  Detail: [SELECTION_BIAS.md](SELECTION_BIAS.md).

## 7. What this does NOT prove

- It is not a 17% promise: the 2025-26 holdout returns 8.3% and the bootstrap has a 4-5% tail.
- The -30% is not a hard limit: plan for -40%.
- A single window (2018-2026), dominated by 2022 and the 2025-26 crash.
- The window is a choice: with data from 2017-08 the same code gives ~20.5%.
- No taxes, no real slippage, no order book.
- There is no directional alpha; it is asset allocation and risk management.
- The dashboard shows the **2018-2026 research backfill** as the main view and
  a **$10,000 forward since 2026-12-07** card; it does not mix the two
  (see [PAPER_PORTFOLIO.md](PAPER_PORTFOLIO.md)).

## 8. Reproduce

```bash
make ingest-data          # public data to Parquet
make portfolio-backtest   # multi-asset portfolio
make btc-trio             # trio grid
make validate-trio        # walk-forward + bootstrap + sensitivity
make attribution          # rebalancing vs buy & hold + OOS
make pbo-trio             # PBO / selection rank
make policy-optimum       # buy & hold vs rebalanced optimum
make dca-trio             # 10-year DCA
make charts               # regenerates docs/img/
make dashboard            # regenerates docs/dashboard.html
make test
```

## 9. Related documents

| Document | Contents |
|---|---|
| `docs/METHODOLOGY.md` | Method, metrics and validation |
| `docs/SELECTION_BIAS.md` | PBO, OOS rank and selection bias |
| `docs/TRIO_VALIDATION.md` | Walk-forward, bootstrap and sensitivity |
| `docs/research/BTC_TRIO.md` | Full grid and frontier |
| `docs/research/DCA_TRIO.md` | 10-year DCA |
| `docs/PAPER_PORTFOLIO.md` | Paper bot (backfill + forward) |
| `docs/EXECUTIVE_SUMMARY.md` | Summary for employers |

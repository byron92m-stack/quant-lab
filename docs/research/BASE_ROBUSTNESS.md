# Base robustness — 20/50/30 vs lower-BTC allocations

Date: 2026-12-11. Window: 2018-01-02 → 2026-12-07. Monthly rebalance, 10 bps.
Train ≤ 2024-12-31; OOS 2025-26. Research only: no weights changed.

## Verdict

**By risk-adjusted metrics, 20/50/30 is not the robust base; by the author's
risk profile, it is the chosen base.** It has the highest full-sample drawdown,
the lowest full Sharpe and Calmar of the candidates, OOS rank 81/231, and a
~50-56% bootstrap chance of breaking -30% DD.

**5/50/45 is the robust alternative if the objective is risk-adjusted
consistency.** It has the best full Sharpe (1.03) and Calmar (0.70), the lowest
full drawdown (-20.6%), OOS 14.9% / 0.89 / -20.3%, OOS rank 17/231, and a
bootstrap DD tail of 11-14% (not 50-56%).

**10/50/40 is the growth compromise**: 15.5% CAGR, 1.02 Sharpe, -23.4% DD, OOS
12.7% / 0.76, rank 40/231, and a ~22% bootstrap chance of breaking -30%.

**0/55/45 wins the OOS and bootstrap tail but removes BTC**; it is a benchmark,
not the base.

**Decision (2026-12-11): keep 20/50/30.** The author prioritizes historical
upside/CAGR and accepts the -30% target, the -40% stress, the weak 2025-26 OOS
and PBO ~0.5-0.6. 5/50/45 remains the fallback if risk tolerance falls; 10/50/40
is the growth compromise. No weights changed.

## Full sample and holdout

| Candidate | Full CAGR | Full Sharpe | Full DD | OOS CAGR | OOS Sharpe | OOS DD | OOS rank | Turnover/yr | Cost/yr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **20/50/30** | **17.22%** | 0.94 | **-29.70%** | 8.14% | 0.50 | -24.49% | 81 / 231 | 0.75 | 0.075% |
| 15/45/40 | 16.48% | 0.99 | -26.99% | 10.02% | 0.62 | -21.43% | 66 / 231 | 0.66 | 0.066% |
| 10/50/40 | 15.51% | 1.02 | -23.44% | 12.65% | 0.76 | -21.70% | 40 / 231 | 0.57 | 0.057% |
| **5/50/45** | 14.48% | **1.03** | **-20.64%** | **14.90%** | **0.89** | **-20.32%** | **17 / 231** | 0.49 | 0.049% |
| 0/55/45 | 13.27% | 0.99 | -20.72% | **17.55%** | **1.01** | -20.72% | **4 / 231** | 0.41 | 0.041% |

Costs are not the issue: the range is 0.04-0.08% CAGR per year. Lower BTC has
slightly lower turnover and cost.

## Rolling 3-year windows

Twelve overlapping windows, 6-month step:

| Candidate | Windows positive | Median CAGR | Min CAGR | Median Sharpe | Worst 3y DD |
|---|---:|---:|---:|---:|---:|
| 20/50/30 | 100% | 20.5% | 11.6% | 1.05 | -29.7% |
| 15/45/40 | 100% | 18.7% | 10.9% | 1.07 | -27.0% |
| 10/50/40 | 100% | 16.3% | 9.4% | 1.10 | -23.4% |
| 5/50/45 | 100% | 14.5% | 8.2% | 1.08 | -20.6% |
| 0/55/45 | 100% | 12.7% | 6.5% | 1.01 | -19.3% |

20/50/30 has the highest median CAGR but the worst 3-year drawdown. 5/50/45
keeps a positive CAGR in every window with a much lower drawdown.

## Bootstrap tail

Circular block bootstrap, 1,500 resamples, 21-day and 63-day blocks:

| Candidate | DD < -30% (21d / 63d) | DD p5 (21d / 63d) | CAGR p5 (21d / 63d) | Sharpe p5 (21d / 63d) |
|---|---:|---:|---:|---:|
| 20/50/30 | **49.8% / 56.3%** | -48.6% / -49.1% | 5.6% / 4.3% | 0.37 / 0.31 |
| 15/45/40 | 34.9% / 37.8% | -44.4% / -43.0% | 6.3% / 5.4% | 0.42 / 0.38 |
| 10/50/40 | 21.7% / 22.4% | -39.2% / -37.5% | 6.6% / 6.2% | 0.48 / 0.45 |
| **5/50/45** | **14.2% / 11.5%** | **-36.5% / -33.2%** | 6.6% / 6.6% | 0.50 / 0.50 |
| 0/55/45 | 10.7% / 6.1% | -33.7% / -30.8% | 5.9% / 6.5% | 0.46 / 0.51 |

The -30% budget is not robust for 20/50/30. It is roughly a coin flip in the
bootstrap. 5/50/45 is not risk-free, but its tail is much shallower.

## Subperiods

Cells are CAGR / Sharpe / max DD within the period:

| Period | 20/50/30 | 10/50/40 | 5/50/45 |
|---|---:|---:|---:|
| 2018-2020 | 21.7% / 1.07 / -26.5% | 18.1% / 1.15 / -20.9% | 16.1% / 1.13 / -20.6% |
| 2021-2022 | -1.4% / 0.03 / -29.7% | -0.2% / 0.07 / -23.4% | **0.3% / 0.09 / -20.4%** |
| 2023-2024 | 42.7% / 2.49 / -7.6% | 32.6% / 2.49 / -7.5% | 27.7% / 2.36 / -7.5% |
| 2025-2026 | 8.1% / 0.50 / -24.5% | 12.7% / 0.76 / -21.7% | **14.9% / 0.89 / -20.3%** |

The full-sample advantage of 20/50/30 is loaded in 2018-2020 and 2023-2024. It
is the worst candidate in the 2021-22 crash and in the 2025-26 holdout.
5/50/45 gives up some of the strong years but is consistently less bad in the
weak ones.

## Selection bias

The PBO is **0.50-0.60** and the 20/50/30 OOS rank is **81/231**. All candidates
come from the same 231-portfolio grid, so their OOS ranks are descriptive, not
independent proof. In particular, 0/55/45 benefits from gold's 2025-26 run and
removes the BTC thesis. 5/50/45 is the max-Sharpe portfolio of the grid and the
smallest BTC allocation that still holds BTC.

## Recommendation

| Objective | Base |
|---|---|
| Maximum in-sample CAGR under DD ≤ -30% | **20/50/30** (chosen base) |
| Robust risk-adjusted, retain BTC | **5/50/45** (fallback if risk tolerance falls) |
| More growth, some BTC | **10/50/40** (growth compromise) |
| No-BTC benchmark | 0/55/45 |

The paper base is 20/50/30. The decision is recorded in
[`../DECISIONS.md`](../DECISIONS.md). Switching to 5/50/45 or 10/50/40 would be a
**metric-changing decision**: it changes the paper weights, backfill and
dashboard, so it needs its own approval and re-baseline.

## Reproduce

```bash
make base-robustness
```

Output: `research/out/base_robustness.json`.

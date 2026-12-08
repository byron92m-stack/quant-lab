# Validation of the 20/50/30 trio (BTC/GLD/SPY)

Date: 2026-12-08. Data 2018-01-02 → 2026-12-07. Monthly rebalance, 10 bps.
Candidate: **BTC 20% / GLD 50% / SPY 30%**.

Stated objective: DD ≤ 30% with the highest possible CAGR.

## Base result

| Period | CAGR | Vol | Sharpe | Max DD | Calmar |
|---|---:|---:|---:|---:|---:|
| Full 2018-2026 | **17.0%** | 18.8% | **0.93** | **-29.8%** | 0.57 |
| Holdout 2025-26 | 8.3% | 19.5% | 0.51 | -24.3% | 0.34 |

The full confirms the 17% / -30%. The holdout already warns: **8.3% and Sharpe 0.51**.

## 1. Rolling 3 years (12 windows, 6-month step)

- CAGR > 0: **100% of windows**.
- DD worse than -30%: **0% of windows**; worst DD -29.8%.
- Median CAGR: **20.2%**; range 11.3%–41.2%.
- Median Sharpe 1.02; range 0.69–2.37.

Consistent over time, but these are overlapping in-sample windows.

## 2. Walk-forward (annual reselection, DD ≤ 30% constraint)

Each year the weights are chosen only with past data, maximizing CAGR subject to DD ≥ -30%.

| Test year | Chosen weights | OOS CAGR | OOS Sharpe | OOS DD |
|---|---|---:|---:|---:|
| 2021 | BTC 20 / GLD 20 / SPY 60 | 33.6% | 1.53 | -10.2% |
| 2022 | BTC 20 / GLD 20 / SPY 60 | **-26.0%** | -1.10 | -28.9% |
| 2023 | BTC 20 / GLD 50 / SPY 30 | 40.2% | 2.60 | -7.7% |
| 2024 | BTC 20 / GLD 50 / SPY 30 | 45.1% | 2.38 | -7.2% |
| 2025 | BTC 20 / GLD 50 / SPY 30 | 34.8% | 1.95 | -9.4% |
| 2026 | BTC 20 / GLD 80 / SPY 0 | **-19.9%** | -0.64 | **-33.5%** |

| Strategy (same OOS 2021-2026) | CAGR | Sharpe | DD |
|---|---:|---:|---:|
| **Fixed weights 20/50/30** | **15.0%** | **0.86** | **-29.8%** |
| Annual reselection (WF) | 14.1% | 0.75 | **-33.5%** |
| 100% BTC | 8.7% | 0.43 | -76.6% |
| 60/40 SPY-TLT | 4.6% | 0.43 | -27.7% |

**Key finding:** annual reselection **made the result worse**. In 2026 it chose 80% gold
and broke the -30% (DD -33.5%). The fixed weights beat the optimizer. Re-optimizing
every year is not worthwhile.

## 3. Block bootstrap (1500 resamples)

| Block | CAGR p5 / p50 / p95 | Sharpe p5 / p50 / p95 | DD p5 / p50 / p95 |
|---|---|---|---|
| 21 days | 5.4 / 18.0 / 32.2% | 0.36 / 0.95 / 1.56 | -48.7 / -30.1 / -20.0% |
| 63 days | 4.1 / 17.8 / 33.3% | 0.30 / 0.94 / 1.58 | -49.7 / -31.6 / -22.3% |

Probabilities:

| Event | 21-day block | 63-day block |
|---|---:|---:|
| CAGR > 0 | 99% | 98% |
| CAGR > 10% | 86% | 82% |
| Sharpe > 0.75 | 69% | 70% |
| **DD worse than -30%** | **50%** | **58%** |
| **DD worse than -40%** | **15%** | **21%** |

**This is the important part:** the realized -29.8% is a point, not a guarantee. The bootstrap
says there is a **~50-58% probability of exceeding -30%** and **15-21% of reaching -40%**.
The CAGR tail is 4-5% at the 5th percentile.

## 4. Sensitivity

### Weights (full / holdout Sharpe)

| BTC | GLD | SPY | CAGR | Sharpe | DD | Hold. Sharpe |
|---:|---:|---:|---:|---:|---:|---:|
| 10% | 50% | 40% | 15.4% | 1.02 | -23.5% | 0.76 |
| 15% | 45% | 40% | 16.3% | 0.98 | -27.1% | 0.63 |
| **20%** | **50%** | **30%** | **17.0%** | **0.93** | **-29.8%** | **0.51** |
| 25% | 45% | 30% | 17.8% | 0.88 | -33.9% | 0.38 |
| 30% | 40% | 30% | 18.4% | 0.84 | -38.0% | 0.25 |

Around 20/50/30 (±5% in BTC and GLD) the result is stable: CAGR 16.9–17.1%,
Sharpe 0.92–0.93, DD -29/-31%. The result does not depend on an exact weight.

### Rebalancing, costs and start

| Variant | CAGR | Sharpe | DD |
|---|---:|---:|---:|
| Monthly | 17.0% | 0.93 | -29.8% |
| **Quarterly** | **19.8%** | **1.03** | -30.1% |
| Costs 5 bps | 17.1% | 0.94 | -29.7% |
| Costs 30 bps | 16.9% | 0.93 | -29.8% |
| Start 2019 | 23.1% | 1.19 | -29.8% |
| Start 2020 | 20.9% | 1.08 | -29.8% |
| Start 2021 | 14.4% | 0.84 | -29.8% |

Costs irrelevant (low turnover). Quarterly improves, but it is a single path: I would not
take it as a guarantee. CAGR depends on the start; DD is always anchored by 2022 (-29.8%).

## 5. Selection bias (PBO)

20/50/30 is the argmax of **231 portfolios** with DD ≤ -30% in train. That inflates the
Sharpe. Measurement:

| Metric | Value |
|---|---:|
| PBO CSCV S=6 / 8 / 10 | 0.60 / 0.50 / 0.55 |
| Rank of 20/50/30 by OOS Sharpe | 81 / 231 |
| Best train Sharpe | 10/55/35 |
| Holdout of 10/55/35 | 13.2% / 0.76 / -23.3% |
| OOS rank of 10/55/35 | 38 / 231 |

PBO ≈ 0.5-0.6: the in-sample winner is not reliable OOS. The best train Sharpe
(10/55/35) had a better holdout than 20/50/30. Detail: `docs/SELECTION_BIAS.md`.

## Verdict

**Does the 17% hold with -30%?** Partially:

- **Yes in the sample:** 100% of rolling windows positive, stable DD ~-30%,
  robust to weights and costs.
- **No as a promise:** the bootstrap gives a ~50% probability of breaking -30% and
  ~20% of reaching -40%. The 2025-26 holdout returns 8.3%, not 17%.
- **No as an OOS winner:** PBO ≈ 0.5-0.6 and rank 81/231 by OOS Sharpe. In 2025-26
  SPY (12.5% / 0.76) beats the trio.
- **Do not re-optimize:** annual reselection did worse (14.1% / -33.5%) than the
  fixed weights (15.0% / -29.8%).

## Recommendation

1. **If -30% is a hard limit**, the 20/50/30 is right on the edge and the bootstrap
   breaks it half the time. I would drop to **5/50/45** (14.4% / 1.02 / -20.8%,
   holdout 0.89) or **10/50/40** (15.4% / 1.02 / -23.5%, holdout 0.76).
2. **Plan for -40%**, not -30%. If you cannot take that, reduce BTC.
3. **Fix the weights and do not re-optimize them** every year; the walk-forward showed that
   reselecting adds noise.
4. **Expect 8-14% forward**, not 17%. The 17% is loaded in 2018-2024.
5. **Monthly or quarterly rebalance**; costs are not the problem.
6. **Do not present 20/50/30 as the winner**. It is the in-sample optimum under a
   DD constraint; the OOS and the PBO do not back it as a superior portfolio.

Conclusion: the 20/50/30 is a **valid in-sample candidate**, but **it does not guarantee
-30% nor is it the best OOS**. If your constraint is firm, 5/50/45 or 10/50/40 are
the honest versions.

## Reproduce

```bash
make validate-trio
make pbo-trio
make attribution
```

Output: `research/out/trio_validation.json`.

# Validation of the 20/50/30 trio (BTC/GLD/SPY)

Date: 2026-12-08. Data 2018-01-02 → 2026-12-07. Monthly rebalance, 10 bps.
Candidate: **BTC 20% / GLD 50% / SPY 30%**.

Stated objective: DD ≤ 30% with the highest possible CAGR.

## Base result

| Period | CAGR | Vol | Sharpe | Max DD | Calmar |
|---|---:|---:|---:|---:|---:|
| Full 2018-2026 | **17.2%** | 18.9% | **0.94** | **-29.7%** | 0.58 |
| Holdout 2025-26 | 8.1% | 19.6% | 0.50 | -24.5% | 0.33 |

The full confirms the 17.2% / -30%. The holdout already warns: **8.1% and Sharpe 0.50**.

## 1. Rolling 3 years (12 windows, 6-month step)

- CAGR > 0: **100% of windows**.
- DD worse than -30%: **0% of windows**; worst DD -29.7%.
- Median CAGR: **20.5%**; range 11.6%–41.2%.
- Median Sharpe 1.05; range 0.70–2.37.

Consistent over time, but these are overlapping in-sample windows.

## 2. Walk-forward (annual reselection, DD ≤ 30% constraint)

Each year the weights are chosen only with past data, maximizing CAGR subject to DD ≥ -30%.

| Test year | Chosen weights | OOS CAGR | OOS Sharpe | OOS DD |
|---|---|---:|---:|---:|
| 2021 | BTC 20 / GLD 20 / SPY 60 | 34.3% | 1.55 | -10.4% |
| 2022 | BTC 20 / GLD 20 / SPY 60 | **-25.9%** | -1.08 | -28.9% |
| 2023 | BTC 20 / GLD 50 / SPY 30 | 40.3% | 2.61 | -7.6% |
| 2024 | BTC 20 / GLD 50 / SPY 30 | 45.7% | 2.41 | -7.2% |
| 2025 | BTC 20 / GLD 50 / SPY 30 | 34.5% | 1.94 | -9.5% |
| 2026 | BTC 20 / GLD 80 / SPY 0 | **-20.0%** | -0.65 | **-33.7%** |

| Strategy (same OOS 2021-2026) | CAGR | Sharpe | DD |
|---|---:|---:|---:|
| **Fixed weights 20/50/30** | **15.1%** | **0.87** | **-29.7%** |
| Annual reselection (WF) | 14.3% | 0.76 | **-33.7%** |
| 100% BTC | 8.7% | 0.43 | -76.6% |
| 60/40 SPY-TLT | 4.6% | 0.43 | -27.6% |

**Key finding:** annual reselection **made the result worse**. In 2026 it chose 80% gold
and broke the -30% (DD -33.7%). The fixed weights beat the optimizer. Re-optimizing
every year is not worthwhile.

## 3. Block bootstrap (1500 resamples)

| Block | CAGR p5 / p50 / p95 | Sharpe p5 / p50 / p95 | DD p5 / p50 / p95 |
|---|---|---|---|
| 21 days | 5.6 / 18.3 / 32.4% | 0.37 / 0.96 / 1.56 | -48.6 / -29.9 / -19.9% |
| 63 days | 4.3 / 18.0 / 33.6% | 0.31 / 0.95 / 1.59 | -49.1 / -31.4 / -22.1% |

Probabilities:

| Event | 21-day block | 63-day block |
|---|---:|---:|
| CAGR > 0 | 99% | 99% |
| CAGR > 10% | 86% | 82% |
| Sharpe > 0.75 | 70% | 70% |
| **DD worse than -30%** | **50%** | **56%** |
| **DD worse than -40%** | **15%** | **20%** |

**This is the important part:** the realized -29.7% is a point, not a guarantee. The bootstrap
says there is a **~50-56% probability of exceeding -30%** and **15-20% of reaching -40%**.
The CAGR tail is 4-6% at the 5th percentile.

## 4. Sensitivity

### Weights (full / holdout Sharpe)

| BTC | GLD | SPY | CAGR | Sharpe | DD | Hold. Sharpe |
|---:|---:|---:|---:|---:|---:|---:|
| 10% | 50% | 40% | 15.5% | 1.02 | -23.4% | 0.76 |
| 15% | 45% | 40% | 16.5% | 0.99 | -27.0% | 0.62 |
| **20%** | **50%** | **30%** | **17.2%** | **0.94** | **-29.7%** | **0.50** |
| 25% | 45% | 30% | 17.9% | 0.89 | -33.9% | 0.37 |
| 30% | 40% | 30% | 18.5% | 0.84 | -37.5% | 0.26 |

Around 20/50/30 (10/50/40 to 30/40/30) CAGR is 15.5–18.5%, Sharpe 0.84–1.02 and
DD -23% to -38%; within ±5 pp of BTC it is 16.4–18.0% and Sharpe 0.89–0.99. The
result does not depend on an exact weight, but the DD budget does.

### Rebalancing, costs and start

| Variant | CAGR | Sharpe | DD |
|---|---:|---:|---:|
| Monthly | 17.2% | 0.94 | -29.7% |
| **Quarterly** | **19.7%** | **1.02** | -29.3% |
| Costs 5 bps | 17.3% | 0.94 | -29.7% |
| Costs 30 bps | 17.0% | 0.93 | -29.8% |
| Start 2019 | 23.1% | 1.19 | -29.7% |
| Start 2020 | 21.0% | 1.08 | -29.7% |
| Start 2021 | 14.4% | 0.84 | -29.7% |

Costs irrelevant (low turnover). Quarterly improves, but it is a single path: I would not
take it as a guarantee. CAGR depends on the start; DD is always anchored by 2022 (-29.7%).

## 5. Selection bias (PBO)

20/50/30 is the argmax of **231 portfolios** with DD ≤ -30% in train. That inflates the
Sharpe. Measurement:

| Metric | Value |
|---|---:|
| PBO CSCV S=6 / 8 / 10 | 0.60 / 0.50 / 0.53 |
| Rank of 20/50/30 by OOS Sharpe | 81 / 231 |
| Best train Sharpe | 10/55/35 |
| Holdout of 10/55/35 | 13.0% / 0.76 / -23.4% |
| OOS rank of 10/55/35 | 39 / 231 |

PBO ≈ 0.5-0.6: the in-sample winner is not reliable OOS. The best train Sharpe
(10/55/35) had a better holdout than 20/50/30. Detail: `docs/SELECTION_BIAS.md`.

## Verdict

**Does the 17% hold with -30%?** Partially:

- **Yes in the sample:** 100% of rolling windows positive, stable DD ~-30%,
  robust to weights and costs.
- **No as a promise:** the bootstrap gives a ~50-56% probability of breaking -30% and
  ~15-20% of reaching -40%. The 2025-26 holdout returns 8.1%, not 17.2%.
- **No as an OOS winner:** PBO ≈ 0.5-0.6 and rank 81/231 by OOS Sharpe. In 2025-26
  SPY (12.5% / 0.76) beats the trio.
- **Do not re-optimize:** annual reselection did worse (14.3% / -33.7%) than the
  fixed weights (15.1% / -29.7%).

## Recommendation

1. **If -30% is a hard limit**, the 20/50/30 is right on the edge and the bootstrap
   breaks it half the time. I would drop to **5/50/45** (14.5% / 1.03 / -20.6%,
   holdout 0.89) or **10/50/40** (15.5% / 1.02 / -23.4%, holdout 0.76).
2. **Plan for -40%**, not -30%. If you cannot take that, reduce BTC.
3. **Fix the weights and do not re-optimize them** every year; the walk-forward showed that
   reselecting adds noise.
4. **Expect 8-14% forward**, not 17.2%. The 17.2% is loaded in 2018-2024.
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

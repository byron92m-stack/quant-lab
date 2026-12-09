# BTC + GLD + SPY — trio

> **Note (2026-12 audit):** 20/50/30 is the **selection-window** optimum under
> DD ≤ -30%, not the OOS winner. PBO ≈ 0.50-0.60 and rank 81/231 by OOS Sharpe. See
> `docs/SELECTION_BIAS.md` and `docs/PORTFOLIO_RESULTS.md`.

Date: 2026-12-08. 2018-01-02 → 2026-12-07. Monthly rebalance, 10 bps.
Grid of weights in 5% steps (231 combinations). Train ≤2024; holdout 2025-26.

Table columns: CAGR, Vol, Sharpe and DD are full sample 2018-2026;
Train Sharpe is 2018-2024; Hold. is 2025-26.

## Correlations

| | BTC | GLD | SPY |
|---|---:|---:|---:|
| BTC | 1.000 | 0.132 | 0.299 |
| GLD | 0.132 | 1.000 | **0.135** |
| SPY | 0.299 | 0.135 | 1.000 |

GLD and SPY correlate only **0.135** with each other. That is what changes the result:
they are two different diversifiers, not one.

## Candidates

| BTC | GLD | SPY | CAGR | Vol | Sharpe | DD | Calmar | Train Sharpe | Hold. Sharpe | Hold. DD |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **5%** | 50% | 45% | 14.4% | 14.2% | **1.02** | **-20.8%** | **0.69** | 1.08 | **0.89** | -20.3% |
| **10%** | 50% | 40% | 15.4% | 15.3% | **1.02** | -23.5% | 0.65 | 1.11 | 0.76 | -21.6% |
| 15% | 45% | 40% | 16.3% | 16.9% | 0.98 | -27.1% | 0.60 | 1.09 | 0.63 | -21.3% |
| 20% | 50% | 30% | 17.0% | 18.8% | 0.93 | -29.8% | 0.57 | 1.06 | 0.51 | -24.3% |
| 25% | 45% | 30% | 17.8% | 21.0% | 0.88 | -33.9% | 0.52 | 1.02 | 0.38 | -24.6% |
| 30% | 40% | 30% | 18.4% | 23.5% | 0.84 | -38.0% | 0.48 | 0.98 | 0.25 | -25.6% |
| 50% | 50% | 0% | 19.4% | 33.9% | 0.70 | -53.8% | 0.36 | 0.86 | -0.06 | -38.3% |

References: 100% BTC 14.0% / -81.0% / Sharpe 0.53 / holdout -0.60;
60/40 SPY-TLT 7.4% / -27.7% / 0.65 / holdout 0.68.

## Frontier by DD budget

Maximum CAGR for each DD limit:

| Max DD | Best allocation | CAGR | Sharpe | Hold. Sharpe |
|---|---|---:|---:|---:|
| -25% | BTC 10 / GLD 35 / SPY 55 | 15.5% | 0.99 | 0.74 |
| -30% | BTC 20 / GLD 50 / SPY 30 | 17.0% | 0.93 | 0.51 |
| -35% | BTC 25 / GLD 35 / SPY 40 | 17.8% | 0.88 | 0.35 |
| -40% | BTC 30 / GLD 30 / SPY 40 | 18.4% | 0.83 | 0.22 |
| -45% | BTC 35 / GLD 30 / SPY 35 | 18.8% | 0.79 | 0.12 |
| -50% | BTC 45 / GLD 30 / SPY 25 | 19.4% | 0.72 | -0.06 |
| -53.5% (peak) | BTC 50 / GLD 30 / SPY 20 | **19.5%** | 0.70 | -0.13 |

## Best CAGR by BTC weight

| BTC | Best combo | CAGR | DD | Hold. Sharpe |
|---:|---|---:|---:|---:|
| 0% | — | 13.5% | -28.1% | 0.93 |
| 10% | 10/25/65 | 15.5% | -26.7% | 0.70 |
| 20% | 20/25/55 | 17.2% | -32.4% | 0.43 |
| 30% | 30/30/40 | 18.4% | -39.0% | 0.22 |
| 40% | 40/30/30 | 19.2% | -45.7% | 0.03 |
| 50% | 50/30/20 | **19.5%** | **-53.5%** | -0.13 |
| 60% | 60/35/5 | 19.4% | -60.6% | -0.23 |
| 70% | 70/30/0 | 18.8% | -66.8% | -0.34 |
| 80% | 80/20/0 | 17.7% | -72.2% | -0.45 |
| 100% | — | 14.0% | -81.0% | -0.60 |

The maximum CAGR is at **50–55% BTC**; above that, more BTC reduces CAGR. But that
peak pays -53.5% DD and a negative holdout: it is a return ceiling, not a risk one.

## Reading

- **The trio dominates the pair.** With 50% BTC + a single asset you get 19.4% CAGR but
  -54% DD. With **10% BTC + GLD + SPY** you get 15.4% CAGR, -23.5% DD and Sharpe 1.02.
  The 50% BTC was not optimal: it was compensating for having a single diversifier.
- **GLD and SPY diversify each other (0.135).** That is why the trio achieves the same
  Sharpe with a fraction of the BTC.
- **Maximum Sharpe/Calmar:** 5–10% BTC, ~50% GLD, ~40–45% SPY. Sharpe 1.02,
  DD -21/-24%, holdout 0.76–0.89.
- **More return:** 15% BTC (16.3%, DD -27%) or 20% BTC (17.0%, DD -30%).
- **Above 20–25% BTC** DD rises faster than CAGR; at 30% you are already
  at -38% for +1.4 points of CAGR over 20%.
- **Holdout 2025-26:** favors low BTC; 5–10% holds up well (0.76–0.89), 20% already
  falls to 0.51 and 50% is negative. A short, adverse sample, but it is the only real OOS.

## Warning

This is a **selection-window** optimization over 2018-2024. The grid reports the
full 2018-2026 sample; the holdout only confirms. Before adopting it you have to
validate with walk-forward, block bootstrap and sensitivity to weights/costs/rebalancing.

## Reproduce

```bash
make btc-trio
```

Output: `research/out/btc_trio.json`.

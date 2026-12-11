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
| **5%** | 50% | 45% | 14.5% | 14.2% | **1.03** | **-20.6%** | **0.70** | 1.09 | **0.89** | -20.3% |
| **10%** | 50% | 40% | 15.5% | 15.3% | **1.02** | -23.4% | 0.66 | 1.12 | 0.76 | -21.7% |
| 15% | 45% | 40% | 16.5% | 17.0% | 0.99 | -27.0% | 0.61 | 1.10 | 0.62 | -21.4% |
| 20% | 50% | 30% | 17.2% | 18.9% | 0.94 | -29.7% | 0.58 | 1.07 | 0.50 | -24.5% |
| 25% | 45% | 30% | 18.0% | 21.1% | 0.89 | -33.9% | 0.53 | 1.03 | 0.37 | -24.8% |
| 30% | 40% | 30% | 18.6% | 23.6% | 0.84 | -38.0% | 0.49 | 0.99 | 0.24 | -25.8% |
| 50% | 50% | 0% | 19.6% | 34.0% | 0.70 | -52.9% | 0.37 | 0.86 | -0.06 | -38.2% |

References: 100% BTC 14.0% / -81.0% / Sharpe 0.53 / holdout -0.60;
60/40 SPY-TLT 7.5% / -27.6% / 0.66 / holdout 0.68.

## Frontier by DD budget

Maximum CAGR for each DD limit:

| Max DD | Best allocation | CAGR | Sharpe | Hold. Sharpe |
|---|---|---:|---:|---:|
| -25% | BTC 10 / GLD 35 / SPY 55 | 15.6% | 1.00 | 0.73 |
| -30% | BTC 20 / GLD 50 / SPY 30 | 17.2% | 0.94 | 0.50 |
| -35% | BTC 25 / GLD 35 / SPY 40 | 18.0% | 0.89 | 0.34 |
| -40% | BTC 30 / GLD 25 / SPY 45 | 18.6% | 0.83 | 0.19 |
| -45% | BTC 40 / GLD 40 / SPY 20 | 19.4% | 0.76 | 0.05 |
| -50% | BTC 45 / GLD 25 / SPY 30 | 19.7% | 0.73 | -0.08 |
| Peak | BTC 50 / GLD 30 / SPY 20 | **19.8%** | 0.70 | -0.14 |

## Best CAGR by BTC weight

| BTC | Best combo | CAGR | DD | Hold. Sharpe |
|---:|---|---:|---:|---:|
| 0% | — | 13.5% | -26.6% | 0.96 |
| 10% | 10/25/65 | 15.7% | -26.6% | 0.69 |
| 20% | 20/25/55 | 17.4% | -32.2% | 0.42 |
| 30% | 30/25/45 | 18.6% | -39.4% | 0.19 |
| 40% | 40/25/35 | 19.4% | -46.0% | -0.00 |
| 50% | 50/30/20 | **19.8%** | **-52.6%** | -0.14 |
| 60% | 60/30/10 | 19.6% | -59.8% | -0.25 |
| 70% | 70/30/0 | 19.0% | -66.2% | -0.35 |
| 80% | 80/20/0 | 17.9% | -71.8% | -0.45 |
| 100% | — | 14.0% | -81.0% | -0.60 |

The maximum CAGR is at **50–55% BTC**; above that, more BTC reduces CAGR. But that
peak pays -52.6% DD and a negative holdout: it is a return ceiling, not a risk one.

## Reading

- **The trio dominates the pair.** With 50% BTC + a single asset you get 19.4% CAGR but
  -54% DD. With **10% BTC + GLD + SPY** you get 15.5% CAGR, -23.4% DD and Sharpe 1.02.
  The 50% BTC was not optimal: it was compensating for having a single diversifier.
- **GLD and SPY diversify each other (0.135).** That is why the trio achieves the same
  Sharpe with a fraction of the BTC.
- **Maximum Sharpe/Calmar:** 5–10% BTC, ~50% GLD, ~40–45% SPY. Sharpe 1.02,
  DD -21/-24%, holdout 0.76–0.89.
- **More return:** 15% BTC (16.3%, DD -27%) or 20% BTC (17.2%, DD -29.7%).
- **Above 20–25% BTC** DD rises faster than CAGR; at 30% you are already
  at -38% for +1.4 points of CAGR over 20%.
- **Holdout 2025-26:** favors low BTC; 5–10% holds up well (0.76–0.89), 20% already
  falls to 0.50 and 50% is negative. A short, adverse sample, but it is the only real OOS.

## Warning

This is a **selection-window** optimization over 2018-2024. The grid reports the
full 2018-2026 sample; the holdout only confirms. Before adopting it you have to
validate with walk-forward, block bootstrap and sensitivity to weights/costs/rebalancing.

## Reproduce

```bash
make btc-trio
```

Output: `research/out/btc_trio.json`.

# BTC vs a single asset — pairs (full scale 0–100%)

Date: 2026-12-11. 2018-01-02 → 2026-12-07. Monthly rebalance, 10 bps.
BTC weight 0–100% in 10% steps; the rest in a single asset.
Train ≤2024; holdout 2025-26.

## Relationships

| Pair | Full correlation | Rolling 60d | Rolling 252d |
|---|---:|---:|---:|
| BTC-GLD | 0.132 | 0.137 | 0.133 |
| BTC-TLT | -0.028 | -0.010 | -0.015 |
| BTC-SHY | 0.026 | 0.012 | 0.015 |
| BTC-SPY | 0.299 | 0.275 | 0.297 |

## BTC + GLD

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | 12.1% | 17.3% | 0.75 | -34.9% | 0.35 | **0.86** | -34.9% |
| 10% | 14.6% | 17.7% | **0.86** | -34.1% | 0.43 | 0.71 | -34.1% |
| 20% | 16.6% | 20.1% | **0.87** | **-33.7%** | **0.49** | 0.52 | -33.7% |
| 30% | 18.1% | 24.0% | 0.82 | -36.6% | 0.49 | 0.32 | -34.4% |
| 40% | 19.1% | 28.7% | 0.76 | -45.1% | 0.42 | 0.12 | -36.2% |
| 50% | **19.6%** | 34.0% | 0.70 | -52.9% | 0.37 | -0.06 | -38.2% |
| 60% | **19.6%** | 39.6% | 0.65 | -59.9% | 0.33 | -0.22 | -43.8% |
| 70% | 19.0% | 45.4% | 0.61 | -66.2% | 0.29 | -0.35 | -49.1% |
| 80% | 17.9% | 51.3% | 0.58 | -71.8% | 0.25 | -0.45 | -54.2% |
| 90% | 16.2% | 57.4% | 0.55 | -76.7% | 0.21 | -0.53 | -59.0% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | 0.17 | -0.60 | -63.5% |

## BTC + SPY

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | 13.4% | 19.1% | 0.75 | -33.7% | 0.40 | **0.76** | -18.8% |
| 10% | 15.5% | 20.0% | **0.82** | -34.0% | 0.46 | 0.52 | -19.1% |
| 20% | 17.2% | 22.7% | **0.82** | **-35.1%** | **0.49** | 0.29 | -19.9% |
| 30% | 18.4% | 26.5% | 0.78 | -41.8% | 0.44 | 0.08 | -20.8% |
| 40% | 19.2% | 31.0% | 0.73 | -48.2% | 0.40 | -0.09 | -26.7% |
| 50% | **19.6%** | 35.9% | 0.68 | -54.1% | 0.36 | -0.23 | -34.2% |
| 60% | 19.4% | 41.2% | 0.64 | -59.5% | 0.33 | -0.34 | -41.2% |
| 70% | 18.8% | 46.6% | 0.61 | -65.9% | 0.28 | -0.43 | -47.5% |
| 80% | 17.7% | 52.2% | 0.58 | -71.6% | 0.25 | -0.49 | -53.3% |
| 90% | 16.1% | 57.9% | 0.55 | -76.6% | 0.21 | -0.55 | -58.7% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | 0.17 | -0.60 | -63.5% |

## BTC + TLT

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | -2.0% | 15.3% | -0.06 | -48.4% | -0.04 | 0.07 | -12.5% |
| 10% | 1.6% | 15.1% | 0.18 | -42.5% | 0.04 | -0.16 | -13.9% |
| 20% | 4.9% | 17.6% | 0.36 | -45.8% | 0.11 | -0.35 | -19.7% |
| 30% | 7.7% | 21.8% | 0.45 | -50.3% | 0.15 | -0.46 | -25.7% |
| 40% | 10.1% | 27.0% | 0.49 | -54.7% | 0.18 | -0.52 | -32.1% |
| 50% | 12.1% | 32.6% | 0.51 | -58.9% | 0.20 | -0.55 | -38.1% |
| 60% | 13.5% | 38.5% | 0.52 | -62.8% | 0.22 | -0.57 | -43.9% |
| 70% | 14.5% | 44.6% | 0.53 | -66.6% | 0.22 | -0.58 | -49.3% |
| 80% | 14.9% | 50.8% | 0.53 | -71.6% | 0.21 | -0.59 | -54.4% |
| 90% | 14.7% | 57.2% | 0.53 | -76.6% | 0.19 | -0.59 | -59.1% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | 0.17 | -0.60 | -63.5% |

## BTC + SHY

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | 1.9% | 1.7% | **1.14** | **-5.7%** | 0.33 | **2.02** | **-0.9%** |
| 10% | 5.2% | 6.7% | 0.80 | -15.6% | 0.33 | 0.04 | -6.5% |
| 20% | 8.1% | 12.9% | 0.67 | -25.4% | 0.32 | -0.32 | -14.7% |
| 30% | 10.5% | 19.2% | 0.62 | -34.3% | 0.31 | -0.44 | -22.3% |
| 40% | 12.6% | 25.5% | 0.59 | -42.9% | 0.29 | -0.50 | -29.6% |
| 50% | 14.1% | 31.8% | 0.57 | -51.3% | 0.27 | -0.53 | -36.3% |
| 60% | 15.1% | 38.1% | 0.56 | -58.9% | 0.26 | -0.56 | -42.6% |
| 70% | **15.6%** | 44.5% | 0.55 | -65.6% | 0.24 | -0.57 | -48.5% |
| 80% | **15.6%** | 50.8% | 0.54 | -71.5% | 0.22 | -0.58 | -53.9% |
| 90% | 15.1% | 57.2% | 0.54 | -76.6% | 0.20 | -0.59 | -58.9% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | 0.17 | -0.60 | -63.5% |

## Reading

- **The maximum CAGR is not at 100% BTC.** With GLD the peak is 50–60% BTC (19.6%);
  with SPY, 50% (19.6%); with SHY, 70–80% (15.6%). 100% BTC stays at 14.0%.
  Diversifying does not only lower DD: it also raises compound return.
- **The maximum Sharpe is indeed at low BTC:** GLD 10–20% (0.86–0.87), SPY 10–20% (0.82).
  From there on Sharpe falls monotonically.
- **Central trade-off (BTC+GLD):**
  - 10–20% BTC → CAGR 14.6–16.6%, DD ~-34%, Sharpe 0.86–0.87.
  - 40% BTC → CAGR 19.1%, DD -45%, holdout 0.12.
  - 60% BTC → CAGR 19.6%, DD -60%, holdout -0.22.
- **GLD vs SPY:** GLD gives better Sharpe and holdout with the same DD; SPY gives somewhat more CAGR
  but more correlation (0.30) and a holdout that deteriorates sooner.
- **BTC+TLT does not work in this sample:** TLT alone did -2.0% CAGR with -48% DD (2022 rate shock).
  The negative correlation does not compensate for an asset that lost money.
- **BTC+SHY:** best absolute Sharpe/DD (1.14 / -5.7% without BTC), but a return of 1.9%.
  It only makes sense as a tail cushion, not as an engine. With 10% BTC it rises to 5.2% and DD -15.6%.
- **Holdout 2025-26 favors 0% BTC in all pairs:** the crash punishes any exposure.
  It is a short and very adverse sample; it does not invalidate the full sample, but it demands caution.
- **Conclusion:** to reduce DD without losing much CAGR, **10–30% BTC + GLD** is the best zone.
  For pure maximum CAGR (accepting -45/-60% DD), **40–60% BTC + GLD/SPY**.
  100% BTC is not optimal in either return or risk.

## Real returns and DXY

Nominal and real CAGR (deflated by CPI, 2018-01 → 2026-10), same window:

| Asset | Nominal CAGR | Real CAGR | Vol | Sharpe | Max DD |
|---|---:|---:|---:|---:|---:|
| BTC | 14.0% | **10.3%** | 63.7% | 0.53 | -81.0% |
| GLD | 12.1% | 8.4% | 17.3% | 0.75 | -34.9% |
| SPY | 13.4% | 9.6% | 19.1% | 0.75 | -33.7% |
| TLT | -2.0% | **-5.3%** | 15.3% | -0.06 | -48.4% |
| SHY | 1.9% | **-1.5%** | 1.7% | 1.15 | -5.7% |
| UUP (dollar) | 2.5% | **-0.9%** | 7.5% | 0.37 | -14.2% |

BTC-UUP correlation: **-0.10** (slight hedge).

### BTC + UUP (dollar)

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe |
|---:|---:|---:|---:|---:|---:|---:|
| 0% | 2.5% | 7.5% | 0.37 | -14.2% | 0.18 | 0.16 |
| 10% | 5.9% | 8.8% | **0.69** | -14.1% | 0.42 | -0.20 |
| 20% | 8.8% | 13.6% | 0.69 | -19.3% | **0.45** | -0.43 |
| 30% | 11.2% | 19.4% | 0.65 | -30.2% | 0.37 | -0.52 |
| 40% | 13.2% | 25.5% | 0.62 | -40.5% | 0.33 | -0.55 |
| 50% | 14.7% | 31.7% | 0.59 | -49.7% | 0.30 | -0.57 |
| 60% | 15.6% | 38.0% | 0.57 | -57.8% | 0.27 | -0.58 |
| 70% | **16.1%** | 44.3% | 0.56 | -64.9% | 0.25 | -0.59 |
| 80% | 15.9% | 50.7% | 0.55 | -71.1% | 0.22 | -0.59 |
| 90% | 15.3% | 57.2% | 0.54 | -76.4% | 0.20 | -0.59 |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | 0.17 | -0.60 |

### Is "wet paper" a law or a regime?

TLT and SHY by regime:

| Asset | 2002-07 → 2020-08 | 2020-08 → 2026-12 |
|---|---:|---:|
| TLT nominal | 4.2% | -11.2% |
| TLT real | **+2.1%** | **-14.8%** |
| SHY nominal | 0.4% | -1.0% |
| SHY real | -1.6% | -5.0% |

- **Cash/T-bills (SHY):** structurally ~0 or negative real. It is liquidity/insurance,
  not investment. "Wet paper" as a store of value is correct.
- **Long bonds (TLT):** **depends on the regime.** 2002-2020 gave +2.1% real;
  2020-2026 gave -14.8% real. It is not a permanent property of the asset.
- **Dollar (UUP/DXY):** it is a relative price, not an asset that compounds; -0.9% real
  in the sample. Hedge, not engine.

### Why the BTC optimum goes past 50%

It is not "good gold/SPY" vs "bad bonds/dollar". It is arithmetic of the blend:

- If the companion returns **similar to BTC** (GLD 12.1%, SPY 13.4% vs BTC 14.0%),
  going past 50% BTC adds no return and does add volatility → geometric CAGR falls.
- If the companion returns **much less** (TLT -2%, SHY 1.9%, UUP 2.5%), each point
  you shift to BTC raises the arithmetic return more than it raises the drag → the peak
  moves to 70-90% BTC.
- But look at the price: with UUP, the "optimum" 70% BTC gives 15.9% CAGR with **-65%** DD,
  only +1.9 points over 100% BTC. The same happens with TLT/SHY. A low-return companion
  **does not diversify the return**; it only provides a small tail cushion.
- In 2022 bonds and BTC fell together: the hedge failed exactly when it was needed.

## Next step

Trios with the two best partners: **BTC+GLD+SHY** (return + tail hedge) and
**BTC+GLD+SPY** (more return). Add a third asset only if it clearly improves Calmar/Sharpe
against BTC+GLD.

## Reproduce

```bash
make btc-pairs
```

Output: `research/out/btc_pairs_report.json`.

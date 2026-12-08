# BTC vs a single asset — pairs (full scale 0–100%)

Date: 2026-12-08. 2018-01-02 → 2026-12-07. Monthly rebalance, 10 bps.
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
| 10% | 14.5% | 17.6% | **0.86** | -34.1% | 0.43 | 0.71 | -34.1% |
| 20% | 16.5% | 20.0% | **0.86** | **-33.5%** | **0.49** | 0.53 | -33.5% |
| 30% | 17.9% | 23.9% | 0.81 | -37.6% | 0.48 | 0.33 | -34.2% |
| 40% | 18.9% | 28.6% | 0.75 | -46.1% | 0.41 | 0.13 | -36.0% |
| 50% | **19.4%** | 33.9% | 0.70 | -53.8% | 0.36 | -0.06 | -38.3% |
| 60% | **19.4%** | 39.5% | 0.65 | -60.7% | 0.32 | -0.21 | -43.8% |
| 70% | 18.8% | 45.3% | 0.61 | -66.8% | 0.28 | -0.34 | -49.1% |
| 80% | 17.7% | 51.3% | 0.58 | -72.2% | 0.25 | -0.45 | -54.2% |
| 90% | 16.1% | 57.4% | 0.55 | -76.9% | 0.21 | -0.53 | -59.0% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | 0.17 | -0.60 | -63.5% |

## BTC + SPY

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | 13.4% | 19.1% | 0.75 | -33.7% | 0.40 | **0.76** | -18.8% |
| 10% | 15.4% | 20.0% | **0.82** | -34.0% | 0.45 | 0.53 | -19.1% |
| 20% | 17.0% | 22.6% | 0.81 | **-35.3%** | **0.48** | 0.30 | -19.8% |
| 30% | 18.2% | 26.4% | 0.77 | -42.0% | 0.43 | 0.09 | -20.7% |
| 40% | 18.9% | 30.9% | 0.72 | -48.4% | 0.39 | -0.08 | -26.6% |
| 50% | **19.2%** | 35.8% | 0.67 | -54.3% | 0.35 | -0.22 | -34.1% |
| 60% | 19.1% | 41.1% | 0.63 | -60.2% | 0.32 | -0.33 | -41.1% |
| 70% | 18.5% | 46.5% | 0.60 | -66.5% | 0.28 | -0.42 | -47.4% |
| 80% | 17.5% | 52.1% | 0.57 | -72.0% | 0.24 | -0.49 | -53.3% |
| 90% | 16.0% | 57.9% | 0.55 | -76.8% | 0.21 | -0.55 | -58.6% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | 0.17 | -0.60 | -63.5% |

## BTC + TLT

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | -2.0% | 15.3% | -0.06 | -48.4% | -0.04 | 0.07 | -12.5% |
| 10% | 1.5% | 15.1% | 0.18 | -42.6% | 0.04 | -0.15 | -13.8% |
| 20% | 4.7% | 17.5% | 0.35 | -45.7% | 0.10 | -0.33 | -19.5% |
| 30% | 7.6% | 21.8% | 0.44 | -50.3% | 0.15 | -0.44 | -25.5% |
| 40% | 9.9% | 26.9% | 0.49 | -54.6% | 0.18 | -0.50 | -31.8% |
| 50% | 11.9% | 32.5% | 0.51 | -58.8% | 0.20 | -0.53 | -37.9% |
| 60% | 13.3% | 38.4% | 0.52 | -62.7% | 0.21 | -0.55 | -43.6% |
| 70% | 14.3% | 44.5% | 0.53 | -66.5% | 0.21 | -0.57 | -49.1% |
| 80% | 14.7% | 50.8% | 0.53 | -71.9% | 0.21 | -0.58 | -54.2% |
| 90% | 14.7% | 57.2% | 0.53 | -76.8% | 0.19 | -0.59 | -59.0% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | 0.17 | -0.60 | -63.5% |

## BTC + SHY

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | 1.9% | 1.7% | **1.14** | **-5.7%** | 0.33 | **2.02** | **-0.9%** |
| 10% | 5.1% | 6.6% | 0.79 | -15.7% | 0.33 | 0.07 | -6.5% |
| 20% | 8.0% | 12.9% | 0.66 | -25.4% | 0.31 | -0.29 | -14.6% |
| 30% | 10.4% | 19.2% | 0.61 | -34.3% | 0.30 | -0.42 | -22.2% |
| 40% | 12.4% | 25.5% | 0.59 | -43.7% | 0.28 | -0.48 | -29.4% |
| 50% | 13.9% | 31.8% | 0.57 | -52.1% | 0.27 | -0.52 | -36.2% |
| 60% | 14.9% | 38.1% | 0.56 | -59.5% | 0.25 | -0.54 | -42.5% |
| 70% | **15.5%** | 44.4% | 0.55 | -66.1% | 0.23 | -0.56 | -48.3% |
| 80% | **15.5%** | 50.8% | 0.54 | -71.8% | 0.22 | -0.58 | -53.8% |
| 90% | 15.0% | 57.2% | 0.54 | -76.7% | 0.20 | -0.59 | -58.9% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | 0.17 | -0.60 | -63.5% |

## Reading

- **The maximum CAGR is not at 100% BTC.** With GLD the peak is 50–60% BTC (19.4%);
  with SPY, 50% (19.2%); with SHY, 70–80% (15.5%). 100% BTC stays at 14.0%.
  Diversifying does not only lower DD: it also raises compound return.
- **The maximum Sharpe is indeed at low BTC:** GLD 10–20% (0.86), SPY 10–20% (0.81–0.82).
  From there on Sharpe falls monotonically.
- **Central trade-off (BTC+GLD):**
  - 10–20% BTC → CAGR 14.5–16.5%, DD ~-34%, Sharpe 0.86.
  - 40% BTC → CAGR 18.9%, DD -46%, holdout 0.13.
  - 60% BTC → CAGR 19.4%, DD -61%, holdout -0.21.
- **GLD vs SPY:** GLD gives better Sharpe and holdout with the same DD; SPY gives somewhat more CAGR
  but more correlation (0.30) and a holdout that deteriorates sooner.
- **BTC+TLT does not work in this sample:** TLT alone did -2.0% CAGR with -48% DD (2022 rate shock).
  The negative correlation does not compensate for an asset that lost money.
- **BTC+SHY:** best absolute Sharpe/DD (1.14 / -5.7% without BTC), but a return of 1.9%.
  It only makes sense as a tail cushion, not as an engine. With 10% BTC it rises to 5.1% and DD -15.7%.
- **Holdout 2025-26 favors 0% BTC in all pairs:** the crash punishes any exposure.
  It is a short and very adverse sample; it does not invalidate the full sample, but it demands caution.
- **Conclusion:** to reduce DD without losing much CAGR, **10–30% BTC + GLD** is the best zone.
  For pure maximum CAGR (accepting -45/-60% DD), **40–60% BTC + GLD/SPY**.
  100% BTC is not optimal in either return or risk.

## Real returns and DXY

Nominal and real CAGR (deflated by CPI, 2018-01 → 2026-10), same window:

| Asset | Nominal CAGR | Real CAGR | Vol | Sharpe | Max DD |
|---|---:|---:|---:|---:|---:|
| BTC | 14.0% | **10.2%** | 63.7% | 0.53 | -81.0% |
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
| 10% | 5.8% | 8.8% | **0.69** | -14.1% | 0.41 | -0.19 |
| 20% | 8.7% | 13.6% | 0.68 | -20.0% | **0.43** | -0.41 |
| 30% | 11.1% | 19.3% | 0.64 | -31.1% | 0.36 | -0.50 |
| 40% | 13.0% | 25.4% | 0.61 | -41.3% | 0.32 | -0.54 |
| 50% | 14.5% | 31.6% | 0.59 | -50.4% | 0.29 | -0.56 |
| 60% | 15.5% | 37.9% | 0.57 | -58.4% | 0.26 | -0.57 |
| 70% | **15.9%** | 44.2% | 0.56 | -65.4% | 0.24 | -0.58 |
| 80% | 15.8% | 50.7% | 0.55 | -71.4% | 0.22 | -0.59 |
| 90% | 15.2% | 57.1% | 0.54 | -76.6% | 0.20 | -0.59 |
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

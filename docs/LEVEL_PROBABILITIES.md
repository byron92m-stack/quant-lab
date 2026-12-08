# Probabilities by level

Date: 2026-12-06. Price: **43.078,71**. ATR(14): **3.887,63**.

## Event definition

For each 5k zone:

- Long entry when the price **enters from above** (previous low > zone high, current low ≤ high).
- Entry at the `min(open, high)` of the candle.
- Stop: `zone low − 0,5 ATR`.
- Target: **2R**.
- Horizon: 60 days.
- One event every 60 days to reduce overlap.
- If target and stop are hit on the same day, it counts as a loss.
- `p_win = wins / (wins + losses)`; `unresolved` does not enter.
- 95 % Wilson CI.
- `E[R] = p*2 − (1−p)*1 − 0,05` (approximate cost).

**Important:** it is `P(win | touching the zone)`, not `P(touching the zone from today)`.
The probability that the price reaches the zone is another model.

## Table (only zones with ≥2 resolved trades)

| Zone | Type | P(win) | n | 95 % CI | E[R] | Conf. |
|---|---|---:|---:|---:|---:|---:|
| 110-115k | resistance | 0 % | 2 | 0–66 % | -1.05 | 3 |
| 105-110k | resistance | 50 % | 2 | 9–91 % | +0.45 | 3 |
| 100-105k | resistance | 0 % | 3 | 0–56 % | -1.05 | 2 |
| 95-100k | resistance | 33 % | 3 | 6–79 % | -0.05 | 2 |
| 90-95k | resistance | 40 % | 5 | 12–77 % | +0.15 | 2 |
| 85-90k | resistance | 25 % | 4 | 5–70 % | -0.30 | 2 |
| 80-85k | resistance | 0 % | 3 | 0–56 % | -1.05 | 2 |
| 75-80k | resistance | 25 % | 4 | 5–70 % | -0.30 | 2 |
| 70-75k | resistance | 50 % | 4 | 15–85 % | +0.45 | 2 |
| 65-70k | resistance | 17 % | 6 | 3–56 % | -0.55 | 2 |
| 60-65k | resistance | 0 % | 6 | 0–39 % | -1.05 | 2 |
| 55-60k | resistance | 29 % | 7 | 8–64 % | -0.19 | 3 |
| 50-55k | resistance | 33 % | 6 | 10–70 % | -0.05 | 3 |
| 45-50k | resistance | 17 % | 6 | 3–56 % | -0.55 | 3 |
| 40-45k | pivot | 33 % | 6 | 10–70 % | -0.05 | 3 |
| 35-40k | support | 40 % | 5 | 12–77 % | +0.15 | 2 |
| 30-35k | support | 67 % | 3 | 21–94 % | +0.95 | 3 |
| 25-30k | support | 67 % | 3 | 21–94 % | +0.95 | 2 |
| 20-25k | support | 50 % | 2 | 9–91 % | +0.45 | 2 |
| 10-15k | support | 50 % | 2 | 9–91 % | +0.45 | 1 |

## Read

- The sample is **tiny**: most zones have 2–7 trades. The CIs are huge.
- **40–45k**: p ≈ 33 % (n=6), E[R] ≈ −0,05 → no edge after costs.
- **45–50k**: p ≈ 17 % (n=6), E[R] ≈ −0,55 → bad for longs.
- **50–55k** and **55–60k**: p 33 %/29 %, E[R] ≈ −0,05/−0,19.
- **60–65k** and **65–70k**: p 0 %/17 %, negative E[R]; better as resistance than as support.
- **30–35k** and **25–30k**: p 67 %, but n=3; it is not evidence.
- Confluence is not probability; the score only ranks zones.

## How to turn it into a strategy

1. Define `P(touch)` from the current price (volatility model or analogues).
2. Estimate `P(win | touch)` with more data or by grouping zones.
3. Compute `EV = P(touch) × (p_win × 2R − (1−p_win) × 1R) − costs`.
4. Require the lower CI of `p_win × 2R > 1 + costs`.
5. Walk-forward out-of-sample; minimum 20–30 events per zone.
6. Position size = risk / distance to stop.

Today there is **not enough evidence** to use this table as a strategy. It is a map of levels and a framework to keep measuring.

## Reproduce

```bash
make level-probabilities
```

Output: `research/out/level_probabilities.csv`.

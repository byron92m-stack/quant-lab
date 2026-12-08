# Regime-conditional Monte Carlo

Date: 2026-12-06. Initial price: **43.078,71**.
5.000 paths, 90 days, moving-block bootstrap (block 20).

Current regime: **bear_highvol**.

Definition:
- Trend: `close > SMA200` = bull, otherwise bear.
- Volatility: `vol30` above the 60th percentile expanding (no lookahead) = highvol.
- Regime used for the next day's return (`regime.shift(1)`).
- History in the current regime: **307 days** out of 3.115.

## BTC conditional vs unconditional

| Metric | Bear/highvol | All |
|---|---:|---:|
| Price p5 | **32.793** | 26.952 |
| Median price | **48.904** | 46.002 |
| Price p95 | 83.180 | 77.257 |
| Max DD p5 | **-35,1 %** | -47,9 % |
| Median max DD | -22,0 % | -22,7 % |
| P(touch 40k) | 67,3 % | 66,2 % |
| P(touch 50k) | 68,8 % | 62,5 % |
| P(touch 60k) | 36,2 % | 32,8 % |
| P(touch 72k) | **16,2 %** | 11,6 % |
| P(touch 100k) | 2,5 % | 2,6 % |

## Strategy VT7.5

| Metric | Conditional | Unconditional |
|---|---:|---:|
| Median 90d return | **-0,2 %** | +1,8 % |
| Return p5 | **-1,9 %** | -5,1 % |
| Median max DD | **-0,7 %** | -3,2 % |
| Max DD p5 | **-2,0 %** | -11,5 % |
| Prob. loss | 57,7 % | 35,5 % |
| Prob. DD >20 % | 0,0 % | 0,06 % |

## Reading

- In **bear_highvol**, the conditional BTC bootstrap has a better tail
  (p5 32,8k vs 27,0k) and a somewhat higher median, but the sample is only 307 days.
- The probability of returning to **40k** in 90d is ~67 %; to **72k**, ~16 %.
- VT7.5 in this regime is almost always flat: median -0,2 %, DD ~-0,7 %.
  It gives up the conditional rebound (BTC median +13,5 %) in exchange for not
  suffering the tail.
- The conditional Monte Carlo **does not create edge**; it shows that the current
  regime is one of low exposure for this strategy.
- Limitations: price/vol regime, no macro/ETF/funding; 307 days; filtered
  blocks are not a continuous calendar.

## Reproduce

```bash
make montecarlo-regime
```

Output: `research/out/montecarlo_regime.json`.

# Monte Carlo BTC / VT7.5

Date: 2026-12-06. Initial price: **43.078,71**.
5.000 paths, horizon **90 days**, moving-block bootstrap of daily returns,
block 20. BTC/USDT 1d data. Strategy: VT7.5 entry-sized, costs 10 bps.

It is not a prediction. It is the distribution under the assumption that the
future resembles 2017-2026 history and that the blocks preserve some
autocorrelation.

## BTC 90 days

| Metric | Value |
|---|---:|
| Price p5 | **25.993** |
| Price p25 | 36.757 |
| Median price | **46.316** |
| Price p75 | 57.566 |
| Price p95 | **82.330** |
| Max DD p5 (worst) | **-49,9 %** |
| Median max DD | -25,2 % |
| Max DD p95 | -11,0 % |

Probability of touching a level within 90 days:

| Level | P(touch) |
|---:|---:|
| 30k | 19,7 % |
| 35k | 40,6 % |
| 40k | **69,0 %** |
| 45k | 84,9 % |
| 50k | 62,5 % |
| 55k | 46,1 % |
| 60k | 32,8 % |
| 65k | 23,9 % |
| 70k | 17,4 % |
| 72k | **15,1 %** |
| 80k | 8,8 % |
| 100k | 2,6 % |

## Strategy vs buy & hold (90 days)

| Metric | VT7.5 | BTC buy & hold |
|---|---:|---:|
| Median return | **+2,0 %** | **+7,5 %** |
| Return p5 | **-4,8 %** | **-39,7 %** |
| Return p95 | +19,1 % | +91,1 % |
| Median max DD | **-3,2 %** | **-25,2 %** |
| Max DD p5 | **-11,5 %** | **-49,9 %** |
| Prob. loss | 33,5 % | 41,5 % |
| Prob. DD >20 % | **0,06 %** | **67,8 %** |
| CVaR 95 % | -7,2 % | -48,7 % |

## Reading

- BTC has wide dispersion: p5 **26k**, p95 **82k** in 90 days. The median
  (46k) is not a prediction.
- The probability of returning to **40k** in 90d is ~69 %; to **72k**, ~15 %.
- VT7.5 gives up part of the median return but greatly reduces the tail:
  DD p5 -11,5 % vs -49,9 %, and the probability of DD >20 % is nearly zero.
- That is the strategy's function: **survival**, not maximizing return.
- The bootstrap does not incorporate regimes, macro, ETF flows, funding, or
  structural changes. The distribution is conditional on the history used.

## Reproduce

```bash
make montecarlo
```

Output: `research/out/montecarlo.json`.

Freqtrade does not ship native Monte Carlo; this script uses its data and the
VT7.5 rules. You can also bootstrap the trades of a Freqtrade backtest, but it
requires extracting the per-trade returns and conditioning on regime.

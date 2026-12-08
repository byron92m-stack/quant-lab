# BTC downside — conditional analysis

Date: 2026-11-18 (daily close). Price: **63.068 USD**.
Data: Binance BTC/USDT 1d up to 2026-11-18. Fear & Greed up to 2026-11-19.

It is not a prediction. It is the historical distribution of drawdowns from similar
states. The sample is small and the analogue days overlap.

## Current state

- Price: 63.068 USD.
- ATH: 124.658 USD (2025-10-06); drawdown: **-49,4 %**.
- Fear & Greed: **11 / Extreme Fear**.
- RSI(14): **21,6**.
- 30d realized volatility: **44,3 % annualized**.
- Price below SMA50 (78.669) and SMA200 (72.777).
- Immediate support: **62.006** (20d/60d low).
- Next support: **57.800** (200d low).
- Psychological zone: **50.000**.

## Historical analogues

Filter: `F&G <= 20`, `close < SMA200`, `drawdown <= -30 %`, `RSI <= 35`.
151 days, grouped into 1 sample every 30 days = **18 clusters**.
For each cluster, the worst forward intraday drawdown is measured.

| Horizon | n | Median DD | DD p10 | Median price | Price p10 | P(DD > 30 %) |
|---|---:|---:|---:|---:|---:|---:|
| 7d | 17 | -8,0 % | -30,8 % | 58.044 | 43.674 | 11,8 % |
| 30d | 17 | -11,5 % | -32,8 % | 55.838 | 42.353 | 17,6 % |
| 90d | 17 | -21,7 % | -39,5 % | 49.413 | 38.153 | 29,4 % |
| 180d | 16 | -42,1 % | -52,7 % | 36.509 | 29.831 | 75,0 % |

Deeper filter (`DD <= -40 %`, `RSI <= 30`): 12 clusters.

| Horizon | n | Median DD | DD p10 | Median price | Price p10 |
|---|---:|---:|---:|---:|---:|
| 7d | 11 | -11,2 % | -21,6 % | 55.988 | 49.424 |
| 30d | 11 | -11,9 % | -21,6 % | 55.535 | 49.423 |
| 90d | 11 | -20,2 % | -32,3 % | 50.330 | 42.707 |
| 180d | 10 | -36,9 % | -51,8 % | 39.830 | 30.403 |

## Volatility bands

With 30d vol of 44,3 % annualized:

| Horizon | 1σ | 2σ | 3σ | p5 | p1 |
|---|---:|---:|---:|---:|---:|
| 7d | 59.318 | 55.791 | 52.474 | 57.019 | 54.686 |
| 30d | 55.552 | 48.931 | 43.100 | 51.187 | 46.946 |
| 90d | 50.624 | 40.635 | 32.617 | 43.934 | 37.822 |
| 180d | 46.218 | 33.870 | 24.821 | 37.823 | 30.603 |

## Read

- **Short term**: 62.006 and 57.800 are the first supports. If they are lost,
  the 50.000–42.000 zone appears in the 30-day tail.
- **3 months**: the analogue median is ~49.400; p10 ~38.200. The 2σ band
  for 90d is at ~40.600.
- **6 months**: the analogue median is ~36.500–39.800; p10 ~30.000.
  It is a deep bear scenario, not the base case.
- The market is oversold and in extreme fear, but that does not guarantee a bottom:
  at 7d the median was -1,2 %, with p75 +5,4 % and p90 +15,3 % (bounces possible).
- Historically BTC bears have reached -83,5 % (2018) and -77,1 % (2022)
  from ATH; the current one is -49,4 %. "Very low" is not the same as "bottom".
- The sample is small (17/16 clusters) and is conditioned by the current
  regime; it does not incorporate macro, ETF flows or liquidity.

## For the upside

See `docs/UPSIDE.md` for conditional bounces with the same analogues.

## Reproduce

```bash
make downside
```

Output: `research/out/downside.json`.

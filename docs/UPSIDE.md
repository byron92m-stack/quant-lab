# BTC upside — the same analogues

Date: 2026-11-18. Price: **63.068 USD**.
Same analogues as `docs/DOWNSIDE.md`: F&G ≤ 20, price < SMA200,
drawdown ≤ -30 %, RSI ≤ 35; 18 clusters, 30 days apart.

"MFE" = maximum favorable excursion (intraday high before the horizon).
It is not a prediction or a buy signal.

## Historical bounces

| Horizon | n | Median MFE | MFE p75 | MFE p90 | Median price | Price p90 | P(MFE ≥ 20 %) | P(ret > 0) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 7d | 17 | +6,1 % | +8,0 % | +18,8 % | 66.892 | 74.922 | 11,8 % | 47,1 % |
| 30d | 17 | +8,0 % | +28,6 % | +40,6 % | 68.116 | 88.684 | 29,4 % | 47,1 % |
| 90d | 17 | +27,0 % | +30,9 % | +44,7 % | 80.114 | 91.261 | 58,8 % | 47,1 % |
| 180d | 16 | +30,3 % | +48,1 % | +82,4 % | 82.193 | 115.009 | 62,5 % | 31,2 % |

MFE probabilities:

- 30d: ≥10 % 41,2 %, ≥30 % 17,6 %, ≥50 % 5,9 %.
- 90d: ≥10 % 76,5 %, ≥30 % 35,3 %, ≥50 % 5,9 %.
- 180d: ≥10 % 81,2 %, ≥30 % 56,2 %, ≥50 % 25,0 %.

## Resistances

- **72.777** — SMA200 (+15,4 %).
- **78.669** — SMA50 (+24,7 %).
- **87.396** — 200d high (+38,6 %).
- **124.658** — ATH (+97,7 %).

## Read

- **Short bounce:** 7d median +6,1 % (66,9k); p90 +18,8 % (74,9k).
  A fast bounce is plausible, but the 7d terminal median is still -1,2 %.
- **1 month:** median MFE +8,0 % (68,1k); p90 +40,6 % (88,7k).
  29 % of the analogues touched +20 % or more.
- **3 months:** median MFE +27,0 % (80,1k); p90 +44,7 % (91,3k).
  It is the typical bear rally: strong, but not necessarily sustained.
- **6 months:** median MFE +30,3 % (82,2k); p90 +82,4 % (115,0k).
  Even so, the median terminal return at 180d is **-13,9 %**: bounces
  can fail.
- For the current system, the improvement signal is not the bounce: it is recovering
  **SMA50 (~78,7k)** with the volatility filter. While it is below, it stays
  flat by design.
- Small sample and conditioned on a bear; it does not incorporate macro/ETF flows.

## Reproduce

```bash
make downside
```

Output: `research/out/downside.json`.

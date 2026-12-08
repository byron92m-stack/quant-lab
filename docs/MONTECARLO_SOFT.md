# Monte Carlo soft regime + pooling + 1h

Date: 2026-12-06. Initial price: **43.078,71**. 3.000 paths, 90 days.
Regime-weighted bootstrap; 1h only for the intraday shape.

## Method

- Daily features: `vol30`, distance to SMA200, drawdown, 30d return.
- **Soft** weight: similarity to the current state (Gaussian kernel, bandwidth
  percentile 35). Uses all history, but weights similar days more.
- **Pooled**: same weights, restricted to the current trend (`bear`).
- **Hard**: only days with the exact regime `bear_highvol`.
- Block 20 days; 90 days; 1h shape per day, scaled to the daily return.

Intervals: p2,5–p97,5 of the paths. They are not full historical intervals;
sample uncertainty is summarized with `effective_n`.

## Results

| Method | eff_n | BTC median | BTC p2,5 | BTC p97,5 | DD p2,5 | DD median |
|---|---:|---:|---:|---:|---:|---:|
| Soft | 2.633 | +0,7 % | -47,8 % | +86,1 % | -58,0 % | -27,4 % |
| Pooled bear | 1.366 | -3,1 % | -51,5 % | +71,7 % | -60,0 % | -29,3 % |
| Hard bear_highvol | 308 | +11,1 % | -40,7 % | +89,8 % | -54,0 % | -27,4 % |

| Method | Strategy median | Strategy p2,5 | Strategy DD p2,5 |
|---|---:|---:|---:|
| Soft | +0,8 % | -5,7 % | -9,0 % |
| Pooled bear | 0,0 % | -5,9 % | -7,0 % |
| Hard | 0,0 % | -2,1 % | -2,5 % |

## P(touch) in 90 days

| Method | 40k | 72k | 100k |
|---|---:|---:|---:|
| Soft | 75,6 % (74,1–77,1) | 8,7 % (7,7–9,7) | 0,9 % (0,6–1,3) |
| Pooled bear | 79,0 % (77,5–80,5) | 5,7 % (4,9–6,6) | 0,3 % (0,2–0,6) |
| Hard | 79,0 % (77,5–80,5) | 11,5 % (10,4–12,7) | 0,8 % (0,6–1,2) |

## Reading

- The hard regime has a higher BTC median (+11,1 %), but n=308 and it is very
  sensitive; soft and pooled do not confirm it.
- The probability of returning to **40k** is 76–79 %; to **72k**, 6–12 %; to **100k**,
  <1 %. It is a conditional distribution, not a forecast.
- VT7.5 is almost flat in hard (median 0 %, DD -2,5 %); in soft it captures a bit
  more (+0,8 %, DD p2,5 -9 %).
- The 1h shape only changes the intraday path (touch/DD); the terminal is driven
  by the daily return.
- The touch intervals come from simulation (3.000 paths), not from the historical
  sample. Historical CIs would require a nested bootstrap.

## Reproduce

```bash
make montecarlo-soft
```

Output: `research/out/montecarlo_soft.json`.

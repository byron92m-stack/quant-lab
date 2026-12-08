# Nested bootstrap and historical intervals

Date: 2026-12-06. Initial price: **43.078,71**.
200 historical resamples × 200 inner paths (40.000 paths), 90 days,
block 20. Daily paths for the CI; the 1h is used in the main Monte Carlo.

## Method

- Soft/pooled/hard weights as in `docs/MONTECARLO_SOFT.md`.
- For each resample: `multinomial(n, weights)` over the historical days.
- Within each resample: block bootstrap of 200 paths.
- CI = 2,5–97,5 percentiles of the statistic across the 200 resamples.
- Does not include model uncertainty or structural changes.

## Results

| Method | eff_n | BTC median (95 % CI) | DD median (95 % CI) | P(40k) (95 % CI) | P(72k) (95 % CI) | Strategy median (95 % CI) |
|---|---:|---:|---:|---:|---:|---:|
| Soft | 2.633 | +1,7 % (-5,3 to +6,1) | -24,8 % (-26,9 to -22,1) | 69,8 % (66,0–77,5) | 7,1 % (4,0–12,0) | +0,7 % (0,03–1,35) |
| Pooled bear | 1.366 | -3,9 % (-9,4 to +4,4) | -26,1 % (-28,8 to -23,1) | 75,7 % (67,5–80,0) | 6,4 % (3,0–9,0) | -0,1 % (-0,44 to +0,44) |
| Hard bear_highvol | 308 | **+9,3 % (4,1 to 16,8)** | -22,1 % (-24,1 to -20,7) | 72,1 % (64,0–77,5) | 9,7 % (6,5–16,0) | 0,0 % (0,0–0,29) |

## Reading

- **Hard** has a median BTC CI that excludes zero (+4,1 to +16,8 %), but it
  depends on a regime definition with only 308 days. Soft and pooled **do not
  confirm** that bias: their CIs include zero or negative.
- P(returning to 40k) is 70–76 %; P(72k) 6–10 %; P(100k) almost zero. There is no
  robust direction.
- VT7.5 has a median of ~0 % in hard and +0,7 % in soft, with a very narrow CI:
  it is almost flat. The strategy avoids the tail, it does not capture the rebound.
- The hard result may be **regime selection**: if you test many definitions,
  one will have a positive CI. It is not an edge by itself.
- The CI is a historical bootstrap, not a guarantee; it assumes stationarity
  within the regime and does not incorporate macro/ETF/funding.

## Reproduce

```bash
make montecarlo-nested
```

Output: `research/out/montecarlo_nested.json`.

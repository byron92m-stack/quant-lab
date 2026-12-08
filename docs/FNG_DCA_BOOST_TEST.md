# Base DCA + fear boost

Date: 2026-11-18. BTC/USDT 1d + Fear & Greed.
Period: 2018-02-01 → 2026-11-18. Budget: 10.000 USD.
Fee: 0,1 % per buy/sell. Weekly review.

Base rule: fixed weekly buy. Boost: if F&G ≤ 20, buy 2x or 3x the
weekly base. Variants with sells: if F&G ≥ 80, sell 50 % or everything.

| Strategy | Final value | CAGR | Max DD | Invested | Final cash |
|---|---:|---:|---:|---:|---:|
| Base DCA | 38.483 | 16,6 % | -66,5 % | 10.000 | 0 |
| Base + 2x fear20, no reserve | 45.125 | 18,7 % | -69,4 % | 10.000 | 0 |
| Base + 3x fear20, no reserve | **52.024** | **20,6 %** | -71,6 % | 10.000 | 0 |
| Base DCA, 20 % reserve | 32.786 | 14,5 % | -62,4 % | 8.000 | 2.000 |
| **Base + 2x fear20, 20 % reserve** | **38.100** | **16,4 %** | **-65,7 %** | 8.000 | 2.000 |
| Base + 2x fear20, 30 % reserve | 34.588 | 15,2 % | -63,3 % | 7.000 | 3.000 |
| Buy & hold | 68.302 | 24,4 % | -76,6 % | 10.000 | 0 |

## Reading

- **The fear boost improves on base DCA**: 45,1k with 2x and 52,0k with 3x
  versus 38,5k. The average buy price drops from 16.389 to 13.976/12.123.
- **With a 20 % reserve**, the 2x boost gives 38,1k versus 32,8k for base DCA with
  the same reserve: +5,3k. The reserve lowers the return (38,1k vs 45,1k) and barely
  lowers the drawdown (-65,7 % vs -69,4 %), because it is still 80 % invested.
- The 30 % reserve leaves 34,6k; more liquidity, less return.
- **Selling in extreme greed was tested earlier and destroyed the return**
  (18,2k/16,6k). The low drawdown was because cash was left over, not because of robustness.
- The 3x is the best in this sample, but it is the most aggressive and the most exposed
  to the next cycle being different. It is not promoted as an edge.
- If used as an accumulation plan: **weekly base + 2x in fear, without selling
  everything in greed**, with a 20 % reserve. 3x only with a stomach for -70 %.
- It does not change the paper or the current position of 0,11 BTC.

## Sensitivity by start date

Same rule: weekly base, 2x if F&G ≤ 20, no selling, 20 % reserve.

| Start | Boost final | Base final | Buy & hold | Boost - Base |
|---|---:|---:|---:|---:|
| 2018-02 | 38.100 | 32.786 | 68.302 | +5.314 |
| 2019-01 | 29.129 | 27.349 | 165.928 | +1.779 |
| 2020-01 | 20.998 | 19.311 | 87.497 | +1.687 |
| 2021-01 | 14.417 | 13.681 | 21.480 | +735 |
| 2022-01 | 14.401 | 13.790 | 13.202 | +612 |
| 2023-01 | 11.672 | 11.652 | 37.917 | +20 |
| 2024-01 | 8.645 | 8.642 | 14.261 | +2 |

The boost beats base DCA with a reserve **on every date**, but the
delta becomes insignificant if the period has few extreme fear events
(2023-2024). On almost every date buy & hold wins; only in 2022 does the boost
beat buy & hold. It is not an edge; it is an accumulation tilt.

## Reproduce

```bash
make fng-dca-boost
make fng-dca-sensitivity
```

Outputs: `research/out/fng_dca_boost_summary.csv` and
`research/out/fng_dca_sensitivity.csv`.

# Trade bootstrap — VT7.5

Date: 2026-12-06. Freqtrade result: 89 trades, 2017-10-17 → 2026-10-23.
Initial balance: 10.000 USD. Ruin: equity ≤ 50 % of initial.
5.000 trade resamples, block 5 for block bootstrap.

## Historical

| Metric | Value |
|---|---:|
| Trades | 89 |
| Total return | **+300,8 %** |
| Final equity | 40.079 |
| Max DD | **-8,1 %** |
| Worst losing streak | **15** |
| Ruin | No |

## Trade bootstrap

| Metric | Bootstrap | Block bootstrap | Shuffle |
|---|---:|---:|---:|
| P(ruin ≤50 %) | **0,12 %** | 0,12 % | 0,00 % |
| P(negative return) | 0,26 % | 0,14 % | 0,00 % |
| P(DD >20 %) | **9,9 %** | 10,0 % | 5,2 % |
| P(DD >50 %) | 0,12 % | 0,14 % | 0,00 % |
| Return p5 | +84,0 % | +101,4 % | +300,8 % |
| Median return | +283,7 % | +283,6 % | +300,8 % |
| Return p95 | +569,7 % | +553,1 % | +300,8 % |
| DD p5 | **-24,8 %** | -24,8 % | -20,1 % |
| DD median | -10,3 % | -10,3 % | -9,7 % |
| Median losing streak | 12 | 12 | 12 |
| Losing streak p95 | **21** | 22 | 19 |
| P(streak ≥10) | 80,7 % | 82,7 % | 83,7 % |

## Reading

- The historical path (+300,8 %, DD -8,1 %) was a favorable one. Reordering
  trades, the p5 DD rises to **-24,8 %** and the p95 streak to **21 losses**.
- The probability of ruin at 50 % is low (0,12 %), but that of DD >20 % is
  ~10 %. Path dependency risk is real.
- The win rate is low (~24 %); the return depends on a few large winners.
  If those winners come late, the losing streak lengthens.
- The shuffle does not change the total return (same sum), but it does change the DD: the
  sequence matters.
- Trade bootstrap assumes independence; block bootstrap preserves some
  clustering, but not macro regimes. It is not a prediction.
- 89 trades is a small sample; the real interval is wider.

## Reproduce

```bash
make trade-bootstrap
```

Output: `research/out/trade_bootstrap.json`.

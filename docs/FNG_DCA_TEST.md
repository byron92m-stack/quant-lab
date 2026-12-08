# DCA with Fear & Greed (failed as a growth strategy)

Date: 2026-11-18. Data: BTC/USDT 1d + Fear & Greed.
Period: 2018-02-01 → 2026-11-18. Budget: 10.000 USD.
Fee: 0,1 % per buy/sell.

Rule: weekly review; if F&G ≤ fear threshold, buy 1/451 of the budget;
if F&G ≥ greed threshold, sell all BTC. The rest stays in cash.
There is no leverage.

| Strategy | Final value | ROI | CAGR | Max DD | Buys | Sells | Invested | Final cash |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FNG DCA 20/80 | 11.229 | 12,3 % | 1,3 % | -1,5 % | 70 | 5 | 1.522 | 10.843 |
| FNG DCA 15/85 | 10.691 | 6,9 % | 0,8 % | -1,0 % | 37 | 3 | 804 | 10.393 |
| FNG DCA 25/75 | 10.961 | 9,6 % | 1,0 % | -2,3 % | 106 | 7 | 2.304 | 10.420 |
| Weekly DCA | 38.483 | 284,8 % | 16,6 % | -66,5 % | — | — | — | 0 |
| Buy & hold | 68.302 | 583,0 % | 24,4 % | -76,6 % | — | — | — | 0 |

## Reading

- Extreme fear is **rare**: only 8-23 % of the budget was invested.
  77-92 % of the capital stayed in cash. That explains the low return.
- The timing was not bad on the invested capital: 20/80 generated ~80 % on
  what was invested. But the size was too small to move the portfolio.
- The drawdown is low (-1 to -2 %) because **almost everything was cash**, not because the
  strategy is robust.
- Buying only in extreme fear and selling only in extreme greed misses the
  bulk of the uptrend. It is cash drag, not alpha.
- It is not promoted. If one wants to explore it, the correct structure would be
  **base DCA + boost in fear**, not waiting to be all in cash.
- It does not change the paper or the current position.

## Reproduce

```bash
make fng-dca
```

Output: `research/out/fng_dca_summary.csv`.

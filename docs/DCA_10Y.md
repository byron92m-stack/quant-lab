# Monthly BTC DCA — 10 years

Date: 2026-12-08. BTC-USD daily (Yahoo), 2016-12-01 → 2026-12-08.
Buying **100 USD** on the first business day of each month, spot, no sells.
Fee 0,1 % per buy. No taxes or slippage.

| Metric | Monthly DCA |
|---|---:|
| Months | 121 |
| Invested | 12.100 USD |
| BTC accumulated | 1,4155 BTC |
| Average cost | **8.548 USD/BTC** |
| Final price | 46.333 |
| Final value | **65.585 USD** |
| Gain | 53.485 USD |
| ROI | **442 %** |
| XIRR | **31,8 %** |
| BTC max DD | **-83,4 %** |

## Comparable lump sum

Investing the full 12.100 USD at the start (Dec-2016, ~756 USD/BTC):

- Final value: **740.078 USD**
- ROI: **6.016 %**

## Reading

- DCA turns 12.100 USD into 65.585 USD; XIRR 31,8 %. It is a good result,
  but it is **BTC beta in an exceptional window** (initial price ~756).
- Lump sum wins far more because it invested everything at the 2016 low.
  With another start (2018, 2021), the result changes completely.
- DCA reduces the risk of entering everything on the worst day, but **it does
  not eliminate drawdown**: BTC fell -83,4 % along the way.
- It is not alpha or edge; it is accumulation. It does not guarantee 31,8 % in
  the future.
- The average cost 8.548 vs final price 46.333 shows the benefit of buying
  during bear markets.
- No sells, no rebalancing, no leverage.

## Reproduce

```bash
make dca-monthly
```

Output: `research/out/dca_monthly_10y.json`.

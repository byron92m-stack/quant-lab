# Funding / basis carry — research

Date: 2026-11-19. Data: Binance BTCUSDT perpetual funding, 2019-09-10 →
2026-11-19 (7.883 payments every 8 h). Spot/perp 8 h for basis.

It is not a directional strategy. It is a structural carry: long spot + short
perp, collecting funding when it is positive. It is not risk-free.

## Funding

| Metric | Value |
|---|---:|
| Mean per 8 h | 1,04 bp |
| Median per 8 h | 0,93 bp |
| Annualized mean | 11,42 % |
| Annualized median | 10,17 % |
| Positive payments | 85,8 % |
| Negative payments | 14,2 % |
| Cumulative 2019-2026 | 82,2 % |
| Max DD funding-only | -1,39 % |
| Last 30d annualized | 7,03 % |
| Last 90d annualized | 6,02 % |
| 2026 YTD annualized | 3,35 % |
| Rolling 30d minimum | -15,96 % |
| Rolling 30d maximum | 93,80 % |

The 11,4 % is **on the perp notional**, not on total capital, and does not
include fees, basis, margin, or liquidation. The “funding-only” Sharpe is not a
realistic Sharpe.

## Capital and approximate net

- Spot: 1,00 of notional.
- Short perp at 3x: margin 0,333; total capital 1,333.
- Mean return on capital: **~8,6 %**; with current funding ~5,3 %.
- Round-trip fees: ~30 bp; rebalances and negative funding add up.
- At 2x the return drops; at 5x the return rises but so does the risk of
  liquidation and margin call.

## Basis

| Metric | Value |
|---|---:|
| Mean | -1,61 bp |
| Median | -3,84 bp |
| P5 | -6,56 bp |
| P95 | +9,25 bp |
| Positive basis | 25,8 % |
| Last | -4,14 bp |
| Correlation with funding | 0,597 |

The perp usually trades at a **discount** (negative basis) in 2022-2026. A short
perp entered at a discount can lose if the discount closes; positive funding
usually compensates, but not always. Basis and funding are not independent.

## Risks

- Negative funding: 14 % of payments; rolling 30d reached -16 % annualized.
- Adverse basis and margin calls; use low leverage and a buffer.
- Exchange, custody, and stablecoin risk.
- Liquidation of the short perp if BTC rises sharply and there is no margin.
- Fees, rebalancing, slippage, and capacity.
- Regulatory, accounting, and tax.
- It is not a directional edge; it is a carry/operations business.

## Conclusion

It is the only path with a plausible structural edge among those we tested, but
it is compressed: 2026 YTD 3,35 %, last 90d 6,02 %. I would take it to a
**simulator/paper with spot + perp, 2-3x, fees, and margin**, not to live. It is not a
Freqtrade strategy; it requires a separate executor.

## Reproduce

```bash
make funding
```

Output: `research/out/funding.json`.

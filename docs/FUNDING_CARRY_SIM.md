# Funding carry — continuous simulation

Date: 2026-12-06. Binance BTCUSDT spot/perp, 8h funding.
Long spot 1,00 + short perp 1,00; capital 1,333 (margin at 3x).
Fees: 10 bps spot + 5 bps perp per side (total 30 bps).
Equity includes funding, basis change, and fees.

| Metric | Value |
|---|---:|
| Period | 2019-09-10 → 2026-11-20 |
| Cumulative funding | **82,2 %** (on notional) |
| Initial / final basis | +1,3 bp / -8,2 bp |
| Basis effect | +0,09 % |
| Fees | 0,30 % |
| Initial / final equity | 1,3304 / 2,1537 |
| Return on capital | **+61,9 %** |
| Annualized | **6,93 %** |
| Max DD | **-1,55 %** |
| Annualized 8h Sharpe | 5,49 |
| Positive funding | 85,8 % |
| Current 30d funding | 6,97 % annualized |
| Current 90d funding | 5,99 % annualized |

## Reading

- Net carry is **~6,9 % annualized** on capital at 3x, not the 11,4 %
  gross funding rate. The extra capital and fees reduce the return.
- Max DD is low (-1,55 %), but it **does not include** liquidation, gaps,
  margin calls, exchange risk, or extreme negative funding.
- The Sharpe of 5,49 is inflated: funding is nearly deterministic; it does not measure
  basis/margin/counterparty risk.
- Current funding is compressed (~6-7 % annualized). In 2021 it reached 30 %.
- It is a structural edge, but it is an operations business: spot + perp,
  margin, fees, basis, and exchange risk. It is not Freqtrade.
- Do not use high leverage: at 3x the return is modest; at 10x the risk of
  margin call/basis explodes.

Reproduce: `make funding-carry-sim`.
Output: `research/out/funding_carry_sim.json`.

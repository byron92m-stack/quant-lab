# 10-year DCA — BTC vs 60/40 vs Risk budget + AAPL 10 %

Date: 2026-12-08. Yahoo daily, 2016-12-01 → 2026-12-07.
Contribution: **100 USD/month**, 121 months. Monthly rebalancing. Costs 10 bps.

| Portfolio | Invested | Final value | ROI | XIRR | Max DD of value |
|---|---:|---:|---:|---:|---:|
| 100 % BTC | 12.100 | **66.523** | **450 %** | **32,1 %** | **-79,4 %** |
| 60/40 SPY-TLT | 12.100 | 15.639 | 29 % | 5,0 % | -18,9 % |
| Risk budget + AAPL 10 % | 12.100 | **18.463** | **52,6 %** | **8,2 %** | **-15,2 %** |

## Reading

- In absolute return, **BTC DCA wins** by a wide margin: 66,5k vs 18,5k/15,6k.
- On risk, **Risk budget + AAPL 10 %** has better XIRR and lower DD than 60/40:
  8,2 % vs 5,0 %, -15,2 % vs -18,9 %.
- BTC has the highest return and the worst DD (-79,4 %).
- BTC's 32,1 % is beta from an exceptional window (2016 start); it is not edge.
- For someone who prioritizes sleeping well, risk budget + AAPL 10 % is better
  than 60/40 in this sample; to maximize return, BTC, accepting -80 %.
- No taxes, no slippage, no sells; demo/backtest.

## Reproduce

```bash
make dca-portfolios
```

Output: `research/out/dca_portfolios_10y.json`.

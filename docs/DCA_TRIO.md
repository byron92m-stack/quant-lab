# 10-year DCA — 20/50/30 vs 100 % BTC / gold / SPY

Date: 2026-12-08. Yahoo daily, 2016-12-01 → 2026-12-07.
Contribution: **100 USD/month**, 121 months. Costs 10 bps.
The trio is rebalanced monthly to 20/50/30; the 100 % portfolios are monthly buys with no rebalancing.

## Result

| Portfolio | Invested | Final value | ROI | XIRR | Account max DD | TWR CAGR | TWR DD |
|---|---:|---:|---:|---:|---:|---:|---:|
| 100 % BTC | 12.100 | **66.523** | **450 %** | **32,1 %** | **-79,4 %** | 51,1 % | -83,0 % |
| 100 % GLD | 12.100 | 24.560 | 103 % | 13,6 % | -32,5 % | 11,9 % | -34,9 % |
| 100 % SPY | 12.100 | 23.231 | 92 % | 12,6 % | -32,6 % | 12,6 % | -34,1 % |
| **20/50/30** | 12.100 | **34.003** | **181 %** | **19,7 %** | **-24,4 %** | 24,6 % | -30,0 % |
| 15/45/40 | 12.100 | 31.303 | 159 % | 18,1 % | -21,5 % | 21,8 % | -27,4 % |
| 10/50/40 | 12.100 | 28.963 | 139 % | 16,7 % | -19,5 % | 18,9 % | -23,9 % |

`Account max DD` = drawdown of the balance with contributions (what the investor sees).
`TWR` = time-weighted return, without contributions (comparable across portfolios).

## Reading

- **In absolute return 100 % BTC wins by a landslide:** 66,5k vs 34,0k for the trio, 24,6k gold, 23,2k SPY.
  But with **-79 % account drawdown** and -83 % TWR.
- **The trio beats 100 % gold and 100 % SPY on both dimensions:** more final value
  (34,0k vs 24,6k/23,2k) and less DD (-24,4 % vs -32,5 %/-32,6 %). It is the best
  risk/return portfolio in the table.
- **The trio does not compete with BTC on return**, but it turns 12.100 into 34.003 with a DD
  one can endure. BTC turns it into 66.523 with a DD one probably cannot endure.
- **XIRR:** BTC 32,1 %, trio 19,7 %, gold 13,6 %, SPY 12,6 %. The trio's 19,7 % is
  much better than any of its components on their own (gold 13,6 %, SPY 12,6 %).
- **The trio's ACCOUNT DD (-24,4 %) is lower than its TWR DD (-30 %)**: the monthly
  contributions buy cheap during declines and smooth the balance.

## Important caveat

The **2016-2026 window includes the 2017 BTC bull** (~750 → 14.000). That is why
BTC's TWR is 51 % and the trio's is 24,6 %. In the 2018-2026 window the same trio gave
**17,0 %** and BTC **14,0 %**. The trio's result is heavily loaded by 2017-2021.

Do not extrapolate the 19,7 % XIRR. It is beta from an exceptional decade, not an edge.

## Reproduce

```bash
make dca-trio
```

Output: `research/out/dca_trio.json`.

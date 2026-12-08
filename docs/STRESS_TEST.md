# Stress test — VT7.5 by regime

Date: 2026-12-06. BTC/USDT 1d. Strategy VT7.5 entry-sized, costs 10 bps.
`Return` is CAGR within the window; `DD` is the window's max drawdown.

| Window | VT7.5 return | VT7.5 DD | BTC return | BTC DD | Trades | Exposure |
|---|---:|---:|---:|---:|---:|---:|
| 2018 bear | -8,0 % | -11,7 % | -73,1 % | -81,2 % | 12 | 3,4 % |
| 2020 COVID | +3,2 % | -3,0 % | -28,5 % | -53,6 % | 2 | 6,5 % |
| 2021 May crash | -2,6 % | -8,0 % | -66,8 % | -53,1 % | 5 | 6,2 % |
| 2022 bear | -10,6 % | -10,7 % | -64,3 % | -66,9 % | 11 | 2,9 % |
| 2025-26 crash | +0,7 % | -7,1 % | -59,5 % | -65,4 % | 12 | 11,7 % |
| Full sample | +15,1 % | -15,7 % | +24,8 % | -83,2 % | 88 | 12,2 % |

## Reading

- VT7.5 **survives** 2018, 2020, 2021, 2022, and the 2025-26 crash with
  small losses or gains. BTC falls -60/-73 % in those windows.
- It gives up return: full sample +15,1 % CAGR vs +24,8 % for BTC, but with
  DD -15,7 % vs -83,2 %.
- Exposure is low (3-12 %), which is why DD is low. It is not that it predicts;
  it is that it is flat much of the time.
- In 2022 and 2018 it loses little, but does not win; the edge is defensive, not alpha.
- Costs 10 bps included; no additional slippage.

Reproduce: `make stress-test`.
Output: `research/out/stress_test.json`.

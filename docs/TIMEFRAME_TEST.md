# Other timeframes — 1d, 4h, 1h

Date: 2026-12-06. Same logic as VT7.5:

- SMA of **50 days** (50 × bars/day).
- Vol target 7,5 % with a **30-day** window.
- Entry/exit at the bar close, shift 1.
- Costs 10 bps per side.
- Train ≤2024-12-31; holdout 2025-2026.
- 1d: 1 bar/day; 4h: 6; 1h: 24.

| TF | Train Sharpe | Train DD | Train trades | Holdout Sharpe | Holdout DD | Holdout trades |
|---|---:|---:|---:|---:|---:|---:|
| 1d | 1,14 | -15,2 % | 64 | **0,46** | -7,4 % | 23 |
| 4h | 1,20 | -19,2 % | 140 | 0,39 | -8,1 % | 49 |
| 1h | 1,14 | -19,3 % | 278 | **0,07** | -8,8 % | 113 |

## Read

- Dropping to 4h/1h **does not improve** the holdout: more trades, more costs, more noise.
- 1h nearly eliminates the holdout Sharpe (0,07) and multiplies trades by 5.
- 1d remains the best trade-off.
- No alternative timeframe is promoted; the paper stays on 1d.
- 5m is not tested: data only exists from 2024 and the horizon is too short
  to conclude.

Reproduce: `make timeframe-sweep`.
Output: `research/out/timeframe_sweep.json`.

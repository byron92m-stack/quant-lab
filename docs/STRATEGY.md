# Strategy

## SmaVolTargetStrategy (active in paper)

File: `user_data/strategies/SmaVolTargetStrategy.py`
Config: `config/freqtrade-paper-sma50-vol.json`

| Parameter | Value |
|---|---|
| Market | BTC/USDT spot |
| Timeframe | 1d |
| Direction | long/flat |
| Positions | 1 |
| Leverage | 1x |
| Entry | close > SMA50 |
| Exit | close < SMA50 |
| Sizing | 7.5 % annual vol targeting on entry; no daily rebalancing |
| Volatility | 30d std of log-returns × √365 |
| Exposure cap | 1.0 |
| Stoploss | -50 % (catastrophic) |
| Minimum ROI | disabled (1000 %) |
| Orders | market |

## Freqtrade backtest (current paper, VT7.5)

Period 2017-10-16 → 2026-11-12, with protections:

- 89 trades
- +300.80 %
- daily wallet Sharpe 1.21
- max wallet underwater 15.27 %
- absolute drawdown 12.94 %
- win rate 23.6 %

Historical VT10: +477.68 %, Sharpe 1.24, 18.38 % underwater. Changed to VT7.5
on 2026-11-13 to respect the 15-20 % budget. No slippage. Paper, not live.

## Aligned harness (entry-sized)

Train 2017-08-17 → 2024-12-31. Holdout 2025-01-01 → 2026-10-08 (on-chain coverage).
Selection only with train; holdout not used for choosing. 10 bps/side.

| Variant | Train Sharpe | Train max DD | Holdout Sharpe | Holdout ann_log | Holdout max DD |
|---|---:|---:|---:|---:|---:|
| SMA50_VT10 | 1.207 | -20.1 % | 0.507 | 0.045 | -9.7 % |
| + CDD filter | 1.215 | -20.0 % | 0.529 | 0.047 | -9.4 % |
| + Fees filter | 1.205 | -19.9 % | 0.507 | 0.045 | -9.7 % |
| + CDD size | 1.190 | -18.5 % | 0.424 | 0.036 | -9.9 % |
| + Hashrate filter | 1.198 | -20.2 % | 0.593 | 0.052 | -8.2 % |

- Family PBO: **0.900**. There is no material improvement with on-chain; not promoted.
- The baseline train max DD is **-20.1 %**, just above the 15-20 % budget.
- The previous daily-rebalanced harness (`SMA50_VT10` 1.321, DD 14.6 %) is a
  different variant; it is not the implemented strategy. It is kept as a reference.

### Entry-sized vol target variants

| Variant | Train Sharpe | Train max DD | Holdout Sharpe | Holdout max DD | Verdict |
|---|---:|---:|---:|---:|---|
| SMA50_VT10 | 1.207 | -20.1 % | 0.507 | -9.7 % | ok, borderline |
| SMA50_VT7.5 | 1.185 | -15.7 % | 0.513 | -7.4 % | ok |
| SMA50_VT5 | 1.154 | -11.2 % | 0.518 | -5.0 % | weak (t 3.135 < 3.144) |

Family PBO: 0.371. `VT7.5` is the best risk/return trade-off: it enters the
15-20 % drawdown budget and keeps the holdout Sharpe. `VT5` is too conservative.
Paper uses VT7.5 since 2026-11-13.

## On-chain features

Source: `data/external/obm_capa3/` (`obm` audit commit `3efb1e0`), 2009-2026-10-08.

- `cdd_z30`: 30d z-score of Coin Days Destroyed.
- `fees_z30`: 30d z-score of fees.
- `hashrate_z30`: 30d z-score of estimated hashrate.
- All use the previous day's value (`shift(1)`) to avoid look-ahead.
- NUPL and MVRV Z require realized value, which is not in the audit-only copy; they were not used.

Result: filters/sizing tested on 1d, with no material improvement and PBO 0.900.
They are not added to paper.

## Protections

Defined in the strategy:

- `DailyLossGuard`: blocks entries until the next UTC day if the day's realized
  loss exceeds 3 % of the initial balance.
- `MaxDrawdown`: blocks entries for 30 days if the equity drawdown exceeds 20 % in
  365 days.
- `StoplossGuard`: blocks entries for 30 days after 3 stoplosses in 365 days.

They block entries; they do not liquidate open positions. The watchdog's external kill
switch attempts to flatten via the local API and stops the container if hard limits are exceeded.

## SmaTrendStrategy (baseline)

File: `user_data/strategies/SmaTrendStrategy.py`

SMA50/200 crossover. Backtest 2018-2026: 10 trades, +213.47 %, max underwater 65.87 %,
Sharpe 0.52. It is kept only as a comparison (`make backtest-trend`).

## Limitations

- A single asset and long-only.
- No slippage or market impact.
- Strategy chosen from a prior family of 22 configurations; the aligned harness
  uses 5 variants and DSR with 27 trials. The on-chain family PBO is 0.900.
- No promoted on-chain features; the tested ones did not improve.
- Donchian entry-sized: negative holdout; not promoted (`docs/DONCHIAN_TEST.md`).
- SMA200/ADX filters: lower DD but worsen holdout; PBO 1.000 (`docs/REGIME_TEST.md`).
- EMA/RSI (direction + momentum): negative holdout in all 4 variants; PBO 0.786 (`docs/EMA_RSI_TEST.md`).
- No ML.

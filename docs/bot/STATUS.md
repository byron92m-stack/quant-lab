# Bot track status

Secondary track: Freqtrade BTC/USDT spot bot, 1d, long/flat, no leverage.
The main result of the repository is the multi-asset portfolio; this page keeps
the bot evidence in one place.

## Strategies

- `SmaVolTargetStrategy` (active in paper): long when close > SMA50; volatility
  sizing (7.5% annual target on entry, cap 1x, no daily rebalancing). This is the
  `SMA50 + VT7.5` combination.
- `SmaTrendStrategy` (baseline): SMA50/200 crossover, kept for comparison with
  `make backtest-trend`.

## Current status

- Harness aligned (entry-sized): VT7.5 train 2017-08-17 -> 2024-12-31 Sharpe
  1.185, max DD -15.7%; holdout 2025-01-01 -> 2026-10-08 Sharpe 0.513,
  ann_log 0.034, max DD -7.4%. VT10 sits on the edge (-20.1%).
- On-chain CDD/fees/hashrate z30: tested as filter/sizing; no material
  improvement and PBO 0.900; not promoted.
- Donchian entry-sized (2017-10-16 -> 2026-11-12): negative holdout; not promoted.
- SMA200/ADX filters on VT7.5: lower DD but worse holdout; PBO 1.000; not promoted.
- Entry-sized variants: VT7.5 train DD -15.7%, holdout Sharpe 0.513/-7.4%; VT5
  -11.2%/0.518 but weak; VT10 -20.1% on the edge. Paper uses VT7.5 since
  2026-11-13.
- Freqtrade backtest of `SmaVolTargetStrategy` VT7.5 (2017-10-16 to 2026-11-12,
  with protections): 89 trades, +300.80%, wallet daily Sharpe 1.21, wallet max
  underwater 15.27%, absolute drawdown 12.94%, win rate 23.6%.
- Baselines 2017-2026: `DONCH20` Sharpe 0.773, `VOLTGT20` 0.674, `MOM90` 0.502,
  `SMA200` 0.496, `HODL` 0.453.
- Active protections: `DailyLossGuard` (3% daily), `MaxDrawdown` (20% in 30 days),
  `StoplossGuard` (3 stops in 30 days) and the watchdog hard kill switch
  (stale data > 3d, daily loss > 3%, drawdown > 20%).
- Conclusion: **paper trading only**. The candidate does not have enough
  evidence for live. Next step: 3-6 months of paper and a drawdown/operations
  review.

## Official learning strategies

`user_data/strategies/learning/` contains `Strategy001` to `Strategy005` from the
official Freqtrade repository. 5m backtest 2024-2026: all lose (-23% to -68%)
with drawdowns of 34-74%. They are not used in paper/live; they are kept as study
material. `make official` reproduces them. DeepAlpha and FreqAI are not installed
in this phase.

## Paper and live

- Paper: `dry_run: true`, SQLite `tradesv3.sma50vol.dryrun.sqlite`, no keys.
- Watchdog: `ops/watchdog.py`, systemd timer every 5 minutes; state in
  `state/watchdog.json`. It checks heartbeat, `data_through`, local API, equity,
  drawdown and daily loss. Hard kill switch: stale data > 3 days, daily loss > 3%
  or drawdown > 20% -> flatten attempt, stop the bot, do not restart. Resume:
  `make resume`.
- Live: only after the validation and paper gates; trade-only keys, no
  withdrawal, IP allowlist, subaccount and 2FA. See `RUNBOOK.md`.

## On-chain data

`data/external/obm_capa3/` is a static OBM audit copy. `research/onchain.py`
computes CDD/fees/hashrate z30 point-in-time; it is not used in paper and the OBM
data is not incremental. See [`data/external/README.md`](../../data/external/README.md).

Back to the [bot index](README.md) or the [documentation index](../INDEX.md).

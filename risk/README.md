# Risk

This folder covers two separate scopes:

- the **systematic bot** rules below;
- the **manual trading review** process in `PLAYBOOK.md`, `POSTMORTEM_2026-12.md`
  and `JOURNAL.md`. Manual trades are journaled in `state/manual_journal.csv`
  (gitignored) and never feed the systematic portfolio backtest.

The repo remains paper-only. Live execution is outside its scope.

## Systematic bot

Initial lab rules:

- A single position in BTC/USDT.
- Spot, no leverage, long/flat.
- Catastrophic stoploss in the strategy; the main exit is the signal.
- Volatility sizing implemented in `SmaVolTargetStrategy`: 7.5% annual target
  on entry, cap 1x, no daily rebalancing.
- Tolerated max drawdown: 15-20%. Paper VT7.5: train -15.7%, holdout -7.4%,
  Freqtrade wallet 15.27%. Historical VT10: 18.38% wallet.
- No live until 3-6 months of paper are completed and the `docs/bot/RUNBOOK.md` checklist is done.

## Active protections

They are defined in `SmaVolTargetStrategy` and loaded at startup:

- `DailyLossGuard`: blocks new entries until the next UTC day if the day's realized
  loss exceeds 3% of the initial balance.
- `MaxDrawdown`: blocks new entries for 30 days if the equity drawdown exceeds
  20% in a 365-day window.
- `StoplossGuard`: blocks new entries for 30 days after 3 stoplosses in 365 days.

The protections block entries; **they do not liquidate open positions**. In the 2017-2026 backtest
they did not trigger, so they do not change the metrics.

## Watchdog and hard kill switch

`ops/watchdog.py` runs every 5 minutes via systemd and checks:

- container `quant-freqtrade` active;
- recent heartbeat (< 5 min) and status `RUNNING`;
- bot's `data_through` (age <= 3 days);
- Freqtrade local API accessible with auth (for flatten);
- equity, drawdown and daily realized loss from the DB;
- errors in the last hour.

If the process is hung, the container is down or there is no heartbeat, it restarts
(at most once every 30 minutes, with a 5-minute grace period from startup).

Hard kill switch: if `data_through` exceeds 3 days, the daily realized loss exceeds
3% or the drawdown exceeds 20%, it writes `state/killed`, attempts to flatten via the local API
(`POST /forceexit`, 45 s timeout), stops the container and does **not** restart it. If the
flatten fails, it still stops and alerts. To resume:

```bash
make resume
```

Pending for live:

- test the flatten with a real position in paper;
- automatic position reconciliation;
- test Telegram/webhook with real credentials.

## Manual trading review

- [`PLAYBOOK.md`](PLAYBOOK.md): hard limits, pre-trade checklist, entry/exit and
  re-entry rules, account circuit breakers, journal and promotion gate.
- [`POSTMORTEM_2026-12.md`](POSTMORTEM_2026-12.md): anonymized review of one 10x
  paper trade and the pending order that repeated the same leverage error.
- [`EXPERIMENT_2026-12.md`](EXPERIMENT_2026-12.md): pre-registered three-order
  test with exact entries, stops, targets, order ids and evaluation protocol.
- [`JOURNAL.md`](JOURNAL.md) and [`journal_template.csv`](journal_template.csv):
  one-row-per-trade journal and the stats command.
- [`docs/research/BTC_EVENT_STUDY.md`](../docs/research/BTC_EVENT_STUDY.md):
  what happened after -15% days and 20-day low sweeps (fixed thresholds, no
  optimization).
- [`docs/research/ETF_FLOWS.md`](../docs/research/ETF_FLOWS.md): US spot BTC ETF
  flows, regimes and the look-ahead rule.

Sizing and liquidation check:

```bash
make position-size EQUITY=100000 RISK=1 ENTRY=45000 STOP=40000 LEV=3 TP=50000
```

ETF flow and positioning analysis with provenance:

```bash
make etf-flows
make etf-flows-check
make positioning
make positioning-refresh
make positioning-check
```

Journal stats:

```bash
make journal-stats JOURNAL=state/manual_journal.csv
```

The manual track is a personal risk process, not a signal service. It does not
change the systematic paper portfolio and it is not financial advice.

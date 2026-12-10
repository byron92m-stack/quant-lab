# Manual trading journal

One row per trade. The CSV lives in `state/manual_journal.csv`, which is
gitignored: personal P&L never enters the repository.

```bash
cp risk/journal_template.csv state/manual_journal.csv
make journal-stats JOURNAL=state/manual_journal.csv
```

## Fields

| Field | Meaning |
|---|---|
| `trade_id` | Unique id, e.g. `2026-12-001` |
| `date_open` | Entry date/time, ISO format |
| `date_close` | Exit date/time; blank while open |
| `symbol` | `BTCUSD`, `BTCUSDT`, ... |
| `side` | `long` or `short` |
| `entry` | Fill price |
| `stop` | Stop price at entry |
| `take_profit` | Planned target; blank if none |
| `exit` | Fill price on exit; blank while open |
| `size_units` | Units (BTC), not USD |
| `leverage` | 1 for spot, 3 for 3x, ... |
| `fees` | Total fees in USD |
| `risk_amount` | USD risked to the stop; optional, computed if blank |
| `pnl` | Net P&L in USD; optional, computed if blank |
| `r_multiple` | P&L / risk_amount; optional, computed if blank |
| `setup` | One named setup, e.g. `pullback`, `reclaim`, `breakout-retest` |
| `rule_id` | Rule from `PLAYBOOK.md`, e.g. `R-ENTRY-2` |
| `notes` | Thesis, invalidation, mistake, lesson. No account numbers or keys |
| `flow_5d_usd_m` | ETF net flow, 5 sessions before entry |
| `flow_20d_usd_m` | ETF net flow, 20 sessions before entry |
| `funding_30d_ann_pct` | 30d mean funding, annualized |
| `basis_bp` | Perp-spot basis at entry, bp |
| `oi_pct_30d` | Open-interest percentile (30d) |
| `fng` | Fear & Greed at entry |
| `context_flags` | Active positioning flags, e.g. `extreme_fear;negative_basis` |

## Example

```csv
trade_id,date_open,date_close,symbol,side,entry,stop,take_profit,exit,size_units,leverage,fees,risk_amount,pnl,r_multiple,setup,rule_id,notes,flow_5d_usd_m,flow_20d_usd_m,funding_30d_ann_pct,basis_bp,oi_pct_30d,fng,context_flags
2026-12-001,2026-12-04 18:52,2026-12-05 05:33,BTCUSD,long,44991.59,42000,50000,42002.70,0.33,10,0,987.22,-986.33,-1.00,pullback,R-ENTRY-1,Stop at prior low; swept; 10x too high,-1799.0,-6709.3,5.39,-5.0,100.0,6.0,extreme_fear;negative_basis
```

The example is the trade from `POSTMORTEM_2026-12.md`. It is intentionally a
losing trade: the journal is for learning, not for a highlight reel.

## Context before entry

1. `make etf-flows`
2. `make positioning`
3. Write the pre-trade row with the setup and risk.
4. Run `make journal-context JOURNAL=state/manual_journal.csv`.

The helper looks up the **last observation known at `date_open`**. Daily series
(ETF flows, OI, F&G) are lagged by one day for intraday entries; funding and
basis use their exact 8h timestamps. It never uses data published after the entry.
Existing values are preserved unless you pass `--force` via the CLI.

## Rules

- Write the pre-trade row **before** placing the order. The stop and size are
  not allowed to change afterwards without a new row.
- Open trades have a blank `exit`; the report counts them separately and
  excludes them from the statistics.
- Use USD for `fees`, `risk_amount` and `pnl`; use BTC for `size_units`.
- Keep one `setup` and one `rule_id` per trade so the stats can group them.
- If a rule was broken, say so in `notes`; rule adherence is a statistic too.
- Do not put account ids, API keys, emails or screenshots with PII in the CSV.

## What the report gives you

- number of closed and open trades;
- win rate, expectancy in R, profit factor;
- average win/loss in R, total P&L, max drawdown;
- average holding time;
- the same stats grouped by `setup` and by `rule_id`.

With one trade the report is an anecdote. The target is 30-50 closed trades
across at least two regimes before changing the playbook or considering real
money.

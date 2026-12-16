---
name: Market Weekly Review
description: Monday review of the previous week's BTC/GLD/SPY paper strategy and update for the current week: price action, technicals, ETF flows, funding, OI, F&G, macro calendar, TradingView paper positions/orders, bot health and risk rules.
---

# Market Weekly Review

Run this on Mondays (or when asked to review the previous week and update the
plan for the current week). The lab is **paper-only**. This skill is
**read-only by default**: it analyzes and proposes, it does not trade.

## Inputs

- The repository at the current working directory.
- TradingView paper account via the browser: positions, working orders, order
  history, fills, TP/SL attachments and expiries.
- Local state and rules:
  - `state/manual_journal.csv`
  - `risk/EXPERIMENT_2026-12.md` (the active pre-registered experiment)
  - `risk/PLAYBOOK.md`, `risk/JOURNAL.md`
  - `state/watchdog.json`, `state/alerts.jsonl`, `state/portfolio-paper.*`
- Market data via `references/data-sources.md`: Binance/Yahoo prices,
  alternative.me F&G, Binance futures funding/OI, Farside ETF flows, macro
  calendar and TradingView watchlist.

## Guardrails

- **Paper only.** No live orders, exchange keys or real money.
- **Do not place, cancel or modify TradingView orders or portfolio weights**
  unless the user explicitly asks. Propose the change and its reason first.
- Do not rewrite a pre-registered thesis or stop mid-experiment. Record facts
  and deviations; update results only after the user approves.
- Never print `.env`, API keys, tokens, passwords or personal PII.
- State the timestamp and timezone. A daily candle in progress is not a close.
- Separate observed facts from interpretation. If data is stale or missing, say
  so instead of filling the gap.
- Cite the source file or endpoint and its as-of date for every number. If a
  source fails, mark it failed; do not reuse an older value or memory. Make no
  performance promises.

## Monday workflow

1. **Set the dates.** Last Monday-Sunday review; current Monday-Friday plan.
   Note UTC and local chart timezone.

2. **Last week in review.**
   - BTC/GLD/SPY: open/high/low/close, weekly change, range, key macro events.
   - ETF flows: daily and weekly, breadth and ex-GBTC; distinguish a narrow
     one-week inflow from a regime change.
   - F&G, funding, basis and open interest.
   - TradingView paper: fills, exits, working orders, expiry, balance, equity,
     realized/unrealized PnL, margin and R multiples.
   - Bot health: `quant-freqtrade`, `quant-watchdog`, portfolio paper timer,
     `make paper-status`, `make paper-check`, alerts and recurring errors.
   - Grade the previous plan on three axes: thesis, process, outcome. Record
     deviations (leverage, missing TP2, late journal update, etc.).

3. **Technical dashboard.**
   - 1D, 4H and 1H: position vs SMA20/SMA50/SMA200 and EMA20/EMA50, RSI14,
     MACD/signal/histogram, ADX14, ATR14 and Bollinger.
   - Structure: higher/lower highs and lows, range/compression, volume.
   - Support and resistance levels; note which levels are daily closes versus
     intraday wicks.

4. **Fundamental dashboard.**
   - Macro: FOMC/CPI/PPI/retail sales/PMI/claims for the current week; DXY,
     US10Y, VIX, SPX, gold and oil. Optional regime checks: 10Y-2Y and 10Y-3M
     curve, HY OAS, NFCI, Sahm rule, CPI YoY and real fed funds; VIX term
     structure (VIX9D/VIX/VIX3M/VIX6M/VVIX: contango vs backwardation and
     percentiles). See `references/data-sources.md`.
   - Crypto: ETF flows, F&G, funding, basis, OI; liquidations if available.
     Optional cross-asset positioning: CFTC TFF Leveraged Funds net positions
     and percentile for CME Bitcoin, E-mini S&P, 10Y/2Y and VIX (weekly).
   - Note the date of each print and whether it is a forecast or actual.

5. **Current week plan.**
   - Scenarios: base / bull / bear, with explicit triggers and invalidation.
   - For every open position/order: keep, cancel or adjust? Include entry,
     stop, TP1/TP2, expiry, current R, MFE/MAE, margin and risk.
   - Risk budget: total concurrent risk, margin, available funds and
     liquidation buffer. Do not add orders if the budget is already used.
   - Calendar of events and levels to watch.

6. **Output.** Use this compact structure:
   - One-line verdict.
   - Last week scorecard (thesis/process/outcome).
   - Bot and account status.
   - Open positions and working orders table.
   - Technical table and key levels.
   - Fundamental table and calendar.
   - Scenarios and actions for the current week.
   - Deviations/decisions needed.
   - Sources and timestamps.

7. **Only after explicit approval** update `state/manual_journal.csv`, the
   experiment results, or TradingView paper orders.

## Supporting file

Read `references/data-sources.md` for the exact local commands and public
endpoints used by this workflow.

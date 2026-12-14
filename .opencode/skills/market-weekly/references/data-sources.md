# Market weekly data sources

All commands assume the repository root. Paper and analysis only; never print
`.env` values, keys or tokens.

## Repo state and bots

```bash
git status --short
docker ps --format '{{.Names}}\t{{.Status}}'
systemctl status quant-freqtrade.service --no-pager
systemctl status quant-watchdog.timer --no-pager
systemctl status quant-portfolio-paper.timer --no-pager
make paper-status
make paper-check
docker compose run --rm research /freqtrade/research/journal_stats.py \
  --journal /freqtrade/state/manual_journal.csv
```

- `state/watchdog.json` has bot state, data_through, equity, open_trades and
  recent errors.
- `state/alerts.jsonl` has recent warnings.
- `state/manual_journal.csv` is local and gitignored.

## TradingView paper account

Open the TradingView chart in the browser and read:

- **Positions**: symbol, side, quantity, avg fill, TP, SL, last, uPnL, margin,
  leverage.
- **Orders**: working limits, attached TP/SL, inactive legs, expiry, order IDs.
- **Trade history**: fills and exits for the review period.
- **Account panel**: balance, realized PnL, unrealized PnL, equity, margin,
  available funds and buffer.

Use exact fills and timestamps from the UI. Do not infer a fill from a candle
alone.

## Prices and indicators

The repo providers are in `quantlab.data.providers`:

```bash
docker compose run --rm --entrypoint python research -c "
from quantlab.data.providers.binance import fetch_klines
f = fetch_klines('BTCUSDT', '1d', start='2026-10-01', end='2026-12-15')
print(f.tail(10)[['date','open','high','low','close','volume']].to_string(index=False))
"
```

Indicator set: SMA20/50/200, EMA20/50, RSI14, MACD(12,26,9),
ADX14 with +DI/-DI, ATR14 and Bollinger(20,2). Use closed daily candles for
bias; label the current intraday bar as partial.

For GLD/SPY use `quantlab.data.providers.yahoo.fetch_chart` or the committed
`docs/data` summaries.

## Crypto flows and positioning

```bash
# Fear & Greed (Alternative.me)
curl -s 'https://api.alternative.me/fng/?limit=7'

# Binance USD-M funding / mark / index
curl -s 'https://fapi.binance.com/fapi/v1/premiumIndex?symbol=BTCUSDT'

# Binance USD-M open interest
curl -s 'https://fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT'
```

Local historical copies (may lag the current day):

```bash
tail -8 data/external/etf_flows/btc_etf_flows.csv
tail -8 data/external/fear_greed.csv
tail -5 data/external/funding_btcusdt.csv
tail -5 data/external/oi_btcusdt.csv
```

For the latest weekly ETF flow and breadth, check Farside/Cointelegraph/news and
state the period end date. Distinguish a narrow one-week inflow from a sustained
regime change.

## Macro

Search the current week's calendar (FOMC, CPI, PPI, retail sales, PMI, claims)
and use TradingView's watchlist for DXY, US10Y, VIX, SPX, gold and oil. State
the date/time and whether a print is actual or forecast.

## Rules and records

- Read `risk/PLAYBOOK.md` before judging stops, targets, leverage or risk.
- Read the active experiment in `risk/EXPERIMENT_2026-12.md` and keep its
  original plan intact.
- `docs/DECISIONS.md` records the 20/50/30 paper-base decision; do not change
  weights from a weekly review without explicit approval.

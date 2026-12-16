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

### Optional regime checks

FRED public CSV (no key), latest value, 1-month change and 5-year percentile:

```bash
curl -s 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y2Y'
curl -s 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y3M'
curl -s 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAMLH0A0HYM2'
curl -s 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=NFCI'
curl -s 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=SAHMREALTIME'
curl -s 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL'
curl -s 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=FEDFUNDS'
```

Simple red flags (context only, not a trigger): inverted 10Y-2Y or 10Y-3M,
HY OAS >= 5.0, NFCI > 0, Sahm >= 0.50, CPI YoY > 3.0%, real fed funds > 2.0.

### VIX term structure (optional)

Cboe public history CSVs (no key):

```bash
for v in VIX9D VIX VIX3M VIX6M VVIX; do
  curl -s "https://cdn.cboe.com/api/global/us_indices/daily_prices/${v}_History.csv"
done
```

Compare VIX9D/VIX, VIX/VIX3M and VIX3M/VIX6M: above 1.00 is near-term
backwardation, below 1.00 contango. Note the 3-year percentile of VIX and VVIX.

### CFTC leveraged-fund positioning (optional)

CFTC TFF futures-only Socrata dataset `gpe5-46if` (weekly; as of Tuesday,
released Friday). Contract codes: E-mini S&P 500 `13874A`, VIX `1170E1`,
10Y `043602`, 2Y `042601`, CME Bitcoin `133741`.

```bash
curl -sG 'https://publicreporting.cftc.gov/resource/gpe5-46if.json' \
  --data-urlencode "\$where=cftc_contract_market_code='133741'" \
  --data-urlencode '$order=report_date_as_yyyy_mm_dd DESC' \
  --data-urlencode '$limit=5'
```

Report Leveraged Funds net = long - short, weekly change, net as % of open
interest and 3-year percentile. It is context for crowding, not an entry signal;
state the report date.

## Rules and records

- Read `risk/PLAYBOOK.md` before judging stops, targets, leverage or risk.
- Read the active experiment in `risk/EXPERIMENT_2026-12.md` and keep its
  original plan intact.
- `docs/DECISIONS.md` records the 20/50/30 paper-base decision; do not change
  weights from a weekly review without explicit approval.

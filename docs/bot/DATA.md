# Data — Freqtrade track

> **Scope:** OHLCV data for the crypto bot (Freqtrade). For the direct research
> ETL (Binance/Yahoo/FRED → Parquet + manifests), see `docs/DATA_PIPELINE.md`.

## Source

Binance spot via Freqtrade (`download-data`). Public data; no keys required.

## Local coverage

| Timeframe | Rows | From | To | File |
|---|---:|---|---|---|
| 1d | 3,375 | 2017-08-17 | 2026-11-12 | `BTC_USDT-1d.feather` |
| 4h | 20,237 | 2017-08-17 04:00 | 2026-11-13 12:00 | `BTC_USDT-4h.feather` |
| 5m | 301,741 | 2024-01-01 | 2026-11-13 | `BTC_USDT-5m.feather` |

Path: `user_data/data/binance/`. Feather format. The directory is ignored by git.

## Update

```bash
make download
```

Downloads 1d and 4h from 2017. The 5m was downloaded separately to test the
official learning strategies.

## Backtest period

- Binance opened in July 2017; BTC/USDT starts on **2017-08-17**. There is no
  Binance data from 2016.
- 1d/4h/1h: from 2017-08-17. 5m: from 2024-01-01.
- Aligned harness: 2017-08-17 → 2026-10-08; train until 2024-12-31, holdout
  2025-01-01 → 2026-10-08.
- Freqtrade VT7.5: 2017-10-16 → 2026-11-12 (60 warmup candles on 1d).
- Full active/passive DCA: 2017-08-17 → 2026-11-12; the "recent" grid/DCA
  tests used 2024-2026.
- Donchian entry-sized: metrics from 2017-10-16 → 2026-11-12.
- Regime filters: metrics from 2018-03-05 (SMA200 warmup) → 2026-11-12.
- To start in 2016 you would have to use Bitstamp/Bitfinex/Coinbase and splice with
  Binance, documenting the venue change. It would not be pure Binance.

## External on-chain data

`data/external/obm_capa3/` contains the 23 daily series of the OBM audit:

- Source: external OBM audit, commit `3efb1e0`
- Coverage: 2009-01-03 → 2026-10-08
- Integrity: `SHA256SUMS`
- Current use: `research/onchain.py` computes CDD/fees/hashrate z30; not used in paper
- Intended use: NUPL/MVRV Z require realized value, which is not in the audit-only copy

## Quality

- The watchdog checks the bot's `data_through` (<= 3 days) and, as a fallback, Binance.
- The 4h has 8 gaps > 1.5x (max 32 h); the 1d and 5m have no gaps.
- There is not yet an automatic gap/duplicate check in the local files.
- Data is not edited by hand.

## Fear & Greed

`data/external/fear_greed.csv` contains the daily Fear & Greed index from
alternative.me (2018-02-01 → 2026-11-19). It is used only in research
(`research/downside.py`); it does not enter paper trading.

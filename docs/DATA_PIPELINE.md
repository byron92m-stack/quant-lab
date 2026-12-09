# Data pipeline — direct, no OpenBB

There are **two data tracks**:

- **Research / portfolio:** direct ETL (Binance + Yahoo + FRED) → Parquet + manifests.
- **Crypto bot:** Freqtrade `download-data` → feather (see `docs/bot/DATA.md`).

This document covers the research track. OpenBB is not used as a main dependency.

## Flow

```mermaid
flowchart LR
    B[Binance API] --> E[quantlab.data.ingest]
    Y[Yahoo Finance] --> E
    F[FRED CSV] --> E
    E --> RAW[data/raw/*.parquet]
    E --> PROC[data/processed/*.parquet]
    E --> MAN[data/catalog/manifests/*.json]
    RAW --> AUD[audit / checksum]
    PROC --> BT[portfolio backtest]
    PROC --> RES[research: pairs, trio, DCA]
    PROC --> PB[paper portfolio bot]
```

## Sources

| Asset | Source | Frequency | Period | Role |
|---|---|---|---|---|
| BTCUSDT | Binance API | 1d | 2017-08 → today | return / tail |
| ETHUSDT | Binance API | 1d | 2017-08 → today | research |
| GLD | Yahoo Finance | 1d | 2004 → today | real diversifier |
| SPY | Yahoo Finance | 1d | 1993 → today | equity beta |
| TLT | Yahoo Finance | 1d | 2002 → today | control / comparison |
| SHY | Yahoo Finance | 1d | 2002 → today | cash / buffer |
| AAPL | Yahoo Finance | 1d | 1980 → today | single-stock satellite |
| DFII10 | FRED CSV | daily | 2003 → today | real yield |
| BAMLH0A0HYM2 | FRED CSV | daily/weekly | 2023-12 → today (original series 1996; public CSV truncated) | HY OAS |
| DTWEXBGS | FRED CSV | daily | 2006 → today | broad dollar |
| WALCL | FRED CSV | weekly | 2002 → today | Fed balance sheet |

Research period: **2018-01-01 → today**. Train ≤2024-12-31; holdout 2025-2026.
DCA uses 2016-12 → 2026-12 (Yahoo BTC-USD, GLD, SPY).

### ETF flows (manual)

US spot BTC ETF flows are maintained separately from the price/macro ETL:

- **Source:** Farside Investors,
  https://farside.co.uk/bitcoin-etf-flow-all-data/ (US spot only).
- **File:** `data/external/etf_flows/btc_etf_flows.csv` (gitignored).
- **Units:** USD millions; negative = net outflow; blanks = not reported.
- **Update:** manual, once per day after the US close. See
  `data/external/etf_flows/README.md`.
- **Analysis:** `make etf-flows` writes `research/out/etf_flows.json`.
- **Timing:** the flow for day T is published after the close; the analysis
  enters at the close of T+1 to avoid look-ahead.

## Storage

```text
data/
├── raw/
│   ├── binance/*.parquet
│   ├── yahoo/*.parquet
│   └── fred/*.parquet
├── processed/
│   ├── prices_daily.parquet
│   └── macro_daily.parquet
├── external/
│   └── etf_flows/btc_etf_flows.csv
└── catalog/
    └── manifests/*.json
```

- **Parquet** for columns and compression.
- **Manifests** in `data/catalog/manifests` with source, date, rows, range and checksum.
- `data/raw`, `processed` and `catalog` are gitignored.
- There is no DuckDB; Parquet + pandas is enough for this volume.

Integrity check:

```bash
make verify-data
```

It checks that every file referenced by a manifest still exists and that its
SHA-256 matches. The ETL also verifies at the end of each run and fails if anything
does not add up.

## ETL

```bash
make ingest-data
```

or:

```bash
docker compose run --rm research -m quantlab.data.ingest --source all --start 2018-01-01
```

Sources separately:

```bash
docker compose run --rm research -m quantlab.data.ingest --source binance
docker compose run --rm research -m quantlab.data.ingest --source yahoo
docker compose run --rm research -m quantlab.data.ingest --source fred
```

`make ingest-data` is a **full refresh**, not incremental: it rewrites the panel from
the configured start. It is simple and reproducible; for production an incremental
mode with `start = last_date + 1` would be added.

The ETL warns if an asset or series starts after `RESEARCH_START` (2018-01-01).
That happens today with `BAMLH0A0HYM2` (see below).

## Schema

`prices_daily.parquet`:

```text
date, open, high, low, close, adj_close, volume, asset, source
```

`macro_daily.parquet`:

```text
date, value, series
```

## Quality and assumptions

- Dates normalized to UTC day.
- ETFs use `adj_close` (splits/dividends); BTC uses `close`.
- Portfolio aligns by **common dates** (inner join); no forward-fill for trading.
- BTC trades 24/7; ETFs have holidays and different hours.
- FRED delivers the **revised** value, not the vintage point-in-time. For critical macro
  ALFRED or a vintage source would be needed.
- FRED is downloaded with `urllib` by default (some custom User-Agents
  get a timeout) and with **3 retries**; if it fails, the ETL raises a clear error.
- **Coverage of `BAMLH0A0HYM2`:** the public FRED CSV download only returns
  from **2023-12-11** (~784 rows), not the full history. The HY OAS leg of the
  macro overlay is therefore partial; the overlay is exploratory and **not adopted**.
  The ETL prints `WARN macro BAMLH0A0HYM2 starts 2023-12-11 after 2018-01-01`.
- Yahoo may change format or rate-limit; the ETL validates and caches.
- Data is not edited by hand.

## Limitations

- No automatic gap/duplicate check across all local files (there are
  one-off validations and manifests).
- No order book or intraday data for the portfolio; it is a daily strategy.
- No financing costs or taxes.
- `BAMLH0A0HYM2` only covers from 2023-12 in the public download; the macro overlay
  is not reproducible with full HY OAS from 2018.

## Freqtrade track

The crypto bot uses another path (`user_data/data/binance/*.feather`) and another command
(`make download`). Details in `docs/bot/DATA.md`.

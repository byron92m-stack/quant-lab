# Data pipeline — four routes, no OpenBB

There are **four data routes**:

1. **Bot OHLCV (Freqtrade):** Binance → feather. Feeds the crypto bot and the
   volume-profile research. Details in `docs/bot/DATA.md`.
2. **Research / portfolio ETL:** Binance + Yahoo + FRED → Parquet + manifests.
   Feeds the portfolio backtest, validation and dashboard.
3. **Paper prices:** Binance + Yahoo → local SQLite. The paper bot does **not**
   read the research Parquet, so the paper track stays independent from the
   research ETL. `make paper-check` validates that local state; it is not part of
   the Parquet manifests.
4. **External manual inputs:** Farside ETF flows, OBM on-chain and F&G/funding
   CSVs. Feed analysis and risk context; they do **not** feed the portfolio
   backtest.

Routes 1, 2 and 3 are automated. Route 4 is manual by design: the sources are
HTML/CSV, have no stable API, or have terms that make a scraper a liability.
OpenBB is not used as a main dependency.

## Routes at a glance

| Route | Objective | Source | Command | Output | Consumer |
|---|---|---|---|---|---|
| **Bot OHLCV** | Backtest and dry-run the BTC strategy; build the volume profile | Binance via Freqtrade | `make download` | `user_data/data/binance/*.feather` | Bot, volume profile |
| **Research ETL** | Multi-asset returns, risk, validation and dashboard | Binance + Yahoo + FRED | `make ingest-data` / `make verify-data` | `data/processed/*.parquet` + local manifests | Portfolio, research, dashboard |
| **Paper prices** | Daily closes for the paper account | Binance + Yahoo (direct) | `make paper-run` / `make paper-check` | `state/portfolio-paper.sqlite` | Paper bot, dashboard |
| **External manual** | ETF flow, positioning, on-chain and sentiment context | Farside, Binance funding/OI, Alternative.me, OBM | `make etf-flows` / `positioning` and checks | `data/external/...` + manifests | ETF analysis, positioning regime, risk context |

## How they relate

- **The bot and the portfolio do not share files.** The bot reads feather
  OHLCV; the portfolio reads Parquet panels. They use Binance data but through
  different pipelines, and a change in one does not silently change the other.
- **The portfolio Parquet is the research backbone.** Prices and macro feed the
  portfolio backtest, DCA, attribution, walk-forward and dashboard.
- **The paper bot has its own direct price route.** It fetches Binance/Yahoo
  directly and writes local SQLite state; it does not consume the research
  Parquet. This keeps the paper track independent and is deliberate, not an
  undocumented bypass. `make paper-check` validates the paper state.
- **ETF flows are an overlay, not an input to the backtest.** `research/etf_flows.py`
  joins the flow CSV to BTC daily prices by date. Flows are used as a filter or
  context, never as a portfolio weight or a cause.
- **Positioning data is a regime filter.** Funding, basis, OI and F&G are joined
  to BTC daily and used to avoid crowded or fragile trades. They are not
  portfolio weights and do not change the systematic backtest.
- **Manual external data is deliberately outside the ETL.** OBM, F&G and funding
  are research inputs. They are not versioned and do not affect the headline
  portfolio result.
- **Paper prices are a separate route; paper state is local.** `state/*.sqlite`
  stores the paper account, history, trades and heartbeat. It is local and
  gitignored, and it is not part of the research Parquet manifests.
  `make paper-check` validates it.

## Dataset catalog

| Dataset | Objective | Source | Path | Refresh | Verification | Versioned |
|---|---|---|---|---|---|---|
| Bot OHLCV | Strategy backtest, dry-run, volume profile | Binance via Freqtrade | `user_data/data/binance/*.feather` | `make download` | — | No |
| Prices | Portfolio returns, risk, allocation | Binance + Yahoo | `data/processed/prices_daily.parquet` | `make ingest-data` | manifest + SHA256 | No |
| Paper closes | Paper account mark-to-market | Binance + Yahoo (direct) | `state/portfolio-paper.sqlite` | `make paper-run` | `make paper-check` | No |
| Macro | Real yield, HY OAS, dollar, Fed balance sheet, CPI, fed funds, 2Y/10Y, breakeven | FRED | `data/processed/macro_daily.parquet` | `make ingest-data` | manifest + SHA256 | No |
| ETF flows | Flow regime and confirmation | Farside (US spot) | `data/external/etf_flows/btc_etf_flows.csv` | Manual, after US close | manifest + SHA256 (when present) | No |
| Funding / basis | Crowding and carry | Binance | `data/external/funding_btcusdt.csv`, `spot_8h_btcusdt.csv`, `perp_8h_btcusdt.csv` | `make positioning-refresh` | manifest + SHA256 | No |
| Open interest | Leverage and crowding | Binance USD-M | `data/external/oi_btcusdt.csv` | `make positioning-refresh` | manifest + SHA256 | No |
| Fear & Greed | Sentiment regime | Alternative.me | `data/external/fear_greed.csv` | `make positioning-refresh` | manifest + SHA256 | No |
| Liquidations | Flush / deleveraging | Manual export | `data/external/liquidations_btcusdt.csv` | Manual | manifest when present | No |
| OBM on-chain | Exploratory on-chain features | External OBM audit | `data/external/obm_capa3/` | Static copy | SHA256SUMS | Partial |

`data/`, `user_data/data/` and `state/` are gitignored. The repository versions
the READMEs, the executable code, the docs and the derived summaries, not the raw
data.

## Flow

```mermaid
flowchart LR
    subgraph BOT["Bot route"]
        B1[Binance] --> FD[Freqtrade download]
        FD --> OH[("feather<br/>user_data/data")]
        OH --> BOTUSE[VT7.5 backtest / dry-run]
        OH --> VP[Volume profile]
    end

    subgraph ETL["Research / portfolio route"]
        B2[Binance] --> E[quantlab.data.ingest]
        Y[Yahoo Finance] --> E
        F[FRED] --> E
        E --> RAW[("raw Parquet")]
        E --> PROC[("processed Parquet")]
        E --> MAN[("manifests")]
        PROC --> BT[Portfolio backtest]
        PROC --> RES[Research: pairs, trio, DCA]
        PROC --> DASH[Dashboard research cards]
    end

    subgraph PAPER["Paper route"]
        B3[Binance] --> PB[Paper portfolio]
        Y2[Yahoo Finance] --> PB
        PB --> DASH
    end

    subgraph EXT["Manual external route"]
        FARS[Farside ETF flows] --> EF[etf_flows.py]
        OBM[OBM CSV] -.-> EXT_RES[External research]
        FG[F&G / funding CSV] -.-> EXT_RES
        EF --> EXT_RES
    end

    PROC --> EF
    EXT_RES --> RISK[Risk / trade context]
```

Solid lines are automated; dashed lines are manual or exploratory.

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
| CPIAUCSL | FRED CSV | monthly | long history | headline CPI |
| CPILFESL | FRED CSV | monthly | long history | core CPI |
| DFF | FRED CSV | daily | long history | effective fed funds |
| DGS2 | FRED CSV | daily | long history | 2Y Treasury |
| DGS10 | FRED CSV | daily | long history | 10Y Treasury |
| T10YIE | FRED CSV | daily | 2003 → today | 10Y breakeven inflation |

Research period: **2018-01-01 → today**. Train ≤2024-12-31; holdout 2025-2026.
DCA uses 2016-12 → 2026-12 (Yahoo BTC-USD, GLD, SPY).

Macro also carries the fundamental block: headline/core CPI, effective fed
funds, 2Y/10Y yields and 10Y breakeven. All FRED series are the **revised**
values, not point-in-time vintages; the macro overlay is regime context, not a
backtest input in the base portfolio.

### ETF flows (manual)

US spot BTC ETF flows are maintained separately from the price/macro ETL:

- **Objective:** measure whether ETF demand confirms or contradicts the BTC
  price move (flow regime, divergence, breadth).
- **Source:** Farside Investors,
  https://farside.co.uk/bitcoin-etf-flow-all-data/ (US spot only).
- **File:** `data/external/etf_flows/btc_etf_flows.csv` (gitignored).
- **Units:** USD millions; negative = net outflow; blanks = not reported.
- **Update:** manual, once per day after the US close. See
  `data/external/etf_flows/README.md`.
- **Analysis:** `make etf-flows` writes `research/out/etf_flows.json`.
- **Manifest:** `data/external/etf_flows/manifest.json` (local, gitignored) with
  source, URL, `fetched_at` (manifest generation after the manual copy), rows,
  range, SHA-256, path, units and funds. It is refreshed by `make etf-flows`.
- **Relation:** `research/etf_flows.py` joins the CSV to BTC daily by date. It
  is a filter/context column, not a portfolio weight and not an input to the
  backtest.
- **Timing:** the flow for day T is published after the close; the analysis
  enters at the close of T+1 to avoid look-ahead.
- **Verification:** `make etf-flows-check` (also run by `make verify-data`)
  checks the manifest checksum, rows, range and schema. If the CSV is absent,
  the check is skipped instead of failing the price/macro verification.

### Positioning (funding, basis, OI, F&G)

- **Objective:** detect crowded or fragile BTC positioning before adding risk.
- **Sources:** Binance USD-M funding, spot/perp 8h klines and open interest;
  Alternative.me Fear & Greed; liquidations are a manual CSV.
- **Files:** `funding_btcusdt.csv`, `spot_8h_btcusdt.csv`,
  `perp_8h_btcusdt.csv`, `oi_btcusdt.csv`, `fear_greed.csv`,
  `liquidations_btcusdt.csv` (optional).
- **Refresh:** `make positioning-refresh` (public APIs, no key); liquidations
  are copied manually from `liquidations_template.csv`.
- **Analysis:** `make positioning` writes `research/out/positioning.json` and
  prints funding, basis, OI, F&G and flags.
- **Manifests:** `data/external/manifests/` (local, gitignored), written by the
  refresh; `make positioning-check` verifies checksums.
- **Relation:** joined to BTC daily as a regime filter. It does not enter the
  portfolio backtest.
- **Timing:** funding is 8h; OI/F&G are daily; Binance OI history is limited to
  about 30 days.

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
│   ├── etf_flows/btc_etf_flows.csv
│   ├── etf_flows/manifest.json
│   ├── funding_btcusdt.csv
│   ├── spot_8h_btcusdt.csv
│   ├── perp_8h_btcusdt.csv
│   ├── oi_btcusdt.csv
│   ├── fear_greed.csv
│   ├── liquidations_btcusdt.csv
│   ├── manifests/
│   └── obm_capa3/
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
does not add up. `make verify-data` also runs the ETF flow and positioning
checks; optional files that are absent are skipped.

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

## Freqtrade route (bot)

The crypto bot uses another path (`user_data/data/binance/*.feather`) and another
command (`make download`). It is independent from the portfolio Parquet: do not
mix feather and Parquet, and do not feed bot OHLCV into the portfolio backtest.
Details in `docs/bot/DATA.md`.

# Data

The repository has **three data routes**. Raw data is local and gitignored; the
READMEs, code, docs and derived summaries are versioned.

| Route | Path | Command | Objective |
|---|---|---|---|
| Bot OHLCV (Freqtrade) | `user_data/data/binance/*.feather` | `make download` | Bot backtest/dry-run and volume profile |
| Research ETL | `raw/`, `processed/`, `catalog/manifests/` | `make ingest-data` / `verify-data` | Multi-asset portfolio, validation and dashboard |
| Manual external | `external/etf_flows/`, `external/obm_capa3/`, `external/*.csv` | `make etf-flows` / `make positioning` | ETF flow, positioning, on-chain and sentiment context |

## Research ETL

- `raw/`: original downloads (Binance, Yahoo, FRED).
- `processed/`: Parquet panels ready for research.
- `catalog/manifests/`: source, date, rows, checksum (local, gitignored).

```bash
make ingest-data
make verify-data
```

## Manual external

- `external/etf_flows/`: Farside US spot BTC ETF flows, manual CSV. See
  [`external/etf_flows/README.md`](external/etf_flows/README.md).
- `external/obm_capa3/`: static on-chain series from the OBM audit.
- `external/*.csv`: fear & greed, funding and other research inputs.

Manual external data does **not** feed the portfolio backtest. ETF flows are
joined to BTC daily by date in `research/etf_flows.py`.

### Positioning

- `funding_btcusdt.csv`, `spot_8h_btcusdt.csv`, `perp_8h_btcusdt.csv`,
  `oi_btcusdt.csv`, `fear_greed.csv`: fetch with `make positioning-refresh`.
- `liquidations_btcusdt.csv`: optional manual CSV; copy
  `liquidations_template.csv` and fill it.
- `manifests/`: local manifests written by the refresh; verify with
  `make positioning-check`.
- `make positioning` writes the regime report; `make verify-data` includes the
  check.

## Bot OHLCV

Freqtrade stores its own feather files in `user_data/data/binance/`. The bot
route is independent from the research Parquet; do not mix them.

Full detail: [`docs/DATA_PIPELINE.md`](../docs/DATA_PIPELINE.md).

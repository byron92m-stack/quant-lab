# BTC ETF flows (manual CSV)

Daily net flows of the US spot Bitcoin ETFs, in **USD millions**. Negative means
net outflow. The raw CSV is local and gitignored; only this README is versioned.

## Source

- **Farside Investors — all daily data:**
  https://farside.co.uk/bitcoin-etf-flow-all-data/
- **Dashboard (recent sessions):** https://farside.co.uk/btc/

Farside aggregates the issuer-reported creations/redemptions. It is a free,
auto-generated table with no official API. US spot ETFs only.

## Update

Once per day, after the US close:

1. Open the all-data page.
2. Copy the table into `data/external/etf_flows/btc_etf_flows.csv`.
3. Keep the header exactly:

```text
date,IBIT,FBTC,BITB,ARKB,BTCO,EZBC,BRRR,HODL,BTCW,MSBT,GBTC,BTC,Total
```

4. Use `YYYY-MM-DD` dates and numbers in USD millions. Use blanks for `-`.
   Do not include the pending day or the `Total` summary row.
5. Run:

```bash
make etf-flows
```

The script writes `research/out/etf_flows.json`, prints the latest metrics and
refreshes `data/external/etf_flows/manifest.json` (local, gitignored).

6. Verify the manifest and checksum:

```bash
make etf-flows-check
```

`make verify-data` also runs this check. If the CSV is absent, the check is
skipped instead of failing the core price/macro verification.

## Schema

| Column | Meaning |
|---|---|
| `date` | US trading day |
| `IBIT` ... `BTC` | Net flow per fund, USD millions |
| `Total` | Sum across funds, USD millions |

`BTC` is the Grayscale Bitcoin Mini Trust ticker, not the BTC price. `GBTC` is
the higher-fee Grayscale trust; its outflows can dominate the total, so the
analysis also reports **ex-GBTC** flows.

## Manifest

`manifest.json` records source, URL, `fetched_at`, rows, start/end, SHA-256,
path, units, fund list and `manual: true`. `fetched_at` is the manifest
generation time after the manual copy, not an exchange timestamp. It is local
and gitignored, like the CSV. The verifier recomputes the checksum and checks
rows/range/schema; it does not check that the data is “correct”, only that it is
the same file the manifest describes.

## Notes

- The flow of day T is published after the US close; the analysis enters at the
  close of T+1 to avoid look-ahead.
- Values can be revised. Cross-check against SoSoValue, CoinGlass or CoinShares
  before drawing strong conclusions.
- Do not commit the raw vendor CSV; keep it local and cite the source.
- This is external data, not part of the price/macro ETL in
  `src/quantlab/data/ingest.py`.

See `docs/research/ETF_FLOWS.md` for the analysis and caveats.

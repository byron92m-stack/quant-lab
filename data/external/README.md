# External data

## Manual positioning data

| Dataset | File | How it is built | Objective |
|---|---|---|---|
| Funding | `funding_btcusdt.csv` | `make positioning-refresh` (Binance) | Crowding / carry |
| Spot / perp 8h | `spot_8h_btcusdt.csv`, `perp_8h_btcusdt.csv` | `make positioning-refresh` (Binance) | Basis |
| Fear & Greed | `fear_greed.csv` | `make positioning-refresh` (Alternative.me) | Sentiment |
| Open interest | `oi_btcusdt.csv` | `make positioning-refresh` (Binance) | Leverage / crowding |
| Liquidations | `liquidations_btcusdt.csv` | Manual from `liquidations_template.csv` | Flush / deleveraging |

Manifests live in `manifests/` (local, gitignored). Each one records source,
URL, rows, range and SHA-256.

```bash
make positioning-refresh   # fetch funding/basis/F&G/OI + manifests
make positioning-check     # verify checksums
make positioning           # regime report
```

`make verify-data` also runs `positioning-check`. Missing optional files are
skipped; present files without a manifest fail until refreshed.

### Liquidations

Copy `liquidations_template.csv` to `liquidations_btcusdt.csv` and fill:

```text
date,long_usd,short_usd
2026-12-08,120.5,45.2
```

Values are USD millions. Public liquidation APIs usually require a key; the
manual export keeps the repo free of vendor credentials. If the file is absent,
the regime report simply omits liquidations.

## OBM on-chain

`obm_capa3/` contains a copy of the 23 daily series from the Open Bitcoin Metrics
(OBM) audit at commit `3efb1e0`.

- Source: external OBM audit (read-only)
- Coverage: 2009-01-03 to 2026-10-08
- Format: daily CSV, OBM schema
- Current use: none; the lab is price/TA
- Planned use: on-chain features in a later phase
- Integrity: `SHA256SUMS` covers the local copy
- `MANIFEST.sha256` and `VALIDATION.md` are kept as audit provenance

To refresh after updating OBM:

```bash
cp "$OBM_CAPA3"/*.csv data/external/obm_capa3/
cd data/external/obm_capa3
sha256sum *.csv VALIDATION.md > SHA256SUMS
sha256sum -c SHA256SUMS
```

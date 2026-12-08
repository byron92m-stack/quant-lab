# External data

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

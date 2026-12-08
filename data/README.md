# Data

Raw and processed data are not versioned.

- `raw/`: original downloads.
- `processed/`: Parquet panels ready for research.
- `catalog/manifests/`: source, date, rows, checksum.
- `external/`: F&G, funding, and other external data (gitignored).

Generate:

```bash
make ingest-data
```

See `docs/DATA_PIPELINE.md`.

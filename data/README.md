# Data

Los datos crudos y procesados no se versionan.

- `raw/`: descargas originales.
- `processed/`: paneles Parquet listos para research.
- `catalog/manifests/`: fuente, fecha, filas, checksum.
- `external/`: F&G, funding y otros datos externos (gitignored).

Generar:

```bash
make ingest-data
```

Ver `docs/DATA_PIPELINE.md`.

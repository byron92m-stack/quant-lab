# Data pipeline — directo, sin OpenBB

Fecha: 2026-12-08. Fuentes directas, sin OpenBB.

## Fuentes

| Activo | Fuente | Frecuencia | Periodo |
|---|---|---|---|
| BTC/USDT | Binance API | 1d | 2017-08 → hoy |
| ETH/USDT | Binance API | 1d | 2017-08 → hoy |
| GLD | Yahoo Finance chart API | 1d | 2004 → hoy |
| SPY | Yahoo Finance | 1d | 1993 → hoy |
| TLT | Yahoo Finance | 1d | 2002 → hoy |
| SHY | Yahoo Finance | 1d | 2002 → hoy |
| DFII10 | FRED CSV | diario | 2003 → hoy |
| BAMLH0A0HYM2 | FRED CSV | diario/semanal | 1996 → hoy |
| DTWEXBGS | FRED CSV | diario | 2006 → hoy |
| WALCL | FRED CSV | semanal | 2002 → hoy |

Periodo de research: **2018-01-01 → hoy**. Train ≤2024-12-31; holdout 2025-2026.

## Almacenamiento

```text
data/
├── raw/
│   ├── binance/*.parquet
│   ├── yahoo/*.parquet
│   └── fred/*.parquet
├── processed/
│   ├── prices_daily.parquet
│   └── macro_daily.parquet
└── catalog/
    └── manifests/*.json
```

- Parquet para columnas y compresión.
- Manifests con fuente, fecha, filas, rango y checksum.
- `data/raw`, `processed` y `catalog` están gitignored.
- No hay DuckDB todavía; se puede añadir después. Parquet + pandas es suficiente para este volumen.

## ETL

```bash
make ingest-data
```

o:

```bash
docker compose run --rm research -m quantlab.data.ingest --source all --start 2018-01-01
```

Fuentes por separado:

```bash
docker compose run --rm research -m quantlab.data.ingest --source binance
docker compose run --rm research -m quantlab.data.ingest --source yahoo
docker compose run --rm research -m quantlab.data.ingest --source fred
```

## Esquema

`prices_daily.parquet`:

```text
date, open, high, low, close, adj_close, volume, asset, source
```

`macro_daily.parquet`:

```text
date, value, series
```

## Caveats

- Yahoo puede cambiar el formato o limitar; validar y cachear.
- `adj_close` de ETFs incluye splits/dividendos; el de Binance es igual a close.
- FRED entrega el dato revisado, no el vintage point-in-time. Para macro crítica
  se necesita ALFRED o una fuente vintage.
- BTC 24/7 vs ETFs con feriados: alinear en el portfolio, no forward-fill para trading.
- Sin OpenBB como dependencia principal; se puede añadir como adapter opcional.

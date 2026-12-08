# Data pipeline — directo, sin OpenBB

Hay **dos tracks de datos**:

- **Research / portfolio:** ETL directo (Binance + Yahoo + FRED) → Parquet + manifests.
- **Bot cripto:** Freqtrade `download-data` → feather (ver `docs/DATA.md`).

Este documento cubre el track de research. No se usa OpenBB como dependencia principal.

## Flujo

```mermaid
flowchart LR
    B[Binance API] --> E[quantlab.data.ingest]
    Y[Yahoo Finance] --> E
    F[FRED CSV] --> E
    E --> RAW[data/raw/*.parquet]
    E --> PROC[data/processed/*.parquet]
    E --> MAN[data/catalog/manifests/*.json]
    RAW --> AUD[auditoría / checksum]
    PROC --> BT[backtest de cartera]
    PROC --> RES[research: pares, trío, DCA]
    PROC --> PB[paper portfolio bot]
```

## Fuentes

| Activo | Fuente | Frecuencia | Periodo | Rol |
|---|---|---|---|---|
| BTCUSDT | Binance API | 1d | 2017-08 → hoy | retorno / cola |
| ETHUSDT | Binance API | 1d | 2017-08 → hoy | research |
| GLD | Yahoo Finance | 1d | 2004 → hoy | diversificador real |
| SPY | Yahoo Finance | 1d | 1993 → hoy | beta equity |
| TLT | Yahoo Finance | 1d | 2002 → hoy | control / comparación |
| SHY | Yahoo Finance | 1d | 2002 → hoy | cash / colchón |
| AAPL | Yahoo Finance | 1d | 1980 → hoy | satélite single-stock |
| DFII10 | FRED CSV | diaria | 2003 → hoy | real yield |
| BAMLH0A0HYM2 | FRED CSV | diaria/semanal | 2023-12 → hoy (serie original 1996; CSV público recortado) | HY OAS |
| DTWEXBGS | FRED CSV | diaria | 2006 → hoy | dólar amplio |
| WALCL | FRED CSV | semanal | 2002 → hoy | balance Fed |

Periodo de research: **2018-01-01 → hoy**. Train ≤2024-12-31; holdout 2025-2026.
DCA usa 2016-12 → 2026-12 (Yahoo BTC-USD, GLD, SPY).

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

- **Parquet** para columnas y compresión.
- **Manifests** en `data/catalog/manifests` con fuente, fecha, filas, rango y checksum.
- `data/raw`, `processed` y `catalog` están gitignored.
- No hay DuckDB; Parquet + pandas es suficiente para este volumen.

Verificación de integridad:

```bash
make verify-data
```

Comprueba que cada archivo referenciado por un manifest siga existiendo y que su
SHA-256 coincida. El ETL también verifica al final de cada corrida y falla si algo
no cuadra.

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

`make ingest-data` es un **full refresh**, no incremental: reescribe el panel desde
el inicio configurado. Es simple y reproducible; para producción se añadiría un
modo incremental con `start = last_date + 1`.

El ETL avisa si un activo o serie empieza después de `RESEARCH_START` (2018-01-01).
Eso ocurre hoy con `BAMLH0A0HYM2` (ver abajo).

## Esquema

`prices_daily.parquet`:

```text
date, open, high, low, close, adj_close, volume, asset, source
```

`macro_daily.parquet`:

```text
date, value, series
```

## Calidad y supuestos

- Fechas normalizadas a día UTC.
- ETFs usan `adj_close` (splits/dividendos); BTC usa `close`.
- Portfolio alinea por **fechas comunes** (inner join); sin forward-fill para trading.
- BTC cotiza 24/7; ETFs tienen feriados y horarios distintos.
- FRED entrega el dato **revisado**, no el vintage point-in-time. Para macro crítica
  haría falta ALFRED o una fuente vintage.
- FRED se descarga con `urllib` por defecto (algunos User-Agent personalizados
  reciben timeout) y con **3 reintentos**; si falla, el ETL lanza error claro.
- **Cobertura de `BAMLH0A0HYM2`:** la descarga pública CSV de FRED solo devuelve
  desde **2023-12-11** (~784 filas), no la historia completa. La pata de HY OAS del
  macro overlay es, por tanto, parcial; el overlay es exploratorio y **no adoptado**.
  El ETL imprime `WARN macro BAMLH0A0HYM2 starts 2023-12-11 after 2018-01-01`.
- Yahoo puede cambiar formato o limitar; el ETL valida y cachea.
- Los datos no se editan a mano.

## Limitaciones

- Sin chequeo automático de gaps/duplicados en todos los archivos locales (hay
  validaciones puntuales y manifests).
- Sin order book ni datos intradía para el portfolio; es una estrategia diaria.
- Sin costos de financiación ni impuestos.
- `BAMLH0A0HYM2` solo cubre desde 2023-12 en la descarga pública; el macro overlay
  no es reproducible con HY OAS completo desde 2018.

## Track Freqtrade

El bot cripto usa otra ruta (`user_data/data/binance/*.feather`) y otro comando
(`make download`). Detalle en `docs/DATA.md`.

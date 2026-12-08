# Datos — track Freqtrade

> **Alcance:** datos OHLCV del bot cripto (Freqtrade). Para el ETL directo de
> research (Binance/Yahoo/FRED → Parquet + manifests), ver `docs/DATA_PIPELINE.md`.

## Fuente

Binance spot vía Freqtrade (`download-data`). Datos públicos; no requieren claves.

## Cobertura local

| Timeframe | Filas | Desde | Hasta | Archivo |
|---|---:|---|---|---|
| 1d | 3.375 | 2017-08-17 | 2026-11-12 | `BTC_USDT-1d.feather` |
| 4h | 20.237 | 2017-08-17 04:00 | 2026-11-13 12:00 | `BTC_USDT-4h.feather` |
| 5m | 301.741 | 2024-01-01 | 2026-11-13 | `BTC_USDT-5m.feather` |

Ruta: `user_data/data/binance/`. Formato feather. El directorio está ignorado por git.

## Actualización

```bash
make download
```

Descarga 1d y 4h desde 2017. El 5m se descargó aparte para probar las estrategias
oficiales de aprendizaje.

## Periodo de backtest

- Binance abrió en julio de 2017; BTC/USDT empieza el **2017-08-17**. No existe
  data de Binance de 2016.
- 1d/4h/1h: desde 2017-08-17. 5m: desde 2024-01-01.
- Harness alineado: 2017-08-17 → 2026-10-08; train hasta 2024-12-31, holdout
  2025-01-01 → 2026-10-08.
- Freqtrade VT7.5: 2017-10-16 → 2026-11-12 (60 velas de warmup sobre 1d).
- DCA activo/pasivo full: 2017-08-17 → 2026-11-12; las pruebas “recientes” de
  grid/DCA usaron 2024-2026.
- Donchian entry-sized: métricas desde 2017-10-16 → 2026-11-12.
- Filtros de régimen: métricas desde 2018-03-05 (warmup SMA200) → 2026-11-12.
- Para empezar en 2016 habría que usar Bitstamp/Bitfinex/Coinbase y empalmar con
  Binance, documentando el cambio de venue. No es Binance puro.

## Datos externos on-chain

`data/external/obm_capa3/` contiene las 23 series diarias de la auditoría OBM:

- Fuente: `<obm>/capa3`, commit `3efb1e0`
- Cobertura: 2009-01-03 → 2026-10-08
- Integridad: `SHA256SUMS`
- Uso actual: `research/onchain.py` calcula CDD/fees/hashrate z30; no se usa en paper
- Uso previsto: NUPL/MVRV Z requieren realized value, que no está en la copia audit-only

## Calidad

- El watchdog revisa `data_through` del bot (<= 3 días) y, como fallback, Binance.
- El 4h tiene 8 gaps > 1.5x (max 32 h); el 1d y el 5m no tienen gaps.
- No hay todavía un chequeo automático de gaps/duplicados en los archivos locales.
- Los datos no se editan a mano.

## Fear & Greed

`data/external/fear_greed.csv` contiene el índice diario Fear & Greed de
alternative.me (2018-02-01 → 2026-11-19). Se usa solo en research
(`research/downside.py`); no entra en paper trading.

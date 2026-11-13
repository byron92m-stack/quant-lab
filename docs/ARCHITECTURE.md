# Arquitectura

## Capas

```text
Binance (OHLCV público)
        │
        ▼
Freqtrade download-data
        │
        ▼
user_data/data/binance
        │
        ├── research/baselines.py
        ├── research/validate.py
        └── strategies/SmaTrendStrategy.py
                    │
                    ▼
            Freqtrade backtesting / dry-run
                    │
                    ▼
            paper trading 3-6 meses
                    │
                    ▼
            live pequeño (solo tras gates)
```

## Separación de responsabilidades

- **Datos**: Freqtrade descarga y almacena OHLCV. No se editan a mano.
- **Research**: `research/` calcula baselines, costos, walk-forward, DSR y PBO.
- **Estrategia**: `user_data/strategies/` implementa la señal que Freqtrade ejecuta.
- **Ejecución**: Freqtrade maneja órdenes, posiciones, stoploss y DB.
- **Riesgo**: reglas documentadas en `risk/`; el harness mide drawdown y exposición.
- **Operación**: `ops/` y `docs/RUNBOOK.md`.

## Frontera con `obm`

`obm` es la auditoría on-chain y la fuente de las 23 series diarias. El laboratorio
no modifica `obm`. La única interfaz es una copia versionada en
`data/external/obm_capa3/`, con hashes en `SHA256SUMS`. El laboratorio actual es
precio/TA; las series on-chain quedan disponibles para una fase posterior.

## Gates

Una estrategia no pasa a paper si no cumple:

- backtest con costos y sin look-ahead;
- walk-forward con ventana out-of-sample;
- DSR y PBO razonables;
- comparación contra HODL y baselines;
- max drawdown dentro del presupuesto.

Una estrategia no pasa a live si no cumple:

- 3-6 meses de paper estable;
- operación y reconciliación probadas;
- claves trade-only, IP allowlist y subcuenta;
- runbook de incidentes probado.

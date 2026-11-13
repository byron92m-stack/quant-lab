# Research

Este directorio contiene los baselines y el harness de validación. No ejecuta
órdenes; solo mide.

## Archivos

| Archivo | Qué hace |
|---|---|
| `common.py` | Carga OHLCV, RSI, exposición, costos y métricas |
| `baselines.py` | HODL, SMA200, MOM90, RSI, Donchian y vol targeting |
| `validate.py` | Familia de 22 configuraciones, costos, walk-forward, DSR, PBO |
| `out/` | Resultados generados (ignorados por git) |

## Datos de entrada

`user_data/data/binance/BTC_USDT-1d.feather`, descargado con `make download`.
El harness usa velas diarias y retornos logarítmicos.

## Costos

- 10 bps por lado por defecto (`--cost-bps`).
- Costo aplicado al turnover: `|Δexposición| × log(1 - costo)`.
- Sin slippage, funding ni impacto de mercado.

## Validación

- Walk-forward anclado con 5 folds.
- DSR (Deflated Sharpe Ratio) con N = 22 configuraciones.
- PBO/CSCV con 8 bloques y 70 combinaciones.
- t-hurdle de multiple testing al 5 %.
- Holdout del último 20 % como `oos_last`.

## Resultados actuales

| Estrategia | Sharpe neto | Max DD | DSR | OOS último | Veredicto |
|---|---:|---:|---:|---:|---|
| SMA50_VT10 | 1.321 | -14.6 % | 0.973 | 0.264 | ok |
| SMA50_VT15 | 1.303 | -21.1 % | 0.969 | 0.245 | ok |
| SMA50_VT20 | 1.286 | -27.3 % | 0.964 | 0.227 | ok |
| DONCH20_VT20 | 0.986 | -28.5 % | 0.797 | -0.764 | weak |

PBO de la familia: 0.000. t-hurdle: 3.05.

## Reproducir

```bash
make download
make baselines
make validate
```

Salidas en `research/out/`:

- `baselines.csv`
- `validation_summary.csv`
- `validation_walkforward.csv`

## Limitaciones

- Un activo, datos diarios, ~3-5 ciclos de mercado.
- La familia de configuraciones se eligió mirando los mismos datos; DSR/PBO mitigan
  el multiple testing, no lo eliminan.
- Sin features on-chain ni fundamentales.
- Sin slippage.
- El paper es la validación out-of-sample real.

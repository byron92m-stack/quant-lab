# Research

Este directorio contiene los baselines y los harnesses de validación. No ejecuta
órdenes; solo mide.

## Archivos

| Archivo | Qué hace |
|---|---|
| `common.py` | Carga OHLCV, RSI, exposición, costos y métricas |
| `baselines.py` | HODL, SMA200, MOM90, RSI, Donchian y vol targeting |
| `validate.py` | Familia de 22 configuraciones con exposición diaria (referencia) |
| `onchain.py` | Features on-chain point-in-time desde `obm` capa3 |
| `validate_entry.py` | Harness alineado: sizing al entrar, train/holdout, on-chain |
| `validate_donchian.py` | Donchian entry-sized vs SMA50, 2017-10-16 → 2026 |
| `validate_regime.py` | Filtros SMA200/ADX sobre SMA50_VT7.5 |
| `dca.py` | Benchmark de DCA pasivo vs lump sum |
| `out/` | Resultados generados (ignorados por git) |

## Datos de entrada

- `user_data/data/binance/BTC_USDT-1d.feather` (precio).
- `data/external/obm_capa3/*.csv` (on-chain, 2009-2026-10-08).

El harness alineado usa velas diarias y retornos logarítmicos. La data de Binance
empieza el 2017-08-17; no hay 2016 de Binance. El holdout on-chain termina el
2026-10-08 por cobertura de `obm_capa3`.

## Costos

- 10 bps por lado por defecto (`--cost-bps`).
- En `validate.py`: costo sobre turnover diario.
- En `validate_entry.py`: costo al entrar y al salir, sin rebalanceo diario.
- Sin slippage, funding ni impacto de mercado.

## Validación

`validate.py` (referencia, exposición diaria):

- Walk-forward anclado con 5 folds.
- DSR con N = 22 configuraciones.
- PBO/CSCV con 8 bloques.
- `oos_last` es el último 20 % de la misma muestra; **no es un holdout real**.

`validate_entry.py` (alineado con la estrategia):

- Sizing de volatilidad solo al entrar; se mantiene la posición hasta la salida.
- Train: 2017-08-17 → 2024-12-31.
- Holdout: 2025-01-01 → 2026-10-08.
- Selección solo con train; el holdout se reporta, no se usa para elegir.
- DSR con 27 trials (22 previos + 5 nuevos) y PBO de la familia de 5.

## Resultados alineados

| Variante | Train Sharpe | Train max DD | Holdout Sharpe | Holdout ann_log | Holdout max DD |
|---|---:|---:|---:|---:|---:|
| SMA50_VT10 | 1.207 | -20.1 % | 0.507 | 0.045 | -9.7 % |
| + CDD filter | 1.215 | -20.0 % | 0.529 | 0.047 | -9.4 % |
| + Fees filter | 1.205 | -19.9 % | 0.507 | 0.045 | -9.7 % |
| + CDD size | 1.190 | -18.5 % | 0.424 | 0.036 | -9.9 % |
| + Hashrate filter | 1.198 | -20.2 % | 0.593 | 0.052 | -8.2 % |

PBO de la familia on-chain: **0.900**. No hay mejora material; no se promueve.

## Variantes vol target entry-sized

`validate_entry.py --family voltarget`:

| Variante | Train Sharpe | Train max DD | Holdout Sharpe | Holdout max DD | Veredicto |
|---|---:|---:|---:|---:|---|
| SMA50_VT10 | 1.207 | -20.1 % | 0.507 | -9.7 % | ok, en el borde |
| SMA50_VT7.5 | 1.185 | -15.7 % | 0.513 | -7.4 % | ok |
| SMA50_VT5 | 1.154 | -11.2 % | 0.518 | -5.0 % | weak (t 3.135 < 3.144) |

PBO de la familia: **0.371**. `VT7.5` es el mejor compromiso: entra en el presupuesto
15-20 % y mantiene el holdout Sharpe. `VT5` es demasiado conservador (no pasa el
t-hurdle). `VT10` está en el borde. El paper usa VT7.5 desde 2026-11-13.

## Resultados de referencia (`validate.py`)

| Estrategia | Sharpe neto | Max DD | DSR | OOS último | Veredicto |
|---|---:|---:|---:|---:|---|
| SMA50_VT10 | 1.321 | -14.6 % | 0.973 | 0.264 | ok |
| SMA50_VT15 | 1.303 | -21.1 % | 0.969 | 0.245 | ok |
| SMA50_VT20 | 1.286 | -27.3 % | 0.964 | 0.227 | ok |
| DONCH20_VT20 | 0.986 | -28.5 % | 0.797 | -0.764 | weak |

Estos resultados son de la variante con exposición diaria, **no** de la estrategia
implementada en paper. El harness alineado muestra más drawdown (-20.1 % train).

## Regime filters

`validate_regime.py` prueba SMA50_VT7.5 con filtros SMA200 y ADX25 desde 2018-03-05.
Los filtros bajan el drawdown pero empeoran el holdout; PBO 1.000. No se promueve
ninguno. Detalle en `docs/REGIME_TEST.md`.

## Donchian entry-sized

`validate_donchian.py` compara Donchian 20 + VT7.5/10 contra SMA50_VT7.5, con
métricas desde 2017-10-16 hasta 2026-11-12. Donchian pierde en holdout; el control
SMA50 sigue mejor. Detalle en `docs/DONCHIAN_TEST.md`.

## DCA benchmark

`dca.py` compara lump sum, DCA semanal/mensual y variantes con SMA200. En 2017-2026
lump sum gana (ROI 1.566 % vs 370 %), pero DCA reduce el max drawdown (-68 % vs
-83 %). Es acumulación, no alpha. Detalle en `docs/DCA_TEST.md`.

## On-chain

`onchain.py` calcula, desde `obm_capa3`:

- `cdd_z30`: z-score 30d de CDD.
- `fees_z30`: z-score 30d de fees.
- `hashrate_z30`: z-score 30d de hashrate.

Todas usan el valor del día anterior (`shift(1)`). NUPL y MVRV Z necesitan realized
value, que no está en la copia audit-only. Los filtros/sizing probados no mejoraron
de forma robusta; PBO 0.900.

## Reproducir

```bash
make download
make baselines
make validate
make validate-entry
make validate-entry-vol
make validate-donchian
make validate-regime
make dca
```

Salidas en `research/out/`:

- `baselines.csv`
- `validation_summary.csv`
- `validation_walkforward.csv`
- `validation_entry_summary.csv`
- `validation_entry_walkforward.csv`
- `validation_entry_vol_summary.csv`
- `validation_entry_vol_walkforward.csv`
- `validation_donchian_summary.csv`
- `validation_donchian_walkforward.csv`
- `validation_regime_summary.csv`
- `validation_regime_walkforward.csv`
- `onchain_features.csv`
- `dca_summary.csv`

## Limitaciones

- Un activo, datos diarios, ~3-5 ciclos de mercado.
- El holdout 2025-2026 ya era conocido por estudios previos; no es un holdout virgen.
- La familia on-chain tiene PBO 0.900; el “ok” por DSR/t-stat no basta.
- Sin features on-chain promovidas; las probadas no mejoraron.
- Sin slippage.
- El paper es la validación out-of-sample real.

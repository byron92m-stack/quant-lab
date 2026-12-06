# Estrategia

## SmaVolTargetStrategy (activa en paper)

Archivo: `user_data/strategies/SmaVolTargetStrategy.py`
Config: `config/freqtrade-paper-sma50-vol.json`

| Parámetro | Valor |
|---|---|
| Mercado | BTC/USDT spot |
| Timeframe | 1d |
| Dirección | long/flat |
| Posiciones | 1 |
| Apalancamiento | 1x |
| Entrada | cierre > SMA50 |
| Salida | cierre < SMA50 |
| Sizing | vol targeting 7.5 % anual al entrar; sin rebalanceo diario |
| Volatilidad | std 30d de log-returns × √365 |
| Cap de exposición | 1.0 |
| Stoploss | -50 % (catastrófico) |
| ROI mínimo | desactivado (1000 %) |
| Órdenes | market |

## Backtest Freqtrade (paper actual, VT7.5)

Periodo 2017-10-16 → 2026-11-12, con protecciones:

- 89 trades
- +300.80 %
- Sharpe diario de wallet 1.21
- max underwater de wallet 15.27 %
- drawdown absoluto 12.94 %
- win rate 23.6 %

VT10 histórico: +477.68 %, Sharpe 1.24, 18.38 % underwater. Se cambió a VT7.5
el 2026-11-13 para respetar el presupuesto 15-20 %. Sin slippage. Paper, no live.

## Harness alineado (entry-sized)

Train 2017-08-17 → 2024-12-31. Holdout 2025-01-01 → 2026-10-08 (cobertura on-chain).
Selección solo con train; holdout no usado para elegir. 10 bps/lado.

| Variante | Train Sharpe | Train max DD | Holdout Sharpe | Holdout ann_log | Holdout max DD |
|---|---:|---:|---:|---:|---:|
| SMA50_VT10 | 1.207 | -20.1 % | 0.507 | 0.045 | -9.7 % |
| + CDD filter | 1.215 | -20.0 % | 0.529 | 0.047 | -9.4 % |
| + Fees filter | 1.205 | -19.9 % | 0.507 | 0.045 | -9.7 % |
| + CDD size | 1.190 | -18.5 % | 0.424 | 0.036 | -9.9 % |
| + Hashrate filter | 1.198 | -20.2 % | 0.593 | 0.052 | -8.2 % |

- PBO de la familia: **0.900**. No hay mejora material con on-chain; no se promueve.
- El train max DD del baseline es **-20.1 %**, justo por encima del presupuesto 15-20 %.
- El harness diario-rebalanceado anterior (`SMA50_VT10` 1.321, DD 14.6 %) es una
  variante distinta; no es la estrategia implementada. Se conserva como referencia.

### Variantes de vol target entry-sized

| Variante | Train Sharpe | Train max DD | Holdout Sharpe | Holdout max DD | Veredicto |
|---|---:|---:|---:|---:|---|
| SMA50_VT10 | 1.207 | -20.1 % | 0.507 | -9.7 % | ok, en el borde |
| SMA50_VT7.5 | 1.185 | -15.7 % | 0.513 | -7.4 % | ok |
| SMA50_VT5 | 1.154 | -11.2 % | 0.518 | -5.0 % | weak (t 3.135 < 3.144) |

PBO de la familia: 0.371. `VT7.5` es el mejor compromiso riesgo/retorno: entra en
15-20 % de drawdown y mantiene el holdout Sharpe. `VT5` es demasiado conservador.
El paper usa VT7.5 desde 2026-11-13.

## On-chain features

Fuente: `data/external/obm_capa3/` (auditoría `obm` commit `3efb1e0`), 2009-2026-10-08.

- `cdd_z30`: z-score 30d de Coin Days Destroyed.
- `fees_z30`: z-score 30d de fees.
- `hashrate_z30`: z-score 30d de hashrate estimado.
- Todas usan el valor del día anterior (`shift(1)`) para evitar look-ahead.
- NUPL y MVRV Z requieren realized value, que no está en la copia audit-only; no se usaron.

Resultado: filtros/sizing probados en 1d, sin mejora material y con PBO 0.900.
No se añaden al paper.

## Protecciones

Definidas en la estrategia:

- `DailyLossGuard`: bloquea entradas hasta el siguiente día UTC si la pérdida realizada
  del día supera el 3 % del balance inicial.
- `MaxDrawdown`: bloquea entradas 30 días si el drawdown de equity supera el 20 % en
  365 días.
- `StoplossGuard`: bloquea entradas 30 días tras 3 stoplosses en 365 días.

Bloquean entradas; no liquidan posiciones abiertas. El kill switch externo del watchdog
intenta flatten vía API local y detiene el contenedor si se superan los límites duros.

## SmaTrendStrategy (baseline)

Archivo: `user_data/strategies/SmaTrendStrategy.py`

Cruce SMA50/200. Backtest 2018-2026: 10 trades, +213.47 %, max underwater 65.87 %,
Sharpe 0.52. Se conserva solo como comparación (`make backtest-trend`).

## Limitaciones

- Un solo activo y long-only.
- Sin slippage ni impacto de mercado.
- Estrategia elegida de una familia previa de 22 configuraciones; el harness alineado
  usa 5 variantes y DSR con 27 trials. El PBO de la familia on-chain es 0.900.
- Sin features on-chain promovidas; las probadas no mejoraron.
- Donchian entry-sized: holdout negativo; no promovido (`docs/DONCHIAN_TEST.md`).
- Filtros SMA200/ADX: bajan DD pero empeoran holdout; PBO 1.000 (`docs/REGIME_TEST.md`).
- EMA/RSI (dirección + momento): holdout negativo en las 4 variantes; PBO 0.786 (`docs/EMA_RSI_TEST.md`).
- Sin ML.

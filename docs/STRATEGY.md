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
| Sizing | vol targeting 10 % anual |
| Volatilidad | std 30d de log-returns × √365 |
| Cap de exposición | 1.0 |
| Stoploss | -50 % (catastrófico) |
| ROI mínimo | desactivado (1000 %) |
| Órdenes | market |

### Backtest Freqtrade

Periodo 2017-10-16 → 2026-11-12:

- 89 trades
- +477.68 %
- Sharpe 1.24
- max underwater de wallet 18.38 %
- drawdown absoluto 15.71 %
- win rate 23.6 %

La variante con target 20 % daba +1819 % pero 31.10 % underwater; se descartó por
superar el presupuesto de riesgo. La variante con target 10 % es la que queda.

Sin slippage configurado. El siguiente paso es paper, no live.

## Protecciones

Definidas en la estrategia:

- `DailyLossGuard`: bloquea entradas hasta el siguiente día UTC si la pérdida realizada
  del día supera el 3 % del balance inicial.
- `MaxDrawdown`: bloquea entradas 30 días si el drawdown de equity supera el 20 % en
  365 días.
- `StoplossGuard`: bloquea entradas 30 días tras 3 stoplosses en 365 días.

Bloquean entradas; no liquidan posiciones abiertas.

## SmaTrendStrategy (baseline)

Archivo: `user_data/strategies/SmaTrendStrategy.py`

Cruce SMA50/200. Backtest 2018-2026: 10 trades, +213.47 %, max underwater 65.87 %,
Sharpe 0.52. Se conserva solo como comparación (`make backtest-trend`).

## Limitaciones

- Un solo activo y long-only.
- Sin slippage ni impacto de mercado.
- Estrategia elegida de una familia de 22 configuraciones; el DSR/PBO lo penaliza,
  pero el paper es la validación que falta.
- Sin features on-chain todavía.
- Sin ML.

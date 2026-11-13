# Riesgo

Reglas iniciales del laboratorio:

- Una sola posición en BTC/USDT.
- Spot, sin apalancamiento, long/flat.
- Stoploss catastrófico en la estrategia; la salida principal es la señal.
- Sizing por volatilidad implementado en `SmaVolTargetStrategy`: target 10 % anual,
  cap 1x, sin apalancamiento.
- Max drawdown tolerado: 15-20 %.
- Sin live hasta completar 3-6 meses de paper y el checklist de `docs/RUNBOOK.md`.

## Protecciones activas

Están definidas en `SmaVolTargetStrategy` y se cargan al arrancar:

- `DailyLossGuard`: bloquea nuevas entradas hasta el siguiente día UTC si la pérdida
  realizada del día supera el 3 % del balance inicial.
- `MaxDrawdown`: bloquea nuevas entradas durante 30 días si el drawdown de equity
  supera el 20 % en una ventana de 365 días.
- `StoplossGuard`: bloquea nuevas entradas durante 30 días tras 3 stoplosses en 365 días.

Las protecciones bloquean entradas; **no liquidan posiciones abiertas**. El stoploss
de la estrategia es el backstop. En el backtest 2017-2026 no se activaron, así que no
cambian las métricas.

Pendiente para live:

- watchdog externo que detenga el bot y cierre posiciones;
- reconciliación automática de posiciones;
- alertas por Telegram.

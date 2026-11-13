# Riesgo

Reglas iniciales del laboratorio:

- Una sola posición en BTC/USDT.
- Spot, sin apalancamiento, long/flat.
- Stoploss catastrófico en la estrategia; la salida principal es la señal.
- Sizing por volatilidad implementado en `SmaVolTargetStrategy`: target 20 % anual,
  cap 1x, sin apalancamiento.
- Max drawdown tolerado: 15-20 %.
- Kill switch: detener el bot si el drawdown supera el límite o si la señal/datos
  están vencidos.
- Sin live hasta completar 3-6 meses de paper y el checklist de `docs/RUNBOOK.md`.

Pendiente para la siguiente iteración:

- límite de pérdida diaria;
- kill switch automático;
- reconciliación automática de posiciones;
- alertas por Telegram.

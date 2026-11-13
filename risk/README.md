# Riesgo

Reglas iniciales del laboratorio:

- Una sola posición en BTC/USDT.
- Spot, sin apalancamiento, long/flat.
- Stoploss catastrófico en la estrategia; la salida principal es la señal.
- Exposición máxima: 100 % del wallet en paper; el sizing por volatilidad se evalúa
  en `research/validate.py` antes de pasarlo a la estrategia.
- Max drawdown tolerado: 15-20 %.
- Kill switch: detener el bot si el drawdown supera el límite o si la señal/datos
  están vencidos.
- Sin live hasta completar 3-6 meses de paper y el checklist de `docs/RUNBOOK.md`.

Pendiente para la siguiente iteración:

- vol targeting dentro de `custom_stake_amount`;
- límite de pérdida diaria;
- reconciliación automática de posiciones;
- alertas por Telegram.

# Riesgo

Reglas iniciales del laboratorio:

- Una sola posición en BTC/USDT.
- Spot, sin apalancamiento, long/flat.
- Stoploss catastrófico en la estrategia; la salida principal es la señal.
- Sizing por volatilidad implementado en `SmaVolTargetStrategy`: target 7.5 % anual
  al entrar, cap 1x, sin rebalanceo diario.
- Max drawdown tolerado: 15-20 %. Paper VT7.5: train -15.7 %, holdout -7.4 %,
  Freqtrade wallet 15.27 %. VT10 histórico: 18.38 % wallet.
- Sin live hasta completar 3-6 meses de paper y el checklist de `docs/RUNBOOK.md`.

## Protecciones activas

Están definidas en `SmaVolTargetStrategy` y se cargan al arrancar:

- `DailyLossGuard`: bloquea nuevas entradas hasta el siguiente día UTC si la pérdida
  realizada del día supera el 3 % del balance inicial.
- `MaxDrawdown`: bloquea nuevas entradas durante 30 días si el drawdown de equity
  supera el 20 % en una ventana de 365 días.
- `StoplossGuard`: bloquea nuevas entradas durante 30 días tras 3 stoplosses en 365 días.

Las protecciones bloquean entradas; **no liquidan posiciones abiertas**. En el backtest
2017-2026 no se activaron, así que no cambian las métricas.

## Watchdog y kill switch duro

`ops/watchdog.py` corre cada 5 minutos vía systemd y revisa:

- contenedor `quant-freqtrade` activo;
- heartbeat reciente (< 5 min) y estado `RUNNING`;
- `data_through` del bot (antigüedad <= 3 días);
- API local de Freqtrade accesible con auth (para flatten);
- equity, drawdown y pérdida realizada diaria desde la DB;
- errores en la última hora.

Si el proceso está colgado, el contenedor está caído o no hay heartbeat, reinicia
(máximo una vez cada 30 minutos, con gracia de 5 minutos desde el arranque).

Kill switch duro: si `data_through` supera 3 días, la pérdida realizada diaria supera
3 % o el drawdown supera 20 %, escribe `state/killed`, intenta flatten vía API local
(`POST /forceexit`, timeout 45 s), detiene el contenedor y **no** lo reinicia. Si el
flatten falla, igual detiene y alerta. Para reanudar:

```bash
make resume
```

Pendiente para live:

- probar el flatten con una posición real en paper;
- reconciliación automática de posiciones;
- probar Telegram/webhook con credenciales reales.

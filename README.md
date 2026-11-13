# Quant BTC Lab

Laboratorio local de trading sistemático para BTC/USDT, construido sobre Freqtrade.
Alcance inicial: spot, 1d, long/flat, una posición, sin apalancamiento.

## Estructura

| Ruta | Contenido |
|---|---|
| `config/` | Configuración de Freqtrade (paper/live) |
| `user_data/strategies/` | Estrategias de Freqtrade |
| `user_data/data/` | OHLCV descargado por Freqtrade |
| `research/` | Baselines y harness de validación |
| `data/external/obm_capa3/` | Series on-chain de la auditoría `obm` (solo lectura) |
| `risk/` | Reglas y documentación de riesgo |
| `ops/` | Servicio systemd y operación |
| `docs/` | Arquitectura y runbook |

## Requisitos

- Docker y Docker Compose.
- La imagen de Freqtrade está fijada por digest en `docker-compose.yml`.
- No se necesitan claves para paper trading: los datos son públicos y Freqtrade corre en `dry_run`.

## Arranque rápido

```bash
make download
make backtest
make baselines
make validate
make up
make logs
```

Equivalente sin `make`:

```bash
docker compose run --rm freqtrade download-data --exchange binance --pairs BTC/USDT --timeframes 1d 4h --timerange 20170101-
docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-paper.json --strategy SmaTrendStrategy --timerange 20170817-
docker compose run --rm research /freqtrade/research/baselines.py
docker compose run --rm research /freqtrade/research/validate.py
docker compose up -d
docker compose logs -f freqtrade
```

## Estrategia inicial

`SmaTrendStrategy`: long cuando la SMA50 está por encima de la SMA200 y el precio
está por encima de la SMA200; salida cuando la SMA50 cruza por debajo de la SMA200.
Es una estrategia de tendencia simple, no una estrategia validada. El harness decide
si merece pasar a paper.

## Estado actual

- Backtest de `SmaTrendStrategy` (2018-03-05 a 2026-11-12): 10 trades, +213.47 %,
  max drawdown de wallet 65.87 %, Sharpe 0.52.
- Baselines 2017-2026: `DONCH20` Sharpe 0.773, `VOLTGT20` 0.674, `MOM90` 0.502,
  `SMA200` 0.496, `HODL` 0.453.
- Harness: `SMA50` es el mejor candidato (Sharpe neto 1.049, DSR 0.946, PBO 0.200),
  pero queda en "weak"; ningún candidato alcanza "ok".
- Conclusión: **paper trading solamente**. No hay evidencia suficiente para live.
  El siguiente paso es mejorar el risk overlay (vol targeting, max drawdown) y
  volver a validar.

## Estrategias oficiales de aprendizaje

En `user_data/strategies/learning/` están `Strategy001` a `Strategy005` del
repositorio oficial de Freqtrade. Backtest 5m 2024-2026: todas pierden
(-23 % a -68 %) con drawdowns de 34-74 %. No se usan en paper/live; se conservan
como material de estudio. `make official` las reproduce. No se instala DeepAlpha
ni FreqAI en esta fase.

## Datos externos

`data/external/obm_capa3/` contiene las 23 series diarias de la auditoría OBM,
copiadas desde `<obm>/capa3` en el commit `3efb1e0`. No se usan todavía.
La carpeta queda preparada para incorporar señales on-chain más adelante.

## Paper y live

- Paper: `dry_run: true`, SQLite `tradesv3.dryrun.sqlite`, sin claves.
- Live: solo después de los gates de validación y paper; claves trade-only, sin retiro,
  IP allowlist, subcuenta y 2FA. Ver `docs/RUNBOOK.md`.

## Aviso

Este repositorio es un laboratorio de investigación. No es asesoría financiera.
No se pasa a dinero real sin backtest honesto, walk-forward, costos y paper trading.

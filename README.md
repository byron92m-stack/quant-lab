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

## Documentación

| Documento | Contenido |
|---|---|
| `docs/ARCHITECTURE.md` | Capas y frontera con `obm` |
| `docs/STRATEGY.md` | Estrategia activa, baseline, protecciones y limitaciones |
| `research/README.md` | Baselines, costos, walk-forward, DSR/PBO |
| `docs/DATA.md` | Fuentes, cobertura y datos externos |
| `docs/DECISIONS.md` | Decisiones y su razón |
| `docs/ROADMAP.md` | Alertas, dashboard, Hermes y operación pendiente |
| `docs/RUNBOOK.md` | Operación, watchdog, systemd y checklist |
| `risk/README.md` | Reglas de riesgo y protecciones |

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
docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-paper-sma50-vol.json --strategy SmaVolTargetStrategy --timerange 20170817-
docker compose run --rm research /freqtrade/research/baselines.py
docker compose run --rm research /freqtrade/research/validate.py
docker compose up -d
docker compose logs -f freqtrade
```

## Estrategias

- `SmaVolTargetStrategy` (activa en paper): long cuando el cierre está sobre la SMA50;
  sizing por volatilidad (target 10 % anual, cap 1x). Es la combinación `SMA50 + VT10`.
- `SmaTrendStrategy` (baseline): cruce SMA50/200. Se conserva para comparar con
  `make backtest-trend`.

## Estado actual

- Harness: `SMA50_VT10` pasa los gates: Sharpe neto 1.321, DSR 0.973, PBO 0.000,
  max drawdown 14.6 %, t 4.02 > 3.05, OOS último 0.264. `SMA50_VT15` y `SMA50_VT20`
  también pasan, pero con más drawdown. `DONCH20_VT20` queda en weak.
- Freqtrade backtest de `SmaVolTargetStrategy` (2017-10-16 a 2026-11-12): 89 trades,
  +477.68 %, Sharpe 1.24, max underwater de wallet 18.38 %, drawdown absoluto 15.71 %,
  win rate 23.6 %. La variante VT20 daba +1819 % pero 31.10 % underwater; VT10 es la
  que respeta el presupuesto de riesgo.
- Baselines 2017-2026: `DONCH20` Sharpe 0.773, `VOLTGT20` 0.674, `MOM90` 0.502,
  `SMA200` 0.496, `HODL` 0.453.
- Protecciones activas: `DailyLossGuard` (3 % diario), `MaxDrawdown` (20 %, 30 días)
  y `StoplossGuard` (3 stops, 30 días). No se activaron en el backtest 2017-2026.
- Conclusión: **paper trading solamente**. El candidato es prometedor, pero no hay
  evidencia suficiente para live. Siguiente paso: 3-6 meses de paper y revisión de
  drawdown/operación.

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

- Paper: `dry_run: true`, SQLite `tradesv3.sma50vol.dryrun.sqlite`, sin claves.
- Watchdog externo: `ops/watchdog.py`, timer systemd cada 5 minutos; estado en
  `state/watchdog.json`. Revisa heartbeat, estado del contenedor y frescura de datos.
- Live: solo después de los gates de validación y paper; claves trade-only, sin retiro,
  IP allowlist, subcuenta y 2FA. Ver `docs/RUNBOOK.md`.

## Aviso

Este repositorio es un laboratorio de investigación. No es asesoría financiera.
No se pasa a dinero real sin backtest honesto, walk-forward, costos y paper trading.

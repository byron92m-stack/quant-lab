# Quant BTC Lab

[![CI](https://github.com/byron92m-stack/quant-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/byron92m-stack/quant-lab/actions/workflows/ci.yml)
[![Dashboard](https://img.shields.io/badge/dashboard-live-76b900)](https://byron92m-stack.github.io/quant-lab/)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Demo only](https://img.shields.io/badge/trading-demo--only-76b900)

Laboratorio de investigación sistemática para BTC/USDT, construido sobre Freqtrade.
Alcance: spot, 1d, long/flat, una posición, sin apalancamiento. El objetivo no es
“un bot que gana”, sino **construir, validar y descartar estrategias sin autoengaño**.

## Dashboard

[![Dashboard del paper portfolio](docs/img/dashboard_preview.png)](docs/dashboard.html)

HTML autocontenido generado desde el paper bot: equity, drawdown, asignación,
retornos mensuales, trades y validación.

**Live:** https://byron92m-stack.github.io/quant-lab/ · fuente:
[`docs/dashboard.html`](docs/dashboard.html) · captura completa:
[`docs/img/dashboard.png`](docs/img/dashboard.png).

Publicado con **GitHub Pages** desde `main` / `/docs`.

## Cómo leer este repo (2 minutos)

**Vista rápida:** [dashboard](docs/dashboard.html) · [resumen ejecutivo](docs/EXECUTIVE_SUMMARY.md) · [resultados](docs/PORTFOLIO_RESULTS.md) · [malla 5 %](docs/ALLOCATION_GRID.md).

1. **[docs/EXECUTIVE_SUMMARY.md](docs/EXECUTIVE_SUMMARY.md)** — problema, qué construí,
   resultado y límites en una página.
2. **[docs/PORTFOLIO_RESULTS.md](docs/PORTFOLIO_RESULTS.md)** — resultados con gráficos,
   DCA y validación.
3. **[docs/METHODOLOGY.md](docs/METHODOLOGY.md)** — método, métricas y protocolo de
   validación.
4. **[docs/TRIO_VALIDATION.md](docs/TRIO_VALIDATION.md)** — walk-forward, bootstrap
   y sensibilidad.
5. **[docs/PAPER_PORTFOLIO.md](docs/PAPER_PORTFOLIO.md)** — el bot paper que ejecuta
   la cartera día a día (SQLite, heartbeat, systemd).
6. **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** y
   **[docs/DATA_PIPELINE.md](docs/DATA_PIPELINE.md)** — arquitectura y ETL.
7. **[docs/SELECTION_BIAS.md](docs/SELECTION_BIAS.md)** — por qué 20/50/30 no es el
   ganador OOS (PBO, rank, atribución).
8. **[docs/ALLOCATION_GRID.md](docs/ALLOCATION_GRID.md)** — malla completa 5 % de
   BTC/GLD/SPY con heatmaps y holdout.
9. **[docs/CASE_STUDY.md](docs/CASE_STUDY.md)**, **[docs/STRATEGY.md](docs/STRATEGY.md)**
   y **[docs/RUNBOOK.md](docs/RUNBOOK.md)** — track del bot cripto y operación.

### Resultado destacado

**20 % BTC / 50 % GLD / 30 % SPY**, rebalanceo mensual: **17,0 % CAGR, Sharpe 0,93,
max DD -29,8 %** (2018-2026, **in-sample**). Pero:

- **~4,2 pp del CAGR son prima de rebalanceo** (buy & hold: 12,9 %). No es alpha.
- **OOS 2025-26:** el trío hace 8,3 % / Sharpe 0,51; **SPY 12,5 % / 0,76**.
- **PBO ≈ 0,50-0,60** y el trío queda **81º/231** por Sharpe OOS.
- Base robusta: **5/50/45** (14,4 % / 1,02, holdout 0,89) o **10/50/40**
  (15,4 % / 1,02, holdout 0,76). 20/50/30 solo si el objetivo es máximo CAGR
  in-sample con DD -30 %.

En DCA a 10 años: 12.100 → 34.003 USD, XIRR 19,7 %, DD de cuenta -24,4 % (backfill).
Todo demo, sin live ni claves. Detalle: [`docs/SELECTION_BIAS.md`](docs/SELECTION_BIAS.md).

## Objetivo

Construir un **laboratorio quant reproducible para BTC** que permita:

- formular hipótesis de trading medibles;
- validarlas fuera de muestra después de costos;
- descartar las que no tienen edge;
- mantener en paper las que sobrevivan;
- operar con controles de riesgo y trazabilidad.

No es un producto de ejecución ni una fuente de ingresos. Es una infraestructura
de investigación y validación.

## Non-goals

- No es una terminal Bloomberg ni un producto multi-activo.
- No es un bot para “recuperar” pérdidas ni para hacer trading discrecional.
- No es HFT, market making ni arbitraje de latencia.
- No es una plataforma de ML direccional.
- No es live con dinero real hasta completar los gates de validación y paper.
- No promete rentabilidad ni un edge que no esté demostrado fuera de muestra.

## Criterio de éxito

- Research reproducible con `make` y datos públicos.
- Estrategias descartadas con evidencia, no con opiniones.
- VT7.5 en paper durante 3–6 meses sin cambios discrecionales.
- Drawdown dentro del presupuesto (≤20 %).
- Watchdog, flatten, backups y reconciliación probados.
- Ningún pase a live sin holdout positivo, paper estable y revisión de riesgo.

## Qué demuestra

- Datos, backtesting y paper trading reproducibles con Docker/Freqtrade.
- Validación honesta: train/holdout, costos, walk-forward, bootstrap y PBO.
- Simulación: Monte Carlo, bootstrap de trades, ruina/apalancamiento, regímenes.
- Research de niveles: volume profile, swings, ATR, confluencia.
- Operación: watchdog, flatten vía API, alertas, systemd.
- Paper portfolio bot multi-activo: 20/50/30 con SQLite, heartbeat y systemd.
- Resultados negativos documentados: grid, DCA, Donchian, filtros, EMA/RSI, softmax.

## Arquitectura

```mermaid
flowchart LR
    B[Binance / datos públicos] --> F[Freqtrade]
    F --> P[Paper trading]
    F --> R[Research / validación]
    R --> M[Monte Carlo / bootstrap]
    P --> W[Watchdog]
    W --> A[Alertas / flatten]
    R --> D[docs / resultados]
```

## Resultados principales

| Línea | Resultado |
|---|---|
| Cartera 20/50/30 | Full +17,0 % CAGR, Sharpe 0,93, DD -29,8 %; DCA 12.100→34.003, XIRR 19,7 % (`docs/PORTFOLIO_RESULTS.md`) |
| VT7.5 paper | Full +15,1 % CAGR, DD -15,7 %; stress 2018/2020/2022 con DD ≤15,7 % |
| Trade bootstrap | Histórico +300,8 %/DD -8,1 %; DD p5 -24,8 %, racha p95 21 |
| Ruina/apalancamiento | BTC 2x: 20 % ruina a 1 año; VT7.5 10x: DD>50 % en 74 % |
| Funding carry | 6,93 % anualizado neto a 3x, DD -1,55 %; no es Freqtrade |
| Dirección/softmax | Sin skill fuera de muestra; no se usa |

## Resultados negativos

Grid 1h/4h, DCA activo, Donchian, filtros SMA200/ADX, EMA/RSI y softmax
direccional fallaron en holdout. Se conservan como documentación; no se promueven
ni se usan en paper.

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
| `docs/EXECUTIVE_SUMMARY.md` | **Resumen ejecutivo para empleadores** |
| `docs/PORTFOLIO_RESULTS.md` | **Resultado principal en una página (con gráficos)** |
| `docs/METHODOLOGY.md` | **Método, métricas y validación** |
| `docs/SELECTION_BIAS.md` | **PBO, rank OOS y sesgo de selección** |
| `docs/ALLOCATION_GRID.md` | **Malla 5 % BTC/GLD/SPY + heatmaps** |
| `docs/PAPER_PORTFOLIO.md` | **Bot paper de cartera 20/50/30** |
| `docs/dashboard.html` | Dashboard HTML autocontenido |
| `docs/ARCHITECTURE.md` | Dos tracks y flujo de datos |
| `docs/CASE_STUDY.md` | Case study del track BTC/Freqtrade |
| `docs/TIMEFRAME_TEST.md` | Prueba 1d/4h/1h |
| `docs/PORTFOLIO_TEST.md` | Backtest multi-activo |
| `docs/DCA_10Y.md` | DCA mensual BTC 10 años |
| `docs/DCA_PORTFOLIOS_10Y.md` | DCA 10 años BTC vs 60/40 vs risk budget |
| `docs/DCA_TRIO.md` | DCA 10 años 20/50/30 vs BTC/oro/SPY |
| `docs/BTC_ALLOCATION.md` | Peso óptimo de BTC en cartera |
| `docs/BTC_PAIRS.md` | BTC vs oro, bonos, cash y SPY |
| `docs/BTC_TRIO.md` | Trío BTC + oro + SPY |
| `docs/TRIO_VALIDATION.md` | Walk-forward, bootstrap y sensibilidad del trío |
| `docs/STRATEGY.md` | Estrategia activa, baseline, protecciones y limitaciones |
| `research/README.md` | Baselines, costos, walk-forward, DSR/PBO |
| `docs/DATA.md` | Fuentes, cobertura y datos externos |
| `docs/DATA_PIPELINE.md` | ETL directo Binance/Yahoo/FRED |
| `docs/DECISIONS.md` | Decisiones y su razón |
| `docs/ROADMAP.md` | Alertas, dashboard y operación pendiente |
| `docs/DCA_TEST.md` | Benchmark DCA vs lump sum |
| `docs/DONCHIAN_TEST.md` | Donchian entry-sized vs SMA50 |
| `docs/REGIME_TEST.md` | Filtros SMA200/ADX sobre VT7.5 |
| `docs/DOWNSIDE.md` | Análisis condicional de caída de BTC |
| `docs/UPSIDE.md` | Rebotes condicionales de BTC |
| `docs/DIRECTION.md` | Softmax direccional: sin skill |
| `docs/EMA_RSI_TEST.md` | EMA + RSI dirección/momento |
| `docs/FUNDING_CARRY.md` | Funding/basis carry: investigación |
| `docs/VOLUME_PROFILE.md` | Volume Profile aproximado desde OHLCV |
| `docs/SUPPORT_CONFLUENCE.md` | Confluencia volume profile + swings + ATR |
| `docs/ALL_LEVELS.md` | Niveles de 0 al máximo |
| `docs/LEVEL_PROBABILITIES.md` | Probabilidades por nivel (muestra chica) |
| `docs/MONTECARLO.md` | Monte Carlo BTC y VT7.5 |
| `docs/MONTECARLO_REGIME.md` | Monte Carlo condicionado por régimen |
| `docs/MONTECARLO_SOFT.md` | Soft regime + pooling + 1h |
| `docs/MONTECARLO_NESTED.md` | Bootstrap anidado + CI históricos |
| `docs/RUIN_LEVERAGE.md` | Ruina y apalancamiento |
| `docs/TRADE_BOOTSTRAP.md` | Bootstrap de trades VT7.5 |
| `docs/STRESS_TEST.md` | Stress test VT7.5 por regímenes |
| `docs/FUNDING_CARRY_SIM.md` | Simulación de funding carry |
| `docs/FNG_DCA_TEST.md` | DCA con miedo/avaricia extrema |
| `docs/FNG_DCA_BOOST_TEST.md` | DCA base + boost en miedo |
| `docs/MARKET_MAKING.md` | Market making: no viable retail |
| `docs/RUNBOOK.md` | Operación, watchdog, systemd y checklist |
| `risk/README.md` | Reglas de riesgo y protecciones |

## Requisitos

- Docker y Docker Compose.
- La imagen de Freqtrade está fijada por digest en `docker-compose.yml`.
- No se necesitan claves de exchange para paper trading: los datos son públicos y Freqtrade corre en `dry_run`.
- Crear `.env` desde `.env.example`; contiene las credenciales de la API local del watchdog.

## Arranque rápido

`make help` lista los comandos principales.

```bash
cp .env.example .env   # local, ignorado por Git; necesario para docker compose
make download
make backtest
make baselines
make validate
make validate-entry
make up
make logs
```

Equivalente sin `make`:

```bash
docker compose run --rm freqtrade download-data --exchange binance --pairs BTC/USDT --timeframes 1d 4h --timerange 20170101-
docker compose run --rm freqtrade backtesting --config /freqtrade/config/freqtrade-paper-sma50-vol.json --strategy SmaVolTargetStrategy --timerange 20170817-
docker compose run --rm research /freqtrade/research/baselines.py
docker compose run --rm research /freqtrade/research/validate.py
docker compose run --rm research /freqtrade/research/validate_entry.py
docker compose up -d
docker compose logs -f freqtrade
```

## Paper portfolio bot (20/50/30)

Simulador de cartera independiente de Freqtrade: precios públicos (Binance + Yahoo),
rebalanceo mensual, costos, estado SQLite y heartbeat. Sin claves ni ejecución real.
El bot corre un **forward limpio de $10.000 desde 2026-12-07**, separado del
dashboard. El dashboard muestra solo el **backfill research 2018-2026** (10 años).

```bash
make paper-init
make paper-run
make paper-status
make dashboard     # regenera docs/dashboard.html
```

Detalle, configuración y timer de systemd: `docs/PAPER_PORTFOLIO.md`.

## Estrategias

- `SmaVolTargetStrategy` (activa en paper): long cuando el cierre está sobre la SMA50;
  sizing por volatilidad (target 7.5 % anual al entrar, cap 1x, sin rebalanceo diario). Es la combinación `SMA50 + VT7.5`.
- `SmaTrendStrategy` (baseline): cruce SMA50/200. Se conserva para comparar con
  `make backtest-trend`.

## Estado actual

- Harness alineado (entry-sized): VT7.5 train 2017-08-17 → 2024-12-31 Sharpe 1.185,
  max DD -15.7 %, holdout 2025-01-01 → 2026-10-08 Sharpe 0.513, ann_log 0.034,
  max DD -7.4 %. VT10 queda en el borde (-20.1 %).
- On-chain CDD/fees/hashrate z30: probados como filtro/sizing; sin mejora material y
  PBO 0.900; no se promueven.
- Donchian entry-sized (2017-10-16 → 2026-11-12): holdout negativo; no promovido.
- Filtros SMA200/ADX sobre VT7.5: bajan DD pero empeoran holdout; PBO 1.000; no promovidos.
- Variantes entry-sized: VT7.5 train DD -15.7 %, holdout Sharpe 0.513/-7.4 %; VT5
  -11.2 %/0.518 pero weak; VT10 -20.1 % en el borde. El paper usa VT7.5 desde
  2026-11-13.
- Freqtrade backtest de `SmaVolTargetStrategy` VT7.5 (2017-10-16 a 2026-11-12,
  con protecciones): 89 trades, +300.80 %, Sharpe diario de wallet 1.21,
  max underwater de wallet 15.27 %, drawdown absoluto 12.94 %, win rate 23.6 %.
- Baselines 2017-2026: `DONCH20` Sharpe 0.773, `VOLTGT20` 0.674, `MOM90` 0.502,
  `SMA200` 0.496, `HODL` 0.453.
- Protecciones activas: `DailyLossGuard` (3 % diario), `MaxDrawdown` (20 %, 30 días),
  `StoplossGuard` (3 stops, 30 días) y kill switch duro del watchdog (data stale > 3d,
  daily loss > 3 %, drawdown > 20 %).
- Conclusión: **paper trading solamente**. El candidato no tiene evidencia suficiente
  para live. Siguiente paso: 3-6 meses de paper y revisión de drawdown/operación.

## Estrategias oficiales de aprendizaje

En `user_data/strategies/learning/` están `Strategy001` a `Strategy005` del
repositorio oficial de Freqtrade. Backtest 5m 2024-2026: todas pierden
(-23 % a -68 %) con drawdowns de 34-74 %. No se usan en paper/live; se conservan
como material de estudio. `make official` las reproduce. No se instala DeepAlpha
ni FreqAI en esta fase.

## Datos externos

`data/external/obm_capa3/` contiene las 23 series diarias de la auditoría OBM,
copiadas desde `<obm>/capa3` en el commit `3efb1e0`. `research/onchain.py`
calcula CDD/fees/hashrate z30 point-in-time para research; no se usan en paper.
NUPL/MVRV Z requieren realized value, que no está en la copia audit-only.

## Paper y live

- Paper: `dry_run: true`, SQLite `tradesv3.sma50vol.dryrun.sqlite`, sin claves.
- Watchdog externo: `ops/watchdog.py`, timer systemd cada 5 minutos; estado en
  `state/watchdog.json`. Revisa heartbeat, `data_through`, API local, equity, drawdown y pérdida
  diaria. Kill switch duro: si hay data stale > 3 días, pérdida diaria > 3 % o drawdown
  > 20 %, intenta flatten vía API local, detiene el bot y no lo reinicia. Alertas en
  `state/alerts.jsonl` y opcionalmente Telegram/webhook. Reanudar tras un kill: `make resume`.
- Live: solo después de los gates de validación y paper; claves trade-only, sin retiro,
  IP allowlist, subcuenta y 2FA. Ver `docs/RUNBOOK.md`.

## Reproducibilidad

- Imagen de Freqtrade fijada por digest.
- `.env.example` sin secretos; `.env` local está ignorado.
- Datos crudos, DBs, logs y backtests no se versionan.
- `make test-watchdog` y `make test` validan piezas críticas.
- `make charts` regenera `docs/img/` (instala matplotlib en el contenedor; el panel DCA usa Yahoo).
- `make check-research` valida attribution + PBO contra `docs/data/expected.json`
  (requiere datos; ventana 2018-01-02 → 2026-12-07).
- Workflow `research-check` manual/semanal en `.github/workflows/research-check.yml`.
- Los resultados están en `docs/` y los scripts en `research/`.

## Limitaciones

- Muestra histórica finita y regímenes cambiantes.
- Costos/slippage simplificados; sin order book.
- Sin edge direccional demostrado.
- Paper trading solamente; no live.

## Aviso

Este repositorio es un laboratorio de investigación. No es asesoría financiera.
No se pasa a dinero real sin backtest honesto, walk-forward, costos y paper trading.

# Executive summary — multi-asset quant lab

**Para:** revisión de portfolio / entrevista técnica.
**En una línea:** laboratorio reproducible que construye, valida y descarta carteras
sistemáticas con datos públicos, las ejecuta en paper y documenta también lo que
no funciona.

**Dashboard live:** https://byron92m-stack.github.io/quant-lab/ ·
**Repo:** https://github.com/byron92m-stack/quant-lab

> Demo only. Sin claves, sin órdenes, sin dinero real.

## 1. El problema

¿Cómo asignar **BTC, oro y SPY** para maximizar el retorno por unidad de drawdown,
y cómo saber si el resultado aguanta fuera de muestra en vez de ser overfitting?

## 2. Qué construí

| Capa | Qué hace | Dónde |
|---|---|---|
| ETL | Binance + Yahoo + FRED → Parquet + manifests verificados | `src/quantlab/data/`, `docs/DATA_PIPELINE.md` |
| Research | Pares, trío, frontera, DCA, walk-forward, bootstrap, PBO | `research/`, `docs/BTC_TRIO.md`, `docs/TRIO_VALIDATION.md` |
| Portfolio engine | Pesos, rebalanceo, costos, métricas | `src/quantlab/portfolio/backtest.py` |
| Paper bot | Cuenta 20/50/30 en SQLite, rebalanceo mensual, heartbeat | `src/quantlab/portfolio/paper.py`, `docs/PAPER_PORTFOLIO.md` |
| Dashboard | HTML autocontenido con equity, DD, heatmap, trades y lectura honesta | `docs/dashboard.html` |
| Operación | Docker, tests, CI, systemd timer | `Makefile`, `tests/`, `.github/`, `ops/systemd/` |

## 3. Resultado principal (in-sample)

Cartera **20 % BTC / 50 % GLD / 30 % SPY**, rebalanceo mensual, 10 bps, 2018-2026:

| Cartera | CAGR | Sharpe | Max DD | Holdout Sharpe |
|---|---:|---:|---:|---:|
| **20/50/30** | **17,0 %** | **0,93** | **-29,8 %** | 0,51 |
| 100 % BTC | 14,0 % | 0,53 | -81,0 % | -0,60 |
| 100 % GLD | 12,1 % | 0,75 | -34,9 % | 0,86 |
| 100 % SPY | 13,4 % | 0,75 | -33,7 % | 0,76 |
| 60/40 SPY-TLT | 7,4 % | 0,65 | -27,7 % | 0,68 |

**Es in-sample.** No es una expectativa forward ni alpha demostrado.

## 4. Lo que la muestra completa no dice

### 4.1 El 17 % es, en buena parte, prima de rebalanceo

| Cartera | CAGR | Sharpe | Max DD |
|---|---:|---:|---:|
| 20/50/30 rebalanceado | 17,0 % | 0,93 | -29,8 % |
| 20/50/30 buy & hold | 12,9 % | 0,69 | -39,7 % |
| 20/50/30 sin costos | 17,1 % | 0,94 | -29,7 % |

**+4,2 pp de CAGR, +0,24 Sharpe y +9,9 pp de DD** vienen del rebalanceo/diversificación,
no de elegir activos. Los costos explican 0,09 pp.

### 4.2 Out-of-sample 2025-26: el trío no gana

| Cartera | CAGR | Sharpe | Max DD |
|---|---:|---:|---:|
| 20/50/30 | 8,3 % | 0,51 | -24,3 % |
| 100 % SPY | **12,5 %** | **0,76** | **-18,8 %** |
| 100 % GLD | **20,4 %** | **0,86** | -34,9 % |
| 60/40 SPY-TLT | 7,7 % | 0,68 | -11,4 % |
| 100 % BTC | -29,7 % | -0,60 | -63,5 % |

En 2025-26 **SPY domina al trío en retorno, Sharpe y DD**. La frase "bate a oro y
SPY en retorno y DD" solo es cierta in-sample.

### 4.3 Sesgo de selección

- 20/50/30 es el argmax de **231 carteras** con DD ≤ -30 % en train.
- **PBO CSCV ≈ 0,50-0,60**; el trío queda **81º/231** por Sharpe OOS.
- El mejor Sharpe de train es **10/55/35**, con holdout **13,2 % / 0,76 / -23,3 %**
  (rank 38/231), mejor que 20/50/30.
- Conclusión: 20/50/30 es un candidato in-sample; para una base robusta,
  **5/50/45** (14,4 % / 1,02, holdout 0,89) o **10/50/40** (15,4 % / 1,02, holdout
  0,76). Sin BTC, 0/55/45 tiene holdout 1,01.

### 4.4 El óptimo depende de la política

El 12,9 % es buy & hold 20/50/30, no una caída del 17 % rebalanceado.

| Política | Objetivo | Cartera | CAGR | Sharpe | DD | Holdout |
|---|---|---|---:|---:|---:|---:|
| Buy & hold | Max CAGR DD ≤ 30 % | 5/15/80 | 13,2 % | 0,80 | -29,3 % | 0,58 |
| Buy & hold | Max Sharpe | 0/55/45 | 12,7 % | 0,94 | -21,7 % | 0,93 |
| Rebalanceado | Max CAGR DD ≤ 30 % | 20/50/30 | 17,0 % | 0,93 | -29,8 % | 0,51 |
| Rebalanceado | Max Sharpe | 5/50/45 | 14,4 % | 1,02 | -20,8 % | 0,89 |

Detalle: `docs/SELECTION_BIAS.md`, `docs/PORTFOLIO_RESULTS.md` y la malla completa
en `docs/ALLOCATION_GRID.md`.

## 5. Qué demuestra (para un empleador)

- **Data engineering:** ETL directo, Parquet, manifests con checksum, FRED con retry,
  cobertura y warnings.
- **Portfolio & risk:** pesos, caps, vol target, drawdown, Calmar, DCA/XIRR,
  atribución rebalanceo vs buy & hold.
- **Validación:** train/holdout, walk-forward, bootstrap por bloques, sensibilidad,
  PBO y rank OOS.
- **Software:** Docker, CLI, SQLite, tests, CI, systemd, HTML autocontenido.
- **Criterio:** documenta resultados negativos, sesgo de selección, datos parciales
  y límites; no vende un edge que no existe.

## 6. Límites

- Backtest y paper, **no live**; una sola ventana histórica (2018-2026).
- El 17 % depende del inicio: con datos desde 2017-08, ~20,5 %.
- El -30 % puede ser -40 % en una secuencia mala (bootstrap).
- Sin impuestos, sin slippage real, sin order book.
- El bot corre un **forward de $10.000 desde 2026-12-07**, separado del dashboard.
  El dashboard muestra el backfill research 2018-2026.
- No hay alpha direccional; es asignación de activos y gestión de riesgo.

## 7. Dónde mirar

| Documento | Para qué |
|---|---|
| [`docs/dashboard.html`](dashboard.html) | Vista visual del paper bot |
| [`docs/PORTFOLIO_RESULTS.md`](PORTFOLIO_RESULTS.md) | Resultados, atribución y OOS |
| [`docs/METHODOLOGY.md`](METHODOLOGY.md) | Método, métricas y validación |
| [`docs/SELECTION_BIAS.md`](SELECTION_BIAS.md) | PBO, rank OOS y selección |
| [`docs/TRIO_VALIDATION.md`](TRIO_VALIDATION.md) | Walk-forward, bootstrap y sensibilidad |
| [`docs/PAPER_PORTFOLIO.md`](PAPER_PORTFOLIO.md) | Bot paper (backfill + forward) |
| [`docs/ARCHITECTURE.md`](ARCHITECTURE.md) | Arquitectura y flujo de datos |
| [`docs/DATA_PIPELINE.md`](DATA_PIPELINE.md) | ETL, fuentes y almacenamiento |

# Executive summary — multi-asset quant lab

**Para:** revisión de portfolio / entrevista técnica.
**En una línea:** laboratorio reproducible que construye, valida y descarta carteras
sistemáticas con datos públicos, y las ejecuta en paper con un bot y un dashboard.

**Dashboard live:** https://byron92m-stack.github.io/quant-lab/ ·
**Repo:** https://github.com/byron92m-stack/quant-lab

> Demo only. Sin claves, sin órdenes, sin dinero real.

## 1. El problema

¿Cómo asignar **BTC, oro y SPY** para maximizar el retorno por unidad de drawdown,
y cómo saber si el resultado aguanta fuera de muestra en vez de ser overfitting?

## 2. Qué construí

| Capa | Qué hace | Dónde |
|---|---|---|
| ETL | Binance + Yahoo + FRED → Parquet + manifests | `src/quantlab/data/`, `docs/DATA_PIPELINE.md` |
| Research | Pares, trío, frontera, DCA, walk-forward, bootstrap | `research/`, `docs/BTC_TRIO.md`, `docs/TRIO_VALIDATION.md` |
| Portfolio engine | Pesos, rebalanceo, costos, métricas | `src/quantlab/portfolio/backtest.py` |
| Paper bot | Cuenta 20/50/30 en SQLite, rebalanceo mensual, heartbeat | `src/quantlab/portfolio/paper.py`, `docs/PAPER_PORTFOLIO.md` |
| Dashboard | HTML autocontenido con equity, DD, heatmap, trades | `docs/dashboard.html` |
| Operación | Docker, tests, CI, systemd timer | `Makefile`, `tests/`, `.github/`, `ops/systemd/` |

## 3. Resultado principal

Cartera **20 % BTC / 50 % GLD / 30 % SPY**, rebalanceo mensual, 10 bps, 2018-2026:

| Cartera | CAGR | Sharpe | Max DD | Holdout Sharpe |
|---|---:|---:|---:|---:|
| **20/50/30** | **17,0 %** | **0,93** | **-29,8 %** | 0,51 |
| 100 % BTC | 14,0 % | 0,53 | -81,0 % | -0,60 |
| 100 % GLD | 12,1 % | 0,75 | -34,9 % | 0,86 |
| 100 % SPY | 13,4 % | 0,75 | -33,7 % | 0,76 |
| 60/40 SPY-TLT | 7,4 % | 0,65 | -27,7 % | 0,68 |

**DCA 100 USD/mes, 10 años:** 12.100 → **34.003 USD**, XIRR **19,7 %**, drawdown de
cuenta -24,4 %. BTC en la misma ventana: 66.523 USD, XIRR 32,1 %, pero -79,4 %.

El trío **bate a BTC en Sharpe y drawdown** y **bate a oro y SPY en retorno y DD a la vez**.
No bate a BTC en retorno absoluto; no es su objetivo.

## 4. ¿Aguanta fuera de muestra?

- **Rolling 3 años:** 12 ventanas, **100 % con CAGR positivo**, peor DD -29,8 %.
- **Bootstrap (1.500 remuestreos):** CAGR p5-p95 5,4 %-32,2 %; Sharpe mediana 0,95;
  **~50 % de probabilidad de romper -30 %** y ~15-21 % de llegar a -40 %.
- **Walk-forward con reselección anual:** 14,1 % OOS vs **15,0 % con pesos fijos**.
  Re-optimizar cada año **empeora** el resultado.

Conclusión honesta: el 17 % / -30 % se sostiene en la muestra, pero **el -30 % no es
un límite duro**. Si la restricción es firme, la versión conservadora es **15/45/40**
(DD -27 %, holdout 0,63) o **10/50/40** (DD -24 %, holdout 0,76).

## 5. Qué demuestra (para un empleador)

- **Data engineering:** ETL directo, Parquet, manifests, chequeos y datos públicos.
- **Portfolio & risk:** pesos, caps, vol target, drawdown, Calmar, DCA/XIRR.
- **Validación:** train/holdout, walk-forward, bootstrap por bloques y sensibilidad.
- **Software:** Docker, CLI, SQLite, tests, CI, systemd, HTML autocontenido.
- **Criterio:** resultados negativos documentados y límites explícitos; no se vende
  un edge que no existe.

## 6. Límites

- Backtest y paper, **no live**; una sola ventana histórica (2018-2026).
- Sin impuestos, sin slippage real, sin order book.
- El -30 % puede ser -40 % en una secuencia mala.
- No hay alpha direccional; es asignación de activos y gestión de riesgo.

## 7. Dónde mirar

| Documento | Para qué |
|---|---|
| [`docs/dashboard.html`](dashboard.html) | Vista visual del paper bot |
| [`docs/PORTFOLIO_RESULTS.md`](PORTFOLIO_RESULTS.md) | Resultados con gráficos |
| [`docs/METHODOLOGY.md`](METHODOLOGY.md) | Método, métricas y validación |
| [`docs/TRIO_VALIDATION.md`](TRIO_VALIDATION.md) | Walk-forward, bootstrap y sensibilidad |
| [`docs/PAPER_PORTFOLIO.md`](PAPER_PORTFOLIO.md) | Bot paper 20/50/30 |
| [`docs/ARCHITECTURE.md`](ARCHITECTURE.md) | Arquitectura y flujo de datos |
| [`docs/DATA_PIPELINE.md`](DATA_PIPELINE.md) | ETL, fuentes y almacenamiento |

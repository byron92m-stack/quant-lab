# BTC + GLD + SPY — trío

> **Nota (auditoría 2026-12):** 20/50/30 es el óptimo **in-sample** bajo DD ≤ -30 %,
> no el ganador OOS. PBO ≈ 0,50-0,60 y rank 81/231 por Sharpe OOS. Ver
> `docs/SELECTION_BIAS.md` y `docs/PORTFOLIO_RESULTS.md`.

Fecha: 2026-12-08. 2018-01-02 → 2026-12-07. Rebalanceo mensual, 10 bps.
Grid de pesos en pasos de 5 % (231 combinaciones). Train ≤2024; holdout 2025-26.

## Correlaciones

| | BTC | GLD | SPY |
|---|---:|---:|---:|
| BTC | 1,000 | 0,132 | 0,299 |
| GLD | 0,132 | 1,000 | **0,135** |
| SPY | 0,299 | 0,135 | 1,000 |

GLD y SPY solo correlacionan **0,135** entre sí. Eso es lo que cambia el resultado:
son dos diversificadores distintos, no uno.

## Candidatos

| BTC | GLD | SPY | CAGR | Vol | Sharpe | DD | Calmar | Train Sharpe | Hold. Sharpe | Hold. DD |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **5 %** | 50 % | 45 % | 14,4 % | 14,2 % | **1,02** | **-20,8 %** | **0,69** | 1,08 | **0,89** | -20,3 % |
| **10 %** | 50 % | 40 % | 15,4 % | 15,3 % | **1,02** | -23,5 % | 0,65 | 1,11 | 0,76 | -21,6 % |
| 15 % | 45 % | 40 % | 16,3 % | 16,9 % | 0,98 | -27,1 % | 0,60 | 1,09 | 0,63 | -21,3 % |
| 20 % | 50 % | 30 % | 17,0 % | 18,8 % | 0,93 | -29,8 % | 0,57 | 1,06 | 0,51 | -24,3 % |
| 25 % | 45 % | 30 % | 17,8 % | 21,0 % | 0,88 | -33,9 % | 0,52 | 1,02 | 0,38 | -24,6 % |
| 30 % | 40 % | 30 % | 18,4 % | 23,5 % | 0,84 | -38,0 % | 0,48 | 0,98 | 0,25 | -25,6 % |
| 50 % | 50 % | 0 % | 19,4 % | 33,9 % | 0,70 | -53,8 % | 0,36 | 0,86 | -0,06 | -38,3 % |

Referencias: 100 % BTC 14,0 % / -81,0 % / Sharpe 0,53 / holdout -0,60;
60/40 SPY-TLT 7,4 % / -27,7 % / 0,65 / holdout 0,68.

## Frontera por presupuesto de DD

Máximo CAGR para cada límite de DD:

| DD máximo | Mejor asignación | CAGR | Sharpe | Hold. Sharpe |
|---|---|---:|---:|---:|
| -25 % | BTC 10 / GLD 35 / SPY 55 | 15,5 % | 0,99 | 0,74 |
| -30 % | BTC 20 / GLD 50 / SPY 30 | 17,0 % | 0,93 | 0,51 |
| -35 % | BTC 25 / GLD 35 / SPY 40 | 17,8 % | 0,88 | 0,35 |
| -40 % | BTC 30 / GLD 30 / SPY 40 | 18,4 % | 0,83 | 0,22 |
| -45 % | BTC 35 / GLD 30 / SPY 35 | 18,8 % | 0,79 | 0,12 |
| -50 % | BTC 45 / GLD 30 / SPY 25 | 19,4 % | 0,72 | -0,06 |
| -53,5 % (pico) | BTC 50 / GLD 30 / SPY 20 | **19,5 %** | 0,70 | -0,13 |

## Mejor CAGR por peso de BTC

| BTC | Mejor combo | CAGR | DD | Hold. Sharpe |
|---:|---|---:|---:|---:|
| 0 % | — | 13,5 % | -28,1 % | 0,93 |
| 10 % | 10/25/65 | 15,5 % | -26,7 % | 0,70 |
| 20 % | 20/25/55 | 17,2 % | -32,4 % | 0,43 |
| 30 % | 30/30/40 | 18,4 % | -39,0 % | 0,22 |
| 40 % | 40/30/30 | 19,2 % | -45,7 % | 0,03 |
| 50 % | 50/30/20 | **19,5 %** | **-53,5 %** | -0,13 |
| 60 % | 60/35/5 | 19,4 % | -60,6 % | -0,23 |
| 70 % | 70/30/0 | 18,8 % | -66,8 % | -0,34 |
| 80 % | 80/20/0 | 17,7 % | -72,2 % | -0,45 |
| 100 % | — | 14,0 % | -81,0 % | -0,60 |

El CAGR máximo está en **50–55 % BTC**; por encima, más BTC reduce el CAGR. Pero ese
pico paga -53,5 % de DD y holdout negativo: es un techo de retorno, no de riesgo.

## Lectura

- **El trío domina al par.** Con 50 % BTC + un solo activo tienes 19,4 % CAGR pero
  DD -54 %. Con **10 % BTC + GLD + SPY** tienes 15,4 % CAGR, DD -23,5 % y Sharpe 1,02.
  El 50 % BTC no era óptimo: compensaba tener un solo diversificador.
- **GLD y SPY se diversifican entre sí (0,135).** Por eso el trío logra el mismo
  Sharpe con una fracción del BTC.
- **Máximo Sharpe/Calmar:** 5–10 % BTC, ~50 % GLD, ~40–45 % SPY. Sharpe 1,02,
  DD -21/-24 %, holdout 0,76–0,89.
- **Más rendimiento:** 15 % BTC (16,3 %, DD -27 %) o 20 % BTC (17,0 %, DD -30 %).
- **Por encima de 20–25 % BTC** el DD sube más rápido que el CAGR; a 30 % ya estás
  en -38 % por +1,4 puntos de CAGR sobre 20 %.
- **Holdout 2025-26:** favorece BTC bajo; 5–10 % aguanta bien (0,76–0,89), 20 % ya
  cae a 0,51 y 50 % es negativo. Muestra corta y adversa, pero es la única OOS real.

## Advertencia

Es una optimización **in-sample** sobre 2018-2026. El grid elige el pasado; el
holdout solo confirma. Antes de adoptar hay que validar con walk-forward,
bootstrap por bloques y sensibilidad a pesos/costos/rebalanceo.

## Reproducir

```bash
make btc-trio
```

Salida: `research/out/btc_trio.json`.

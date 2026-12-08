# Portfolio & risk results — one page

**Dashboard interactivo:** [live](https://byron92m-stack.github.io/quant-lab/) ·
[dashboard.html](dashboard.html) · **Paper bot:** [PAPER_PORTFOLIO.md](PAPER_PORTFOLIO.md)

**Pregunta:** ¿qué mezcla de BTC, oro y SPY maximiza el retorno por unidad de
drawdown, y el resultado aguanta fuera de muestra?

## Respuesta corta (honesta)

**Decisión (2026-12-08):** el autor mantiene **20/50/30** como base de paper por
máximo CAGR in-sample, aceptando DD objetivo -30 % y stress -40 %. No es live.

**20/50/30 es el mejor in-sample bajo DD ≤ -30 %, pero no es el mejor OOS.**
El 17,0 % incluye **~4,2 pp de prima de rebalanceo**, no alpha. En 2025-26 el
trío hizo **8,3 % / Sharpe 0,51**; **SPY hizo 12,5 % / 0,76** y **oro 20,4 % / 0,86**.
La selección de 231 carteras tiene **PBO ≈ 0,50-0,60** y el trío queda **81º/231**
por Sharpe OOS. Para una base robusta: **5/50/45** (14,4 % / 1,02, holdout 0,89)
o **10/50/40** (15,4 % / 1,02, holdout 0,76). 20/50/30 solo si el objetivo es
máximo CAGR in-sample.

## 1. La cartera vs alternativas (in-sample)

![Equity and drawdown](img/equity.png)

| Cartera | CAGR | Vol | Sharpe | Max DD | Holdout Sharpe |
|---|---:|---:|---:|---:|---:|
| **20/50/30** | **17,0 %** | 18,8 % | **0,93** | **-29,8 %** | 0,51 |
| 100 % BTC | 14,0 % | 63,7 % | 0,53 | -81,0 % | -0,60 |
| 100 % GLD | 12,1 % | 17,3 % | 0,75 | -34,9 % | 0,86 |
| 100 % SPY | 13,4 % | 19,1 % | 0,75 | -33,7 % | 0,76 |
| 60/40 SPY-TLT | 7,4 % | 12,1 % | 0,65 | -27,7 % | 0,68 |

2018-01-02 → 2026-12-07, rebalanceo mensual, 10 bps. Holdout = 2025-2026.

**Ojo:** "bate a oro y SPY en retorno y DD" es cierto **in-sample**. En el holdout
2025-26, SPY domina en las tres métricas. Ver §3.

## 2. Atribución: el 17 % no es alpha

| Cartera | CAGR | Sharpe | Max DD |
|---|---:|---:|---:|
| 20/50/30 rebalanceado | **17,0 %** | **0,93** | **-29,8 %** |
| 20/50/30 buy & hold | 12,9 % | 0,69 | -39,7 % |
| 20/50/30 sin costos | 17,1 % | 0,94 | -29,7 % |

- **Prima de rebalanceo: +4,2 pp de CAGR, +0,24 Sharpe, +9,9 pp de DD.**
- Costos: 0,09 pp de CAGR. No son el problema.
- El exceso frente a buy & hold es **diversificación/rebalanceo**, no selección de
  activos ni timing. Es real, pero es un premio de riesgo, no alpha.

## 3. Reality check OOS 2025-26

| Cartera | CAGR | Sharpe | Max DD |
|---|---:|---:|---:|
| 20/50/30 | 8,3 % | 0,51 | -24,3 % |
| 100 % SPY | **12,5 %** | **0,76** | **-18,8 %** |
| 100 % GLD | **20,4 %** | **0,86** | -34,9 % |
| 60/40 SPY-TLT | 7,7 % | 0,68 | -11,4 % |
| 100 % BTC | -29,7 % | -0,60 | -63,5 % |
| 20/50/30 buy & hold | -0,5 % | 0,09 | -28,0 % |

En 2025-26, **SPY supera al trío en retorno, Sharpe y DD**. El oro tiene más
retorno pero peor DD. El trío no es "la mejor cartera" fuera de muestra; es una
cartera diversificada que reduce el DD de BTC, nada más.

### 3.1 El óptimo depende de la política y del objetivo

El 17 % es la cartera **rebalanceada**; el 12,9 % es la misma cartera **sin
rebalancear**. Son políticas distintas y el óptimo no es el mismo.

| Política | Objetivo | Cartera | CAGR | Sharpe | Max DD | Holdout Sharpe |
|---|---|---|---:|---:|---:|---:|
| Buy & hold | Max CAGR con DD ≤ 30 % | 5/15/80 | 13,2 % | 0,80 | -29,3 % | 0,58 |
| Buy & hold | Max Sharpe | 0/55/45 | 12,7 % | 0,94 | -21,7 % | **0,93** |
| Rebalanceado | Max CAGR con DD ≤ 30 % | **20/50/30** | **17,0 %** | 0,93 | -29,8 % | 0,51 |
| Rebalanceado | Max Sharpe | **5/50/45** | 14,4 % | **1,02** | -20,8 % | **0,89** |
| Rebalanceado | Max Sharpe sin BTC | 0/55/45 | 13,2 % | 0,98 | -20,8 % | **1,01** |

Finalistas, full / holdout:

| Cartera | BH CAGR | BH Sharpe | BH hold. Sharpe | REB CAGR | REB Sharpe | REB hold. Sharpe |
|---|---:|---:|---:|---:|---:|---:|
| 20/50/30 | 12,9 % | 0,69 | 0,05 | **17,0 %** | 0,93 | 0,51 |
| 15/45/40 | 12,9 % | 0,75 | 0,20 | 16,3 % | 0,98 | 0,63 |
| 10/50/40 | 12,8 % | 0,83 | 0,41 | 15,4 % | 1,02 | 0,76 |
| **5/50/45** | 12,8 % | 0,90 | 0,65 | 14,4 % | **1,02** | **0,89** |
| 0/55/45 | 12,7 % | 0,94 | 0,93 | 13,2 % | 0,98 | **1,01** |

Lectura:

- **Si rebalanceas**, el máximo CAGR con DD ≤ 30 % es 20/50/30, pero el máximo
  Sharpe es **5/50/45** (14,4 % / 1,02 / -20,8 %, holdout 0,89) o **0/55/45**
  (13,2 % / 0,98 / -20,8 %, holdout 1,01). Menos CAGR, mucha mejor OOS y menos DD.
- **Si no rebalanceas**, el óptimo es mayoritariamente SPY: 0/55/45 para Sharpe,
  5/15/80 para CAGR con DD ≤ 30 %. El 20 % BTC no es óptimo buy & hold.
- **El 12,9 % no es "tu rentabilidad bajó"**: es el 20/50/30 sin rebalanceo. La
  cartera rebalanceada sigue dando 17 % in-sample, pero su OOS es 8,3 %.
- Para una base robusta: **5/50/45** o **10/50/40**; 20/50/30 solo si el objetivo
  explícito es máximo CAGR in-sample aceptando DD -30 % y OOS débil.
- Reproducir: `make policy-optimum` (`research/policy_optimum.py`).

## 4. Cuánto BTC añadir

![Risk-return frontier](img/frontier.png)

| Objetivo | Mejor cartera | CAGR | Sharpe | Holdout Sharpe |
|---|---|---:|---:|---:|
| DD ≤ 25 % | 10/35/55 | 15,5 % | 0,99 | 0,74 |
| DD ≤ 30 % | **20/50/30** | **17,0 %** | **0,93** | 0,51 |
| DD ≤ 40 % | 30/30/40 | 18,4 % | 0,83 | 0,22 |
| Máximo CAGR | 50/30/20 | 19,5 % | 0,70 | -0,13 |

El CAGR máximo está en **50-55 % BTC**, pero paga -54 % de DD y holdout negativo.
El 50 % es un techo de retorno, no de riesgo.

Tabla completa en pasos de 5 % y heatmaps: [ALLOCATION_GRID.md](ALLOCATION_GRID.md).

**100 USD invertidos al inicio (2018-01-02):** 20/50/30 → **$407**; 5/50/45 → $332;
0/50/50 → $304; 100 % BTC → $323. En 2025-26, 100 USD → **$117 / $131 / $136 / $51**.
Todo rebalanceado mensualmente, 10 bps.

## 5. DCA 100 USD/mes durante 10 años

![DCA](img/dca.png)

| Cartera | Invertido | Valor final | ROI | XIRR | DD cuenta |
|---|---:|---:|---:|---:|---:|
| 100 % BTC | 12.100 | **66.523** | 450 % | **32,1 %** | -79,4 % |
| 100 % GLD | 12.100 | 24.560 | 103 % | 13,6 % | -32,5 % |
| 100 % SPY | 12.100 | 23.231 | 92 % | 12,6 % | -32,6 % |
| **20/50/30** | 12.100 | **34.003** | **181 %** | **19,7 %** | **-24,4 %** |

2016-12 → 2026-12, 121 meses. El trío gana a oro y SPY en retorno y DD en esta
ventana; BTC gana en retorno absoluto con -79 % de drawdown. La ventana incluye el
bull de BTC de 2017: no extrapolar el 19,7 %.

## 6. ¿Aguanta fuera de muestra?

![Validation](img/validation.png)

- **Rolling 3 años:** 12 ventanas, **100 % con CAGR positivo**, peor DD -29,8 %.
- **Bootstrap (1.500 remuestreos):** CAGR p5-p95 = 5,4 %-32,2 %; Sharpe mediana 0,95;
  **~50 % de probabilidad de romper -30 %** y **15-21 % de llegar a -40 %**.
- **Walk-forward con reselección anual:** 14,1 % OOS vs **15,0 % con pesos fijos**.
  Re-optimizar cada año **empeora** el resultado.
- **Sesgo de selección (PBO):** **0,60 / 0,50 / 0,55** para S=6/8/10; el trío es
  **81º/231** por Sharpe OOS. El mejor Sharpe de train es **10/55/35**, y su holdout
  es **13,2 % / 0,76 / -23,3 %** (rank 38/231), mejor que 20/50/30.
  Detalle: [SELECTION_BIAS.md](SELECTION_BIAS.md).

## 7. Lo que esto NO prueba

- No es una promesa de 17 %: el holdout 2025-26 rinde 8,3 % y el bootstrap tiene cola de 4-5 %.
- El -30 % no es un límite duro: planifica para -40 %.
- Una sola ventana (2018-2026), dominada por 2022 y el crash 2025-26.
- La ventana es una elección: con datos desde 2017-08 el mismo código da ~20,5 %.
- Sin impuestos, sin slippage real, sin order book.
- No hay alpha direccional; es asignación de activos y gestión de riesgo.
- El dashboard muestra el **backfill research 2018-2026** como vista principal y
  una tarjeta **forward $10.000 desde 2026-12-07**; no mezcla ambos
  (ver [PAPER_PORTFOLIO.md](PAPER_PORTFOLIO.md)).

## 8. Reproducir

```bash
make ingest-data          # datos públicos a Parquet
make portfolio-backtest   # cartera multi-activo
make btc-trio             # grid del trío
make validate-trio        # walk-forward + bootstrap + sensibilidad
make attribution          # rebalanceo vs buy & hold + OOS
make pbo-trio             # PBO / rank de selección
make policy-optimum       # óptimo buy & hold vs rebalanceado
make dca-trio             # DCA 10 años
make charts               # regenera docs/img/
make dashboard            # regenera docs/dashboard.html
make test
```

## 9. Documentos relacionados

| Documento | Contenido |
|---|---|
| `docs/METHODOLOGY.md` | Método, métricas y validación |
| `docs/SELECTION_BIAS.md` | PBO, rank OOS y sesgo de selección |
| `docs/TRIO_VALIDATION.md` | Walk-forward, bootstrap y sensibilidad |
| `docs/BTC_TRIO.md` | Grid completo y frontera |
| `docs/DCA_TRIO.md` | DCA 10 años |
| `docs/PAPER_PORTFOLIO.md` | Bot paper (backfill + forward) |
| `docs/EXECUTIVE_SUMMARY.md` | Resumen para empleadores |

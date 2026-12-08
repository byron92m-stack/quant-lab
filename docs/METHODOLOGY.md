# Metodología — research de cartera

Este documento consolida **cómo se construyó, midió y validó** la cartera 20/50/30.
La idea es que un revisor pueda reproducir el resultado y detectar supuestos
discutibles sin leer todo el repositorio.

## 1. Pregunta y criterio de éxito

**Pregunta:** ¿qué mezcla de BTC, oro y SPY maximiza el retorno por unidad de
drawdown, y el resultado aguanta fuera de muestra?

**Criterio de éxito:**

- Sharpe out-of-sample superior al de 60/40 y de 100 % BTC.
- Max drawdown menor que 100 % BTC.
- Positivo en la mayoría de ventanas, no solo en el full sample.
- Robusto a pesos, costos y frecuencia de rebalanceo.
- Si no cumple, se archiva como research; no se fuerza.

## 2. Universo y datos

| Activo | Rol | Fuente | Frecuencia |
|---|---|---|---|
| BTCUSDT | retorno / cola | Binance API | 1d |
| GLD | diversificador real | Yahoo Finance | 1d |
| SPY | beta equity | Yahoo Finance | 1d |
| TLT / SHY | control y comparación | Yahoo Finance | 1d |
| DFII10, HY OAS, DXY, WALCL | macro overlay (probado, no adoptado) | FRED CSV | diario/semanal |

- Periodo de cartera: **2018-01-02 → 2026-12-07** (fechas comunes de los tres activos).
- DCA: **2016-12 → 2026-12** (121 meses).
- Precios de ETFs: `adj_close` (incluye splits/dividendos). BTC: `close`.
- Fechas comunes (inner join). **No** se hace forward-fill para trading.
- Sin OpenBB como dependencia: se usan APIs públicas directas.

## 3. Construcción de la cartera

- Pesos objetivo: **BTC 20 % / GLD 50 % / SPY 30 %**.
- Rebalanceo **mensual**, el primer día común de cotización del mes, a cierre.
- **Costos:** `turnover × equity × cost_bps / 1e4`; por defecto **10 bps**.
- Entre rebalanceos los pesos **derivan** con los precios (no hay rebalanceo diario).
- Sin leverage, sin short, sin cash distinto de cero (salvo residual).
- El **paper bot** opera con cierres T+1: procesa la vela diaria ya cerrada y
  rebalancea al cierre del primer día común del mes. Por eso puede diferir
  ligeramente del backtest.

### 3.1 Ventana de research

La ventana está fijada en `src/quantlab/config.py` (`RESEARCH_START = "2018-01-01"`),
no en el flag de ingesta. Así, cambiar `make ingest-data --start` no cambia el
resultado headline.

¿Por qué 2018? Es el primer año completo tras el bull de BTC de 2017 y el inicio
del ETL directo; evita que un solo año excepcional domine la conclusión. Es una
**elección metodológica**, no un dato objetivo. Sensibilidad:

| Inicio | CAGR 20/50/30 |
|---|---:|
| 2017-08 (auditoría externa) | ~20,5 % |
| **2018-01** | **17,0 %** |
| 2019-01 | 23,1 % |
| 2020-01 | 20,9 % |
| 2021-01 | 14,4 % |

El resultado depende del inicio; por eso se reporta la ventana y la sensibilidad,
y no se presenta el 17 % como una constante.

## 4. Métricas

Con `E_t` la equity y `r_t` el retorno diario:

| Métrica | Definición |
|---|---|
| CAGR | `(E_final / E_inicial)^(365.25 / días) - 1` |
| Volatilidad | `std(r) × sqrt(252)` |
| Sharpe | `mean(r) / std(r) × sqrt(252)` (sin tasa libre de riesgo) |
| Max drawdown | `min(E_t / cummax(E_t) - 1)` |
| Calmar | `CAGR / |Max DD|` |
| XIRR (DCA) | TIR de los flujos de caja mensuales, anualizada |

El Sharpe es **diario anualizado**, no mensual. No se resta la tasa libre de riesgo;
es un Sharpe relativo para comparar carteras, no un exceso absoluto.

### 4.1 Atribución: rebalanceo vs buy & hold

| Cartera | CAGR | Sharpe | Max DD |
|---|---:|---:|---:|
| 20/50/30 rebalanceado | 17,0 % | 0,93 | -29,8 % |
| 20/50/30 buy & hold | 12,9 % | 0,69 | -39,7 % |
| 20/50/30 sin costos | 17,1 % | 0,94 | -29,7 % |

La diferencia (**+4,2 pp de CAGR, +0,24 Sharpe, +9,9 pp de DD**) es prima de
rebalanceo/diversificación, no alpha. Los costos explican solo 0,09 pp.
Script: `research/attribution.py`, `make attribution`.

## 5. Protocolo de validación

### 5.1 Train / holdout

- Train: **2018-01-02 → 2024-12-31**.
- Holdout: **2025-01-01 → 2026-12-07**.
- El holdout **no** se usa para elegir pesos ni hiperparámetros.
- Convención OOS: se usan retornos con fecha **> 2024-12-31**; el primer retorno
  es **2025-01-02** y no se excluye el día de borde. Buy & hold y cartera usan
  la misma convención.

### 5.2 Walk-forward con reselección anual

- Cada año, desde 2021, se eligen pesos usando **solo datos pasados**.
- Criterio: maximizar CAGR sujeto a **max DD ≥ -30 %** en train.
- Se aplican esos pesos al año siguiente (out-of-sample) y se encadenan.
- Se compara con los **pesos fijos 20/50/30**.
- Resultado: los pesos fijos ganaron (15,0 % vs 14,1 %); re-optimizar añadió ruido.

### 5.3 Bootstrap por bloques

- Bootstrap circular por bloques de **21 y 63 días** (preserva autocorrelación y
  clustering de volatilidad).
- **1.500 remuestreos**; se recalculan CAGR, Sharpe y max DD.
- Se reportan percentiles 5/50/95 y probabilidades:
  `P(CAGR > 10 %)`, `P(Sharpe > 0,75)`, `P(DD < -30 %)`, `P(DD < -40 %)`.
- No asume normalidad; modela la secuencia, no solo el promedio.

### 5.4 Sensibilidad

- Pesos alrededor de 20/50/30 (±5 % en BTC y GLD).
- Costos: 5, 10, 20 y 30 bps.
- Rebalanceo: mensual vs trimestral.
- Inicio: 2018, 2019, 2020 y 2021.
- Rolling windows de 3 años con paso de 6 meses.

### 5.5 Falsificación

El resultado se considera frágil si:

- el Sharpe OOS cae por debajo de 60/40;
- el DD OOS supera el presupuesto;
- el resultado depende de un peso exacto o de un solo año;
- el bootstrap muestra una cola de DD inaceptable;
- la reselección anual no bate a los pesos fijos.

### 5.6 Sesgo de selección (PBO)

- El grid tiene **231 carteras**; 20/50/30 es el argmax con DD ≤ -30 % en train.
- **PBO CSCV**: 0,60 (S=6), 0,50 (S=8), 0,55 (S=10). Es alto.
- **20/50/30 queda 81º/231** por Sharpe OOS.
- El mejor Sharpe de train es **10/55/35**, con holdout **13,2 % / 0,76 / -23,3 %**
  (rank 38/231), mejor que 20/50/30.
- Conclusión: 20/50/30 es un candidato in-sample, no un ganador OOS. Para una base
  robusta, 5/50/45 o 10/50/40. Detalle: `docs/SELECTION_BIAS.md`.

### 5.7 Óptimo por política

El 12,9 % es buy & hold 20/50/30, no una caída del 17 % rebalanceado. Al separar
políticas:

| Política | Objetivo | Cartera | CAGR | Sharpe | DD | Holdout |
|---|---|---|---:|---:|---:|---:|
| Buy & hold | Max CAGR DD ≤ 30 % | 5/15/80 | 13,2 % | 0,80 | -29,3 % | 0,60 |
| Buy & hold | Max Sharpe | 0/55/45 | 12,7 % | 0,94 | -21,7 % | 0,94 |
| Rebalanceado | Max CAGR DD ≤ 30 % | 20/50/30 | 17,0 % | 0,93 | -29,8 % | 0,51 |
| Rebalanceado | Max Sharpe | 5/50/45 | 14,4 % | 1,02 | -20,8 % | 0,89 |
| Rebalanceado | Max Sharpe sin BTC | 0/55/45 | 13,2 % | 0,98 | -20,8 % | 1,01 |

Script: `research/policy_optimum.py`, `make policy-optimum`.

## 6. Decisiones y descartes

- **Macro overlay** (HY OAS +50 bp/20d, real yield +25 bp/20d, DXY +2 %/20d):
  reduce DD (-19 % vs -21 %) pero también retorno/Sharpe. **No adoptado** sin más
  validación. La serie pública `BAMLH0A0HYM2` de FRED solo cubre desde 2023-12, así
  que la pata de HY OAS es parcial y el número de días risk-off cambia (387 en la
  corrida actual, no 994). El overlay es exploratorio, no una señal de producción.
- **TLT** no funcionó en la muestra (CAGR -2 %, DD -48 % por el shock de tasas 2022).
- **AAPL** como satélite 5-10 % mejora Sharpe, pero añade concentración y earnings
  risk; no se usa en la cartera base.
- **Más de 20-25 % BTC** sube el DD más rápido que el CAGR; el pico de CAGR está en
  50-55 % BTC pero con DD -54 % y holdout negativo.
- **20/50/30** es el máximo CAGR in-sample con DD ≤ -30 % para la política
  rebalanceada, no el máximo Sharpe ni el mejor OOS. **5/50/45** y **10/50/40**
  son mejores bases robustas; 20/50/30 queda como candidato in-sample.

## 7. Limitaciones

- Una sola ventana histórica; dominada por 2022 y el crash 2025-26.
- Sin impuestos, sin slippage real, sin order book, sin costos de financiación.
- FRED entrega dato revisado, no vintage point-in-time.
- BTC cotiza 24/7; los ETFs tienen feriados y horarios distintos.
- El paper bot usa T+1 y no conoce festivos: el "primer día hábil" es aproximado.
- El `paper bot` actual es un **backfill** 2018-2026; el track forward real empieza
  en la fecha de creación de la cuenta.
- El -30 % es un resultado de la muestra, no una garantía.
- PBO ~0,5-0,6: la selección de pesos no es robusta fuera de muestra.

## 8. Reproducir

```bash
make ingest-data        # datos públicos a Parquet + manifests
make portfolio-backtest # cartera multi-activo
make btc-trio           # grid del trío
make validate-trio      # walk-forward + bootstrap + sensibilidad
make attribution        # rebalanceo vs buy & hold + OOS
make pbo-trio           # PBO / rank de selección
make policy-optimum     # óptimo buy & hold vs rebalanceado
make dca-trio           # DCA 10 años
make charts             # gráficos de docs/img/
make paper-run          # paper bot al día
make dashboard          # dashboard HTML
make test
```

## 9. Glosario

- **OOS:** out-of-sample, datos no usados para elegir la cartera.
- **DD:** drawdown, caída desde el máximo previo.
- **Turnover:** suma de cambios absolutos de pesos en un rebalanceo.
- **XIRR:** retorno anualizado de flujos de caja irregulares (DCA).
- **Bootstrap por bloques:** remuestreo de secuencias completas para preservar
  dependencia temporal.

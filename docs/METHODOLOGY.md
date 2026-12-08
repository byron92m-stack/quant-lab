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

## 5. Protocolo de validación

### 5.1 Train / holdout

- Train: **2018-01-02 → 2024-12-31**.
- Holdout: **2025-01-01 → 2026-12-07**.
- El holdout **no** se usa para elegir pesos ni hiperparámetros.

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

## 6. Decisiones y descartes

- **Macro overlay** (HY OAS +50 bp/20d, real yield +25 bp/20d, DXY +2 %/20d):
  reduce DD (-19 % vs -21 %) pero también retorno/Sharpe y marca 994 de 2.245 días
  risk-off. **No adoptado** sin más validación.
- **TLT** no funcionó en la muestra (CAGR -2 %, DD -48 % por el shock de tasas 2022).
- **AAPL** como satélite 5-10 % mejora Sharpe, pero añade concentración y earnings
  risk; no se usa en la cartera base.
- **Más de 20-25 % BTC** sube el DD más rápido que el CAGR; el pico de CAGR está en
  50-55 % BTC pero con DD -54 % y holdout negativo.

## 7. Limitaciones

- Una sola ventana histórica; dominada por 2022 y el crash 2025-26.
- Sin impuestos, sin slippage real, sin order book, sin costos de financiación.
- FRED entrega dato revisado, no vintage point-in-time.
- BTC cotiza 24/7; los ETFs tienen feriados y horarios distintos.
- El paper bot usa T+1 y no conoce festivos: el "primer día hábil" es aproximado.
- El -30 % es un resultado de la muestra, no una garantía.

## 8. Reproducir

```bash
make ingest-data        # datos públicos a Parquet + manifests
make portfolio-backtest # cartera multi-activo
make btc-trio           # grid del trío
make validate-trio      # walk-forward + bootstrap + sensibilidad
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

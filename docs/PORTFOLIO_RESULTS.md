# Portfolio & risk results — one page

**Dashboard interactivo:** [live](https://byron92m-stack.github.io/quant-lab/) ·
[dashboard.html](dashboard.html) · **Paper bot:** [PAPER_PORTFOLIO.md](PAPER_PORTFOLIO.md)

**Pregunta:** ¿qué mezcla de BTC, oro y SPY da el mejor retorno por unidad de
drawdown, y aguanta fuera de muestra?

**Respuesta corta:** **20 % BTC / 50 % GLD / 30 % SPY**, rebalanceo mensual.
17,0 % CAGR, Sharpe 0,93, max DD -29,8 % (2018-2026). En DCA a 10 años:
12.100 USD → 34.003 USD, XIRR 19,7 %, drawdown de cuenta -24,4 %.

> Todo es backtest demo. Sin live, sin claves, sin dinero real.

---

## 1. La cartera vs alternativas

![Equity and drawdown](img/equity.png)

| Cartera | CAGR | Vol | Sharpe | Max DD | Holdout Sharpe |
|---|---:|---:|---:|---:|---:|
| **20/50/30** | **17,0 %** | 18,8 % | **0,93** | **-29,8 %** | 0,51 |
| 100 % BTC | 14,0 % | 63,7 % | 0,53 | -81,0 % | -0,60 |
| 100 % GLD | 12,1 % | 17,3 % | 0,75 | -34,9 % | 0,86 |
| 100 % SPY | 13,4 % | 19,1 % | 0,75 | -33,7 % | 0,76 |
| 60/40 SPY-TLT | 7,4 % | 12,1 % | 0,65 | -27,7 % | 0,68 |

2018-01-02 → 2026-12-07, rebalanceo mensual, 10 bps. Holdout = 2025-2026.

**Lectura:** el trío bate a BTC en Sharpe y DD, y a oro/SPY en retorno **y** DD a la vez.

## 2. Cuánto BTC añadir

![Risk-return frontier](img/frontier.png)

| Objetivo | Mejor cartera | CAGR | Sharpe | Holdout Sharpe |
|---|---|---:|---:|---:|
| DD ≤ 25 % | 10/35/55 | 15,5 % | 0,99 | 0,74 |
| DD ≤ 30 % | **20/50/30** | **17,0 %** | **0,93** | 0,51 |
| DD ≤ 40 % | 30/30/40 | 18,4 % | 0,83 | 0,22 |
| Máximo CAGR | 50/30/20 | 19,5 % | 0,70 | -0,13 |

El CAGR máximo está en **50-55 % BTC**, pero paga -54 % de DD y holdout negativo.
El 50 % es un techo de retorno, no de riesgo.

## 3. DCA 100 USD/mes durante 10 años

![DCA](img/dca.png)

| Cartera | Invertido | Valor final | ROI | XIRR | DD cuenta |
|---|---:|---:|---:|---:|---:|
| 100 % BTC | 12.100 | **66.523** | 450 % | **32,1 %** | -79,4 % |
| 100 % GLD | 12.100 | 24.560 | 103 % | 13,6 % | -32,5 % |
| 100 % SPY | 12.100 | 23.231 | 92 % | 12,6 % | -32,6 % |
| **20/50/30** | 12.100 | **34.003** | **181 %** | **19,7 %** | **-24,4 %** |

2016-12 → 2026-12, 121 meses. El trío gana a oro y SPY en retorno y en DD; BTC gana
en retorno absoluto con -79 % de drawdown.

## 4. ¿Aguanta fuera de muestra?

![Validation](img/validation.png)

- **Rolling 3 años:** 12 ventanas, **100 % con CAGR positivo**, peor DD -29,8 %.
- **Bootstrap (1.500 remuestreos):** CAGR p5-p95 = 5,4 %-32,2 %; Sharpe mediana 0,95;
  **~50-58 % de probabilidad de romper -30 %** y **15-21 % de llegar a -40 %**.
- **Walk-forward con reselección anual:** 14,1 % OOS vs **15,0 % de los pesos fijos**.
  Re-optimizar cada año **empeora** el resultado.

## 5. Lo que esto NO prueba

- No es una promesa de 17 %: el holdout 2025-26 rinde 8,3 % y el bootstrap tiene cola de 4-5 %.
- El -30 % no es un límite duro: planifica para -40 %.
- Una sola ventana (2018-2026), dominada por 2022 y el crash 2025-26.
- Sin impuestos, sin slippage real, sin order book.
- No hay edge direccional ni alpha; es asignación de activos y gestión de riesgo.

## 6. Reproducir

```bash
make ingest-data          # datos públicos a Parquet
make portfolio-backtest   # cartera multi-activo
make btc-trio             # grid del trío
make validate-trio        # walk-forward + bootstrap + sensibilidad
make dca-trio             # DCA 10 años
make charts               # regenera docs/img/
make dashboard            # regenera docs/dashboard.html
make test
```

## 7. Documentos relacionados

| Documento | Contenido |
|---|---|
| `docs/BTC_PAIRS.md` | BTC contra oro, bonos, cash, SPY y DXY |
| `docs/BTC_TRIO.md` | Grid completo del trío y frontera |
| `docs/TRIO_VALIDATION.md` | Detalle de la validación |
| `docs/DCA_TRIO.md` | Detalle del DCA a 10 años |
| `docs/CASE_STUDY.md` | Resumen del proyecto |
| `docs/ROADMAP.md` | Siguientes pasos |

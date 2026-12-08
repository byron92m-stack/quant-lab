# Proporción óptima de BTC

Fecha: 2026-12-08. 2018-01-02 → 2026-12-07. Rebalanceo mensual, 10 bps.
Dos sleeves sin BTC: 60/40 SPY-TLT y risk budget ex-BTC
(GLD/SPY/TLT/AAPL + SHY residual, caps y vol target 10 %).
Se mezcla BTC con el sleeve y se barre el peso de BTC 0–100 %.

## 60/40 sleeve

| BTC | CAGR | Vol | Sharpe | DD | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|
| 0 % | 7,4 % | 12,1 % | 0,65 | -27,7 % | **0,68** | -11,4 % |
| 10 % | 10,0 % | 14,0 % | **0,76** | -32,7 % | 0,38 | -12,3 % |
| 20 % | 12,3 % | 17,9 % | 0,74 | -39,1 % | 0,11 | -13,9 % |
| 40 % | 15,5 % | 28,2 % | 0,65 | -50,8 % | -0,23 | -28,6 % |
| 100 % | 14,0 % | 63,7 % | 0,53 | -81,0 % | -0,60 | -63,5 % |

## Risk budget ex-BTC sleeve

| BTC | CAGR | Vol | Sharpe | DD | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|
| 0 % | 8,0 % | 8,8 % | 0,92 | -19,6 % | **1,06** | -7,6 % |
| 5 % | 9,4 % | 9,7 % | **0,98** | -22,0 % | 0,84 | -8,3 % |
| 10 % | 10,6 % | 11,3 % | 0,95 | -25,4 % | 0,61 | -9,0 % |
| 20 % | 12,9 % | 16,0 % | 0,84 | -33,2 % | 0,24 | -13,6 % |
| 40 % | 16,0 % | 27,2 % | 0,68 | -47,1 % | -0,19 | -28,1 % |
| 100 % | 14,0 % | 63,7 % | 0,53 | -81,0 % | -0,60 | -63,5 % |

## Lectura

- **Full sample:** el mejor Sharpe está en **5 % BTC** con risk budget ex-BTC
  (0,98), o 10 % con 60/40 (0,76). Más BTC sube CAGR pero destruye Sharpe/DD.
- **Holdout 2025-26:** el mejor es **0 % BTC**; el crash castiga cualquier
  exposición. 5 % BTC aún mantiene holdout 0,84 con DD -8,3 %.
- Si el objetivo es **máximo Sharpe/DD contenido:** 5–10 % BTC.
- Si el objetivo es **más CAGR aceptando DD:** 10–20 % BTC.
- Por encima de **20–25 %**, el DD se acerca a -33/-40 % y el holdout se
  deteriora. 100 % BTC es el peor riesgo ajustado.
- No hay proporción “óptima” única: depende de tu restricción de DD y de tu
  horizonte. La evidencia OOS no justifica más de 10–20 %.

## Reproducir

```bash
make btc-allocation
```

Salida: `research/out/btc_allocation.json`.

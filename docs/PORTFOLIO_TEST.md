# Portfolio backtest — BTC, GLD, SHY, SPY, TLT, AAPL

> **Nota de cobertura (2026-12):** la descarga pública de `BAMLH0A0HYM2` solo
> devuelve desde 2023-12, así que la pata de HY OAS del macro overlay es parcial.
> El número de días risk-off cambia (387 en la corrida actual; 994 con la serie
> histórica que se usó al escribir este doc). El overlay es exploratorio y **no
> está adoptado**. Ver `docs/DATA_PIPELINE.md`.

Fecha: 2026-12-08. Datos directos: Binance BTC; Yahoo GLD/SPY/TLT/SHY/AAPL.
Periodo común: 2018-01-02 → 2026-12-07 (2.245 días). Costos 10 bps.
Rebalanceo mensual. Train ≤2024-12-31; holdout 2025-2026.
Risk budget: inverse vol, caps (BTC 20 %, GLD 20 %, SPY 30 %, TLT 30 %, AAPL 10 %),
target vol 10 % anual, sin leverage; SHY recibe el residual.
Macro overlay: risk-off si HY OAS +50 bp/20d, real yield +25 bp/20d o DXY +2 %/20d;
reduce riesgo 50 %.

| Cartera | CAGR | Vol | Sharpe | Max DD | Holdout Sharpe | Holdout DD |
|---|---:|---:|---:|---:|---:|---:|
| 100 % BTC | **14,0 %** | 63,7 % | 0,53 | **-81,0 %** | -0,60 | -63,5 % |
| 60/40 SPY-TLT | 7,4 % | 12,1 % | 0,65 | -27,7 % | **0,68** | -11,4 % |
| Equal weight | 11,8 % | 15,6 % | 0,80 | -33,4 % | 0,21 | -16,0 % |
| Risk budget | 6,7 % | 10,0 % | 0,69 | -23,7 % | 0,51 | -9,7 % |
| Risk budget + AAPL 5 % | 7,5 % | 10,3 % | 0,76 | -22,0 % | 0,57 | -8,9 % |
| **Risk budget + AAPL 10 %** | 8,3 % | 10,6 % | **0,81** | **-20,8 %** | 0,61 | -9,1 % |
| Risk budget + macro + AAPL 5 % | 6,4 % | 9,5 % | 0,70 | **-19,1 %** | 0,55 | -8,6 % |
| Risk budget + macro | 5,5 % | 9,3 % | 0,63 | -20,5 % | 0,48 | -9,3 % |

## Lectura

- 100 % BTC tiene el mayor CAGR, pero DD -81 % y holdout -0,60 Sharpe.
- 60/40 es el mejor holdout (0,68), pero menor retorno.
- Equal weight mejora Sharpe (0,80), pero DD -33 %.
- Risk budget + AAPL 10 % tiene el mejor Sharpe full (0,81), DD -20,8 % y
  holdout 0,61: el mejor compromiso full/holdout.
- AAPL como satélite 5–10 % mejora el Sharpe, pero añade concentración y
  earnings risk; no debe crecer más de 10 %.
- El macro overlay reduce DD (-19,1 %) pero también retorno/Sharpe; la señal
  risk-off es sensible (387 de 2.245 días con la cobertura actual de FRED; 994 con
  la serie histórica). No lo adoptaría sin más validación.
- No hay ganador absoluto; la decisión depende de tolerancia a DD.

## Reproducir

```bash
make ingest-data
make portfolio-backtest
```

Salida: `research/out/portfolio_backtest.json`.

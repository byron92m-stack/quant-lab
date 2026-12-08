# Portfolio backtest — BTC + GLD + SHY

Fecha: 2026-12-08. Datos directos: Binance BTC, Yahoo GLD/SHY. 1d, 2018-01-02 → 2026-12-07.
Rebalanceo mensual; costos 10 bps; SHY como proxy cash/T-bills.
Train ≤2024-12-31; holdout 2025-2026.

| Cartera | CAGR | Vol | Sharpe | Max DD | Holdout Sharpe | Holdout DD |
|---|---:|---:|---:|---:|---:|---:|
| 100 % BTC | 14,0 % | 63,7 % | 0,53 | **-81,0 %** | -0,60 | -63,5 % |
| Equal weight | 14,8 % | 22,7 % | **0,72** | -39,0 % | 0,00 | -26,2 % |
| BTC 50 / GLD 25 / SHY 25 | **16,7 %** | 32,6 % | 0,64 | -53,0 % | -0,27 | -36,9 % |
| Inverse vol | 1,1 % | 6,3 % | 0,21 | -23,9 % | **1,35** | -3,0 % |

## Lectura

- Diversificar reduce el DD: -81 % BTC vs -39 % equal weight, pero el holdout
  de equal weight queda plano (Sharpe 0,00).
- BTC 50/GLD/SHY mejora el CAGR full sample, pero el DD sigue en -53 % y el
  holdout es negativo.
- Inverse vol protege mucho (DD -23,9 %, holdout +1,35 Sharpe), pero el retorno
  es solo 1,1 % anual: sobreasigna SHY y mató el retorno.
- No hay ganador claro. La diversificación ayuda al riesgo, no crea edge.
- Próximo paso: risk budgeting con cap a SHY y vol targeting; luego añadir
  SPY/TLT y macro.

## Reproducir

```bash
make ingest-data
make portfolio-backtest
```

Salida: `research/out/portfolio_backtest.json`.

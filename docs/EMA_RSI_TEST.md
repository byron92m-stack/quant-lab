# EMA dirección + RSI momento (fallido)

Fecha: 2026-11-18. Datos: BTC/USDT 1d, 10 bps/lado.
Métricas desde 2018-03-05 (warmup EMA200) → 2026-11-18.
Train: ≤ 2024-12-31. Holdout: 2025-01-01 → 2026-11-18.
5 configuraciones (1 control + 4 variantes). 39 trials. t-hurdle 3.22.

Regla: entrada si EMA rápida > EMA lenta y RSI(14) > umbral; salida si se
pierde la EMA o RSI < umbral de salida. Sizing vol target 7.5 % al entrar,
máximo 1x. Sin rebalanceo diario.

| Estrategia | Train Sharpe | Train DD | Holdout Sharpe | Holdout DD | Trades holdout | t | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---|
| SMA50_VT7.5 (control) | 1.141 | -15.2 % | **0.461** | -7.4 % | 23 | 2.98 | weak |
| EMA20/50 + RSI50 | 1.175 | -14.3 % | -0.641 | -7.7 % | 19 | 3.07 | weak |
| EMA50/200 + RSI50 | 1.144 | -12.3 % | -0.247 | -5.7 % | 22 | 2.99 | weak |
| EMA20/50 + RSI55 | 1.228 | -12.4 % | -0.708 | -7.3 % | 14 | 3.21 | weak |
| EMA20/50 + RSI45 | 1.131 | -13.3 % | -0.745 | -10.2 % | 20 | 2.96 | weak |

PBO familia: **0.786**. Ninguna configuración pasa el train gate; el holdout no
se usa para seleccionar.

## Lectura

- Las variantes EMA/RSI bajan el drawdown de train, pero **pierden en holdout**.
- RSI como momentum no aporta: agrega whipsaw y salidas peores. La dirección
  EMA ya contiene la información de tendencia; el RSI no mejora el timing.
- La de mejor Sharpe de train (`EMA20/50 + RSI55`) falla en holdout: overfit clásico.
- El control SMA50/VT7.5 sigue siendo el mejor holdout (0.461), aunque también
  queda “weak” con el hurdle más estricto de 39 trials.
- **No se promueve ninguna variante. Paper VT7.5 sin cambios.**

## Reproducir

```bash
make validate-ema-rsi
```

Salidas: `research/out/validation_ema_rsi_summary.csv` y
`validation_ema_rsi_walkforward.csv`.

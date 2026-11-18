# Filtros de régimen sobre VT7.5 (fallido)

Fecha: 2026-11-16.
Datos: BTC/USDT 1d. Métricas desde 2018-03-05 (warmup de SMA200) hasta 2026-11-12.
Train: hasta 2024-12-31. Holdout: 2025-01-01 → 2026-11-12.
Costos: 10 bps/lado. Trials DSR: 34. PBO familia: 1.000.

Reglas: entrada SMA50 + vol target 7.5 % al entrar; salida cierre < SMA50.
Variantes: solo entrar si `close > SMA200`, o si `ADX(14) > 25`.

## Resultados

| Estrategia | Train Sharpe | Train max DD | Holdout Sharpe | Holdout max DD | DSR | t | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---|
| SMA50_VT7.5 (control) | 1.141 | -15.2 % | 0.463 | -7.4 % | 0.998 | 2.98 | weak |
| + SMA200 | 1.167 | -12.9 % | 0.155 | -4.9 % | 0.999 | 3.05 | weak |
| + ADX25 | 1.147 | -12.8 % | -0.895 | -9.2 % | 0.998 | 3.00 | weak |

## Lectura

- Los filtros reducen el drawdown, pero **empeoran el holdout**: SMA200 baja de 0.463
  a 0.155; ADX25 lo pone negativo (-0.895).
- Ninguno pasa el t-hurdle (3.18) y el **PBO de la familia es 1.000**: la selección
  no es robusta.
- El walk-forward eligió ADX25 en los 4 folds, pero el holdout final 2025-2026 lo
  desmiente. Es un buen recordatorio de que el walk-forward no basta.
- No se promueve ningún filtro. **Paper VT7.5 sin cambios.**

## Reproducir

```bash
make validate-regime
```

Salidas: `research/out/validation_regime_summary.csv` y
`validation_regime_walkforward.csv`.

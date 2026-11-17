# Donchian entry-sized (fallido)

Fecha: 2026-11-16.
Datos: BTC/USDT 1d, **2017-10-16 → 2026-11-12** (9,1 años).
Train: hasta 2024-12-31. Holdout: 2025-01-01 → 2026-11-12.
Costos: 10 bps/lado. Trials DSR: 31. PBO familia: 0.143.

Reglas: Donchian 20 en 1d; entrada si cierre > máximo de 20 velas previas; salida
si cierre < mínimo de 20 velas previas; vol target 7.5 %/10 % al entrar. La variante
`SMA200` exige además cierre > SMA200 para la entrada.

## Resultados

| Estrategia | Train Sharpe | Train max DD | Holdout Sharpe | Holdout max DD | DSR | t | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---|
| SMA50_VT7.5 (control) | 1.181 | -15.7 % | 0.463 | -7.4 % | 0.954 | 3.17 | ok |
| DONCH20_VT7.5 | 0.913 | -23.1 % | -0.650 | -12.1 % | 0.830 | 2.45 | weak |
| DONCH20_VT10 | 0.948 | -26.8 % | -0.659 | -15.7 % | 0.853 | 2.55 | weak |
| DONCH20_VT7.5_SMA200 | 0.534 | -21.1 % | -1.241 | -10.3 % | 0.474 | 1.43 | reject |

## Lectura

- Donchian queda por debajo de SMA50 en train y **pierde en el holdout**.
- El filtro SMA200 empeora el resultado: menos trades y holdout más negativo.
- El control SMA50_VT7.5 sigue siendo el mejor; holdout positivo pero modesto (0.463).
- No se promueve Donchian. **Paper actual VT7.5 sin cambios.**

## Reproducir

```bash
make validate-donchian
```

Salidas: `research/out/validation_donchian_summary.csv` y
`validation_donchian_walkforward.csv`.

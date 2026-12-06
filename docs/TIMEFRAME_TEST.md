# Otras temporalidades — 1d, 4h, 1h

Fecha: 2026-12-06. Misma lógica que VT7.5:

- SMA de **50 días** (50 × barras/día).
- Vol target 7,5 % con ventana de **30 días**.
- Entrada/salida al cierre de la barra, shift 1.
- Costos 10 bps por lado.
- Train ≤2024-12-31; holdout 2025-2026.
- 1d: 1 bar/día; 4h: 6; 1h: 24.

| TF | Train Sharpe | Train DD | Trades train | Holdout Sharpe | Holdout DD | Trades holdout |
|---|---:|---:|---:|---:|---:|---:|
| 1d | 1,14 | -15,2 % | 64 | **0,46** | -7,4 % | 23 |
| 4h | 1,20 | -19,2 % | 140 | 0,39 | -8,1 % | 49 |
| 1h | 1,14 | -19,3 % | 278 | **0,07** | -8,8 % | 113 |

## Lectura

- Bajar a 4h/1h **no mejora** el holdout: más trades, más costos, más ruido.
- 1h casi elimina el Sharpe de holdout (0,07) y multiplica los trades por 5.
- El 1d sigue siendo el mejor compromiso.
- No se promueve ninguna temporalidad alternativa; el paper sigue en 1d.
- 5m no se prueba: solo hay datos desde 2024 y el horizonte es demasiado corto
  para concluir.

Reproducir: `make timeframe-sweep`.
Salida: `research/out/timeframe_sweep.json`.

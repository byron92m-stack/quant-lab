# Sesgo de selección — 20/50/30

La auditoría externa señaló el punto más incómodo: **20/50/30 no es un hallazgo
independiente, es el argmax de 231 carteras en el borde de DD ≤ -30 %**. Este
documento cuantifica ese sesgo en vez de esconderlo.

## Qué se hizo

- Grid de 231 carteras (BTC/GLD/SPY en pasos de 5 %) sobre 2018-2026.
- Regla de selección: maximizar CAGR sujeto a **max DD ≥ -30 %** en train.
- Holdout 2025-26 intacto.
- PBO por CSCV: se parte el train en S bloques, se elige el mejor in-sample en
  cada combinación y se mide su rank out-of-sample.
- `research/pbo_trio.py`, `make pbo-trio`.

## Resultados

| Métrica | Valor |
|---|---:|
| Carteras en el grid | 231 |
| 20/50/30 full | 17,0 % CAGR / 0,93 Sharpe / -29,8 % DD |
| 20/50/30 holdout | 8,3 % CAGR / 0,51 Sharpe / -24,3 % DD |
| Rank de 20/50/30 por Sharpe OOS | **81 / 231** |
| PBO CSCV S=6 | **0,60** |
| PBO CSCV S=8 | **0,50** |
| PBO CSCV S=10 | **0,55** |
| Mejor cartera por Sharpe en train | 10/55/35 |
| Esa cartera en holdout | **13,2 % CAGR / 0,76 Sharpe / -23,3 % DD** |
| Su rank OOS | 38 / 231 |

## Lectura

- **PBO 0,50-0,60**: alto. El ganador in-sample no es un ganador fiable OOS.
- **20/50/30 queda 81º de 231** por Sharpe OOS: está en la mitad, no en la cabeza.
- La regla de selección importa: el mejor Sharpe de train es **10/55/35**, no
  20/50/30. La restricción DD ≤ -30 % empuja hacia más BTC (y más DD) del que
  hubiera elegido Sharpe puro.
- **10/55/35** tuvo mejor holdout que 20/50/30 (13,2 % / 0,76 vs 8,3 % / 0,51).
  Eso no lo convierte en "el ganador", pero sí muestra que 20/50/30 no es robusto.
- Mitigante: los pesos son fijos, no se re-optimizan cada año; la reselección
  anual walk-forward ya mostró que empeora (14,1 % vs 15,0 %).
- La conclusión honesta: **20/50/30 es un candidato in-sample, no un edge OOS**.
  Para una base robusta, 5/50/45 (holdout 0,89) o 10/50/40 (0,76) son mejores.

## El óptimo depende de la política

El 12,9 % de la auditoría es **buy & hold 20/50/30**, no una caída del 17 %
rebalanceado. Al separar políticas, el óptimo cambia:

| Política | Objetivo | Cartera | CAGR | Sharpe | DD | Holdout |
|---|---|---|---:|---:|---:|---:|
| Buy & hold | Max CAGR DD ≤ 30 % | 5/15/80 | 13,2 % | 0,80 | -29,3 % | 0,58 |
| Buy & hold | Max Sharpe | 0/55/45 | 12,7 % | 0,94 | -21,7 % | 0,93 |
| Rebalanceado | Max CAGR DD ≤ 30 % | **20/50/30** | **17,0 %** | 0,93 | -29,8 % | 0,51 |
| Rebalanceado | Max Sharpe | **5/50/45** | 14,4 % | **1,02** | -20,8 % | **0,89** |
| Rebalanceado | Max Sharpe sin BTC | 0/55/45 | 13,2 % | 0,98 | -20,8 % | **1,01** |

- Si rebalanceas, 20/50/30 es el máximo CAGR in-sample, pero **5/50/45** tiene
  mejor Sharpe, menos DD y holdout 0,89. **0/55/45** tiene holdout 1,01.
- Si no rebalanceas, el óptimo es mayoritariamente SPY; 20 % BTC no es óptimo BH.
- **10/50/40** es un buen compromiso: 15,4 % / 1,02 / -23,5 %, holdout 0,76.

## Qué haría con esto

1. No presentar 20/50/30 como "la mejor cartera"; presentarlo como el óptimo
   in-sample bajo una restricción de DD.
2. Reportar PBO y rank OOS junto al backtest, no después.
3. Usar **5/50/45** o **10/50/40** como base robusta; **15/45/40** si se quiere
   más CAGR; 20/50/30 solo si el objetivo es máximo CAGR in-sample.
4. Si se quiere seguir con 20/50/30, hacerlo en paper con pesos fijos y medir el
   track forward; no re-optimizar.

## Reproducir

```bash
make pbo-trio
make attribution
make policy-optimum
```

Salidas: `research/out/pbo_trio.json`, `research/out/attribution.json`.

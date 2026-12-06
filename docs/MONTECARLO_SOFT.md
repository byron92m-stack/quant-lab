# Monte Carlo soft regime + pooling + 1h

Fecha: 2026-12-06. Precio inicial: **43.078,71**. 3.000 paths, 90 días.
Bootstrap ponderado por régimen; 1h solo para la forma intradía.

## Método

- Features diarias: `vol30`, distancia a SMA200, drawdown, retorno 30d.
- Peso **soft**: similitud con el estado actual (kernel gaussiano, bandwidth
  percentil 35). Usa toda la historia, pero pondera más los días parecidos.
- **Pooled**: mismos pesos, restringidos a la tendencia actual (`bear`).
- **Hard**: solo días con régimen exacto `bear_highvol`.
- Bloque 20 días; 90 días; 1h shape por día, escalado al retorno diario.

Intervalos: p2,5–p97,5 de los paths. No son intervalos históricos completos;
la incertidumbre de muestra se resume con `effective_n`.

## Resultados

| Método | eff_n | BTC mediana | BTC p2,5 | BTC p97,5 | DD p2,5 | DD mediana |
|---|---:|---:|---:|---:|---:|---:|
| Soft | 2.633 | +0,7 % | -47,8 % | +86,1 % | -58,0 % | -27,4 % |
| Pooled bear | 1.366 | -3,1 % | -51,5 % | +71,7 % | -60,0 % | -29,3 % |
| Hard bear_highvol | 308 | +11,1 % | -40,7 % | +89,8 % | -54,0 % | -27,4 % |

| Método | Estrategia mediana | Estrategia p2,5 | Estrategia DD p2,5 |
|---|---:|---:|---:|
| Soft | +0,8 % | -5,7 % | -9,0 % |
| Pooled bear | 0,0 % | -5,9 % | -7,0 % |
| Hard | 0,0 % | -2,1 % | -2,5 % |

## P(touch) en 90 días

| Método | 40k | 72k | 100k |
|---|---:|---:|---:|
| Soft | 75,6 % (74,1–77,1) | 8,7 % (7,7–9,7) | 0,9 % (0,6–1,3) |
| Pooled bear | 79,0 % (77,5–80,5) | 5,7 % (4,9–6,6) | 0,3 % (0,2–0,6) |
| Hard | 79,0 % (77,5–80,5) | 11,5 % (10,4–12,7) | 0,8 % (0,6–1,2) |

## Lectura

- El hard regime tiene mediana BTC más alta (+11,1 %), pero n=308 y es muy
  sensible; el soft y pooled no lo confirman.
- La probabilidad de volver a **40k** es 76–79 %; a **72k**, 6–12 %; a **100k**,
  <1 %. Es distribución condicional, no pronóstico.
- VT7.5 está casi flat en hard (mediana 0 %, DD -2,5 %); en soft captura algo
  más (+0,8 %, DD p2,5 -9 %).
- El 1h shape solo cambia el camino intradía (touch/DD); el terminal lo manda
  el retorno diario.
- Los intervalos de touch son de simulación (3.000 paths), no de la muestra
  histórica. Para CI históricos haría falta un bootstrap anidado.

## Reproducir

```bash
make montecarlo-soft
```

Salida: `research/out/montecarlo_soft.json`.

# DCA base + boost en miedo

Fecha: 2026-11-18. BTC/USDT 1d + Fear & Greed.
Periodo: 2018-02-01 → 2026-11-18. Presupuesto: 10.000 USD.
Fee: 0,1 % por compra/venta. Revisión semanal.

Regla base: compra semanal fija. Boost: si F&G ≤ 20, compra 2x o 3x la
base semanal. Variantes con venta: si F&G ≥ 80, vende 50 % o todo.

| Estrategia | Valor final | CAGR | Max DD | Invertido | Cash final |
|---|---:|---:|---:|---:|---:|
| DCA base | 38.483 | 16,6 % | -66,5 % | 10.000 | 0 |
| Base + 2x miedo20, sin reserva | 45.125 | 18,7 % | -69,4 % | 10.000 | 0 |
| Base + 3x miedo20, sin reserva | **52.024** | **20,6 %** | -71,6 % | 10.000 | 0 |
| DCA base, reserva 20 % | 32.786 | 14,5 % | -62,4 % | 8.000 | 2.000 |
| **Base + 2x miedo20, reserva 20 %** | **38.100** | **16,4 %** | **-65,7 %** | 8.000 | 2.000 |
| Base + 2x miedo20, reserva 30 % | 34.588 | 15,2 % | -63,3 % | 7.000 | 3.000 |
| Buy & hold | 68.302 | 24,4 % | -76,6 % | 10.000 | 0 |

## Lectura

- **El boost en miedo mejora al DCA base**: 45,1k con 2x y 52,0k con 3x
  contra 38,5k. El precio medio de compra baja de 16.389 a 13.976/12.123.
- **Con reserva del 20 %**, el boost 2x da 38,1k contra 32,8k del DCA base con
  la misma reserva: +5,3k. La reserva baja el retorno (38,1k vs 45,1k) y casi
  no baja el drawdown (-65,7 % vs -69,4 %), porque sigue 80 % invertido.
- La reserva del 30 % deja 34,6k; es más liquidez, menos retorno.
- **Vender en avaricia extrema se probó antes y destruyó el retorno**
  (18,2k/16,6k). El drawdown bajo era porque quedaba cash, no por robustez.
- El 3x es el mejor en esta muestra, pero es el más agresivo y el más expuesto
  a que el próximo ciclo sea distinto. No se promueve como edge.
- Si se usa como plan de acumulación: **base semanal + 2x en miedo, sin vender
  todo en avaricia**, con reserva de 20 %. 3x solo con estómago para -70 %.
- No cambia el paper ni la posición actual de 0,11 BTC.

## Sensibilidad por fecha de inicio

Misma regla: base semanal, 2x si F&G ≤ 20, sin vender, reserva 20 %.

| Inicio | Boost final | Base final | Buy & hold | Boost - Base |
|---|---:|---:|---:|---:|
| 2018-02 | 38.100 | 32.786 | 68.302 | +5.314 |
| 2019-01 | 29.129 | 27.349 | 165.928 | +1.779 |
| 2020-01 | 20.998 | 19.311 | 87.497 | +1.687 |
| 2021-01 | 14.417 | 13.681 | 21.480 | +735 |
| 2022-01 | 14.401 | 13.790 | 13.202 | +612 |
| 2023-01 | 11.672 | 11.652 | 37.917 | +20 |
| 2024-01 | 8.645 | 8.642 | 14.261 | +2 |

El boost le gana al DCA base con reserva **en todas las fechas**, pero el
delta se vuelve insignificante si el periodo tiene pocos miedos extremos
(2023-2024). En casi todas las fechas buy & hold gana; solo en 2022 el boost
supera a buy & hold. No es un edge; es una tilt de acumulación.

## Reproducir

```bash
make fng-dca-boost
make fng-dca-sensitivity
```

Salidas: `research/out/fng_dca_boost_summary.csv` y
`research/out/fng_dca_sensitivity.csv`.

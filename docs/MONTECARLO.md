# Monte Carlo BTC / VT7.5

Fecha: 2026-12-06. Precio inicial: **43.078,71**.
5.000 paths, horizonte **90 días**, moving-block bootstrap de retornos diarios,
bloque 20. Datos BTC/USDT 1d. Estrategia: VT7.5 entry-sized, costos 10 bps.

No es una predicción. Es la distribución bajo el supuesto de que el futuro se
parece a la historia 2017-2026 y que los bloques preservan algo de autocorrelación.

## BTC 90 días

| Métrica | Valor |
|---|---:|
| Precio p5 | **25.993** |
| Precio p25 | 36.757 |
| Precio mediana | **46.316** |
| Precio p75 | 57.566 |
| Precio p95 | **82.330** |
| Max DD p5 (peor) | **-49,9 %** |
| Max DD mediana | -25,2 % |
| Max DD p95 | -11,0 % |

Probabilidad de tocar un nivel en 90 días:

| Nivel | P(touch) |
|---:|---:|
| 30k | 19,7 % |
| 35k | 40,6 % |
| 40k | **69,0 %** |
| 45k | 84,9 % |
| 50k | 62,5 % |
| 55k | 46,1 % |
| 60k | 32,8 % |
| 65k | 23,9 % |
| 70k | 17,4 % |
| 72k | **15,1 %** |
| 80k | 8,8 % |
| 100k | 2,6 % |

## Estrategia vs buy & hold (90 días)

| Métrica | VT7.5 | BTC buy & hold |
|---|---:|---:|
| Retorno mediano | **+2,0 %** | **+7,5 %** |
| Retorno p5 | **-4,8 %** | **-39,7 %** |
| Retorno p95 | +19,1 % | +91,1 % |
| Max DD mediana | **-3,2 %** | **-25,2 %** |
| Max DD p5 | **-11,5 %** | **-49,9 %** |
| Prob. pérdida | 33,5 % | 41,5 % |
| Prob. DD >20 % | **0,06 %** | **67,8 %** |
| CVaR 95 % | -7,2 % | -48,7 % |

## Lectura

- BTC tiene mucha dispersión: p5 **26k**, p95 **82k** en 90 días. La mediana
  (46k) no es una predicción.
- La probabilidad de volver a **40k** en 90d es ~69 %; a **72k**, ~15 %.
- VT7.5 renuncia a parte del retorno mediano, pero reduce mucho la cola:
  DD p5 -11,5 % vs -49,9 %, y probabilidad de DD >20 % casi nula.
- Esa es la función de la estrategia: **supervivencia**, no maximizar el retorno.
- El bootstrap no incorpora regímenes, macro, ETF flows, funding ni cambios
  estructurales. La distribución es condicional a la historia usada.

## Reproducir

```bash
make montecarlo
```

Salida: `research/out/montecarlo.json`.

Freqtrade no trae Monte Carlo nativo; este script usa sus datos y las reglas
VT7.5. También se puede hacer bootstrap de los trades de un backtest de
Freqtrade, pero necesita extraer los retornos por trade y condicionar por régimen.

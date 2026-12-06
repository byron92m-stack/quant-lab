# Trade bootstrap — VT7.5

Fecha: 2026-12-06. Resultado Freqtrade: 89 trades, 2017-10-17 → 2026-10-23.
Balance inicial: 10.000 USD. Ruina: equity ≤ 50 % del inicial.
5.000 remuestras de trades, bloque 5 para block bootstrap.

## Histórico

| Métrica | Valor |
|---|---:|
| Trades | 89 |
| Retorno total | **+300,8 %** |
| Equity final | 40.079 |
| Max DD | **-8,1 %** |
| Peor racha perdedora | **15** |
| Ruina | No |

## Bootstrap de trades

| Métrica | Bootstrap | Block bootstrap | Shuffle |
|---|---:|---:|---:|
| P(ruina ≤50 %) | **0,12 %** | 0,12 % | 0,00 % |
| P(retorno negativo) | 0,26 % | 0,14 % | 0,00 % |
| P(DD >20 %) | **9,9 %** | 10,0 % | 5,2 % |
| P(DD >50 %) | 0,12 % | 0,14 % | 0,00 % |
| Retorno p5 | +84,0 % | +101,4 % | +300,8 % |
| Retorno mediana | +283,7 % | +283,6 % | +300,8 % |
| Retorno p95 | +569,7 % | +553,1 % | +300,8 % |
| DD p5 | **-24,8 %** | -24,8 % | -20,1 % |
| DD mediana | -10,3 % | -10,3 % | -9,7 % |
| Racha perdedora mediana | 12 | 12 | 12 |
| Racha perdedora p95 | **21** | 22 | 19 |
| P(racha ≥10) | 80,7 % | 82,7 % | 83,7 % |

## Lectura

- El histórico (+300,8 %, DD -8,1 %) fue un camino favorable. Reordenando
  trades, el DD p5 sube a **-24,8 %** y la racha p95 a **21 pérdidas**.
- La probabilidad de ruina al 50 % es baja (0,12 %), pero la de DD >20 % es
  ~10 %. El riesgo de path dependency es real.
- La win rate es baja (~24 %); el retorno depende de pocos ganadores grandes.
  Si esos ganadores caen tarde, la racha perdedora se alarga.
- El shuffle no cambia el retorno total (misma suma), pero sí el DD: la
  secuencia importa.
- Bootstrap de trades asume independencia; block bootstrap preserva algo de
  clustering, pero no regímenes macro. No es una predicción.
- 89 trades es una muestra pequeña; el intervalo real es más ancho.

## Reproducir

```bash
make trade-bootstrap
```

Salida: `research/out/trade_bootstrap.json`.

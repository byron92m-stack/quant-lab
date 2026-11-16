# DCA benchmark

Fecha: 2026-11-16.
Datos: BTC/USDT 1d, 2017-08-17 → 2026-11-12.
Presupuesto: 10.000 USDT. Fee: 0.1 % por compra.
Sin ventas: es acumulación, no una estrategia de trading.

## Resultados

| Estrategia | Valor final | Profit | ROI | CAGR simple | Max DD | Compras | Cash sin invertir |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lump sum | 166.597,92 | 156.597,92 | 1.566 % | 35.6 % | -83.2 % | 1 | 0 |
| DCA semanal | 46.972,34 | 36.972,34 | 370 % | 18.2 % | -67.8 % | 483 | 0 |
| DCA mensual | 46.972,98 | 36.972,98 | 370 % | 18.2 % | -67.7 % | 114 | 0 |
| DCA mensual bajo SMA200 | 29.598,64 | 19.598,64 | 196 % | 12.5 % | -54.1 % | 51 | 5.526 |
| DCA mensual sobre SMA200 | 21.334,20 | 11.334,20 | 113 % | 8.5 % | -46.2 % | 56 | 5.088 |

## DCA activo con tope de 4 entradas (Freqtrade)

Reglas: 4h, entrada si cae 5 % bajo el máximo de 7 días, hasta 4 entradas de
1.000 USDT, take profit 4 % sobre el precio medio, stoploss -30 %, cooldown 6 velas.
La variante `Trend` exige cierre > SMA200 para la entrada inicial.

### 2024-2026

| Estrategia | Trades | Win % | Retorno | Max DD | Wallet underwater | Sharpe wallet |
|---|---:|---:|---:|---:|---:|---:|
| DcaDipStrategy | 39 | 94.9 | +15.76 % | 8.22 % | 12.66 % | 0.47 |
| DcaDipTrendStrategy | 35 | 94.3 | +12.71 % | 8.28 % | 12.66 % | 0.47 |

El cap funcionó: 17/15 trades llegaron a 2-4 entradas; el máximo fue 4.

### Histórico completo 2017-2026

| Estrategia | Trades | Win % | Retorno | Max DD | Wallet underwater | Sharpe wallet |
|---|---:|---:|---:|---:|---:|---:|
| DcaDipStrategy | 273 | 93.0 | **-14.41 %** | 59.21 % | 52.39 % | -0.01 |
| DcaDipTrendStrategy | 179 | 92.7 | **-12.93 %** | 52.23 % | 52.39 % | -0.01 |

### Conclusión

- El resultado reciente (+15.8 %, DD 12.7 %) **no es robusto**: en el histórico
  completo pierde -14 % con drawdown de ~52 % en 2018-2020.
- Es el patrón clásico de DCA/martingala: gana 4 % muchas veces y pierde -25/-30 %
  unas pocas; el win rate alto no compensa.
- No se pasa a paper ni a live.

## Lectura

- En este periodo, **lump sum gana** a DCA: BTC subió mucho y DCA mantuvo cash mientras el precio subía.
- DCA reduce el drawdown (-68 % vs -83 %) pero también el retorno.
- Las variantes “solo bajo SMA200” y “solo sobre SMA200” dejan cash sin invertir y rinden menos; no son DCA puro.
- DCA pasivo es un plan de acumulación, **no alpha**. No se compara con VT7.5 como estrategia de trading.
- DCA activo (promediar a la baja y vender rebotes) es otra cosa: es pariente del grid y tiene riesgo de inventario. No está probado aquí; necesitaría tope de entradas, filtro de régimen, stop catastrófico y cuenta separada.

## Reproducir

```bash
make dca          # DCA pasivo
make backtest-dca # DCA activo, histórico completo
```

Salida: `research/out/dca_summary.csv`.

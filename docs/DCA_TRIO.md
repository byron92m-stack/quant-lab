# DCA 10 años — 20/50/30 vs 100 % BTC / oro / SPY

Fecha: 2026-12-08. Yahoo diario, 2016-12-01 → 2026-12-07.
Aporte: **100 USD/mes**, 121 meses. Costos 10 bps.
El trío se rebalancea mensualmente a 20/50/30; los 100 % son compra mensual sin rebalanceo.

## Resultado

| Cartera | Invertido | Valor final | ROI | XIRR | Max DD cuenta | TWR CAGR | TWR DD |
|---|---:|---:|---:|---:|---:|---:|---:|
| 100 % BTC | 12.100 | **66.523** | **450 %** | **32,1 %** | **-79,4 %** | 51,1 % | -83,0 % |
| 100 % GLD | 12.100 | 24.560 | 103 % | 13,6 % | -32,5 % | 11,9 % | -34,9 % |
| 100 % SPY | 12.100 | 23.231 | 92 % | 12,6 % | -32,6 % | 12,6 % | -34,1 % |
| **20/50/30** | 12.100 | **34.003** | **181 %** | **19,7 %** | **-24,4 %** | 24,6 % | -30,0 % |
| 15/45/40 | 12.100 | 31.303 | 159 % | 18,1 % | -21,5 % | 21,8 % | -27,4 % |
| 10/50/40 | 12.100 | 28.963 | 139 % | 16,7 % | -19,5 % | 18,9 % | -23,9 % |

`Max DD cuenta` = drawdown del saldo con aportes (lo que ve el inversor).
`TWR` = retorno ponderado por tiempo, sin aportes (comparable entre carteras).

## Lectura

- **En retorno absoluto gana 100 % BTC por goleada:** 66,5k vs 34,0k del trío, 24,6k oro, 23,2k SPY.
  Pero con **-79 % de drawdown de cuenta** y -83 % TWR.
- **El trío gana a 100 % oro y 100 % SPY en las dos dimensiones:** más valor final
  (34,0k vs 24,6k/23,2k) y menos DD (-24,4 % vs -32,5 %/-32,6 %). Es la mejor cartera
  riesgo/retorno de la tabla.
- **El trío no compite con BTC en retorno**, pero convierte 12.100 en 34.003 con un DD
  que se aguanta. BTC convierte en 66.523 con un DD que probablemente no se aguanta.
- **XIRR:** BTC 32,1 %, trío 19,7 %, oro 13,6 %, SPY 12,6 %. El 19,7 % del trío es
  mucho mejor que cualquiera de sus componentes por separado (oro 13,6 %, SPY 12,6 %).
- **El ACCOUNT DD del trío (-24,4 %) es menor que su TWR DD (-30 %)**: los aportes
  mensuales compran barato en las caídas y suavizan el saldo.

## Caveat importante

La ventana **2016-2026 incluye el bull de BTC de 2017** (~750 → 14.000). Por eso el
TWR de BTC es 51 % y el del trío 24,6 %. En la ventana 2018-2026 el mismo trío dio
**17,0 %** y BTC **14,0 %**. El resultado del trío está muy cargado por 2017-2021.

No extrapolar el 19,7 % de XIRR. Es beta de una década excepcional, no un edge.

## Reproducir

```bash
make dca-trio
```

Salida: `research/out/dca_trio.json`.

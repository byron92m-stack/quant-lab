# DCA 10 años — BTC vs 60/40 vs Risk budget + AAPL 10 %

Fecha: 2026-12-08. Yahoo daily, 2016-12-01 → 2026-12-07.
Aporte: **100 USD/mes**, 121 meses. Rebalanceo mensual. Costos 10 bps.

| Cartera | Invertido | Valor final | ROI | XIRR | Max DD del valor |
|---|---:|---:|---:|---:|---:|
| 100 % BTC | 12.100 | **66.523** | **450 %** | **32,1 %** | **-79,4 %** |
| 60/40 SPY-TLT | 12.100 | 15.639 | 29 % | 5,0 % | -18,9 % |
| Risk budget + AAPL 10 % | 12.100 | **18.463** | **52,6 %** | **8,2 %** | **-15,2 %** |

## Lectura

- En retorno absoluto, **BTC DCA gana** por mucho: 66,5k vs 18,5k/15,6k.
- En riesgo, **Risk budget + AAPL 10 %** tiene mejor XIRR y menor DD que 60/40:
  8,2 % vs 5,0 %, -15,2 % vs -18,9 %.
- BTC tiene el mayor retorno y el peor DD (-79,4 %).
- El 32,1 % de BTC es beta de una ventana excepcional (inicio 2016); no es edge.
- Para alguien que prioriza dormir, risk budget + AAPL 10 % es mejor que 60/40 en
  esta muestra; para maximizar retorno, BTC, aceptando -80 %.
- Sin impuestos, sin slippage, sin ventas; demo/backtest.

## Reproducir

```bash
make dca-portfolios
```

Salida: `research/out/dca_portfolios_10y.json`.

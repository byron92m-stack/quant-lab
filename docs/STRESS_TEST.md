# Stress test — VT7.5 por regímenes

Fecha: 2026-12-06. BTC/USDT 1d. Estrategia VT7.5 entry-sized, costos 10 bps.
`Retorno` es CAGR dentro de la ventana; `DD` es max drawdown de la ventana.

| Ventana | VT7.5 retorno | VT7.5 DD | BTC retorno | BTC DD | Trades | Exposición |
|---|---:|---:|---:|---:|---:|---:|
| 2018 bear | -8,0 % | -11,7 % | -73,1 % | -81,2 % | 12 | 3,4 % |
| 2020 COVID | +3,2 % | -3,0 % | -28,5 % | -53,6 % | 2 | 6,5 % |
| 2021 May crash | -2,6 % | -8,0 % | -66,8 % | -53,1 % | 5 | 6,2 % |
| 2022 bear | -10,6 % | -10,7 % | -64,3 % | -66,9 % | 11 | 2,9 % |
| 2025-26 crash | +0,7 % | -7,1 % | -59,5 % | -65,4 % | 12 | 11,7 % |
| Full sample | +15,1 % | -15,7 % | +24,8 % | -83,2 % | 88 | 12,2 % |

## Lectura

- VT7.5 **sobrevive** a 2018, 2020, 2021, 2022 y al crash 2025-26 con
  pérdidas pequeñas o positivas. BTC cae -60/-73 % en esas ventanas.
- Renuncia a retorno: full sample +15,1 % CAGR vs +24,8 % de BTC, pero con
  DD -15,7 % vs -83,2 %.
- La exposición es baja (3-12 %), por eso el DD es bajo. No es que prediga;
  es que está flat mucho tiempo.
- En 2022 y 2018 pierde poco, pero no gana; el edge es defensivo, no alpha.
- Costos 10 bps incluidos; sin slippage adicional.

Reproducir: `make stress-test`.
Salida: `research/out/stress_test.json`.

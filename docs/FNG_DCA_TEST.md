# DCA con Fear & Greed (fallido como estrategia de crecimiento)

Fecha: 2026-11-18. Datos: BTC/USDT 1d + Fear & Greed.
Periodo: 2018-02-01 → 2026-11-18. Presupuesto: 10.000 USD.
Fee: 0,1 % por compra/venta.

Regla: revisión semanal; si F&G ≤ umbral de miedo, compra 1/451 del presupuesto;
si F&G ≥ umbral de avaricia, vende todo el BTC. El resto queda en cash.
No hay apalancamiento.

| Estrategia | Valor final | ROI | CAGR | Max DD | Compras | Ventas | Invertido | Cash final |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FNG DCA 20/80 | 11.229 | 12,3 % | 1,3 % | -1,5 % | 70 | 5 | 1.522 | 10.843 |
| FNG DCA 15/85 | 10.691 | 6,9 % | 0,8 % | -1,0 % | 37 | 3 | 804 | 10.393 |
| FNG DCA 25/75 | 10.961 | 9,6 % | 1,0 % | -2,3 % | 106 | 7 | 2.304 | 10.420 |
| DCA semanal | 38.483 | 284,8 % | 16,6 % | -66,5 % | — | — | — | 0 |
| Buy & hold | 68.302 | 583,0 % | 24,4 % | -76,6 % | — | — | — | 0 |

## Lectura

- El miedo extremo es **raro**: solo se invirtió 8-23 % del presupuesto.
  El 77-92 % del capital quedó en cash. Eso explica el bajo retorno.
- El timing no fue malo sobre el capital invertido: 20/80 generó ~80 % sobre
  lo invertido. Pero el tamaño fue demasiado pequeño para mover el portafolio.
- El drawdown es bajo (-1 a -2 %) porque **casi todo era cash**, no porque la
  estrategia sea robusta.
- Comprar solo en miedo extremo y vender solo en avaricia extrema pierde el
  grueso de la tendencia alcista. Es cash drag, no alpha.
- No se promueve. Si se quiere explorar, la estructura correcta sería
  **DCA base + boost en miedo**, no esperar a tener todo en cash.
- No cambia el paper ni la posición actual.

## Reproducir

```bash
make fng-dca
```

Salida: `research/out/fng_dca_summary.csv`.

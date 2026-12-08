# DCA mensual BTC — 10 años

Fecha: 2026-12-08. BTC-USD diario (Yahoo), 2016-12-01 → 2026-12-08.
Compra de **100 USD** el primer día hábil de cada mes, spot, sin ventas.
Fee 0,1 % por compra. Sin impuestos ni slippage.

| Métrica | DCA mensual |
|---|---:|
| Meses | 121 |
| Invertido | 12.100 USD |
| BTC acumulado | 1,4155 BTC |
| Costo promedio | **8.548 USD/BTC** |
| Precio final | 46.333 |
| Valor final | **65.585 USD** |
| Ganancia | 53.485 USD |
| ROI | **442 %** |
| XIRR | **31,8 %** |
| Max DD de BTC | **-83,4 %** |

## Lump sum comparable

Invertir los 12.100 USD completos al inicio (dic-2016, ~756 USD/BTC):

- Valor final: **740.078 USD**
- ROI: **6.016 %**

## Lectura

- DCA convierte 12.100 USD en 65.585 USD; XIRR 31,8 %. Es un buen resultado,
  pero es **beta de BTC en una ventana excepcional** (precio inicial ~756).
- Lump sum gana muchísimo más porque invirtió todo en el mínimo de 2016.
  Con otro inicio (2018, 2021), el resultado cambia por completo.
- DCA reduce el riesgo de entrar todo en el peor día, pero **no elimina el
  drawdown**: BTC cayó -83,4 % en el camino.
- No es alpha ni edge; es acumulación. No garantiza 31,8 % futuro.
- El costo promedio 8.548 vs precio final 46.333 muestra el beneficio de comprar
  durante bear markets.
- Sin ventas, sin rebalanceo, sin apalancamiento.

## Reproducir

```bash
make dca-monthly
```

Salida: `research/out/dca_monthly_10y.json`.

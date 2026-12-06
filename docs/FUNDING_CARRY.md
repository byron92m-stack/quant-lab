# Funding / basis carry — investigación

Fecha: 2026-11-19. Datos: Binance BTCUSDT perpetual funding, 2019-09-10 →
2026-11-19 (7.883 pagos cada 8 h). Spot/perp 8 h para basis.

No es una estrategia direccional. Es un carry estructural: long spot + short
perp, cobrando funding cuando es positivo. No es libre de riesgo.

## Funding

| Métrica | Valor |
|---|---:|
| Media por 8 h | 1,04 bp |
| Mediana por 8 h | 0,93 bp |
| Anualizado media | 11,42 % |
| Anualizado mediana | 10,17 % |
| Pagos positivos | 85,8 % |
| Pagos negativos | 14,2 % |
| Acumulado 2019-2026 | 82,2 % |
| Max DD funding-only | -1,39 % |
| Últimos 30d anualizado | 7,03 % |
| Últimos 90d anualizado | 6,02 % |
| 2026 YTD anualizado | 3,35 % |
| Rolling 30d mínimo | -15,96 % |
| Rolling 30d máximo | 93,80 % |

El 11,4 % es **sobre el notional del perp**, no sobre el capital total y no
incluye fees, basis, margen ni liquidación. El Sharpe “funding-only” no es un
Sharpe realista.

## Capital y neto aproximado

- Spot: 1,00 de notional.
- Short perp a 3x: margen 0,333; capital total 1,333.
- Rendimiento medio sobre capital: **~8,6 %**; con funding actual ~5,3 %.
- Fees de ida y vuelta: ~30 bp; rebalanceos y funding negativo se suman.
- A 2x el retorno baja; a 5x sube el retorno pero también el riesgo de
  liquidación y de margin call.

## Basis

| Métrica | Valor |
|---|---:|
| Media | -1,61 bp |
| Mediana | -3,84 bp |
| P5 | -6,56 bp |
| P95 | +9,25 bp |
| Basis positivo | 25,8 % |
| Último | -4,14 bp |
| Correlación con funding | 0,597 |

El perp suele cotizar con **descuento** (basis negativa) en 2022-2026. Un short
perp comprado con descuento puede perder si el descuento se cierra; el funding
positivo suele compensar, pero no siempre. Basis y funding no son independientes.

## Riesgos

- Funding negativo: 14 % de los pagos; rolling 30d llegó a -16 % anualizado.
- Basis adversa y margin calls; usar bajo apalancamiento y colchón.
- Riesgo de exchange, custodia y stablecoin.
- Liquidación del short perp si BTC sube fuerte y no hay margen.
- Fees, rebalanceo, slippage y capacidad.
- Regulatorio, contable y fiscal.
- No es un edge direccional; es un negocio de carry/operaciones.

## Conclusión

Es el único camino con un edge estructural plausible de los que probamos, pero
está comprimido: 2026 YTD 3,35 %, últimos 90d 6,02 %. Yo lo llevaría a un
**simulador/paper con spot + perp, 2-3x, fees y margen**, no a live. No es una
estrategia de Freqtrade; requiere un executor separado.

## Reproducir

```bash
make funding
```

Salida: `research/out/funding.json`.

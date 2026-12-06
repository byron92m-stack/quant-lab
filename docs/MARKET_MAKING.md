# Market making — investigación

Fecha: 2026-11-19. Snapshot de libro BTCUSDT.

## Snapshot

| Mercado | Spread | Top bid | Top ask | Profundidad bid 5 bp |
|---|---:|---:|---:|---:|
| Spot | 0,0016 bp | 5,13 BTC | 0,23 BTC | 0,82 M USD |
| Perp | 0,016 bp | 6,32 BTC | 2,15 BTC | 0,56 M USD |

Fees de referencia Binance VIP0: spot maker 10 bp; futuros maker 2 bp,
taker 5 bp. Confirmar con la cuenta; los rebates requieren volumen.

## Economía

Market making gana `spread capturado - fees - adverse selection - inventario`.
Con spread de 0,0016 bp en spot y fee maker de 10 bp, el spread es ~6.000 veces
menor que la fee. En perp, el spread es ~125 veces menor que la fee maker.

No hay edge retail en BTCUSDT ni siquiera antes de selección adversa,
inventario, latencia y cancelaciones. Los que operan este negocio tienen
rebates, colocation, baja latencia, modelos de microestructura y capital.

## Qué haría falta para investigarlo en serio

- Datos L2 históricos (data.binance.vision) y un simulador de cola.
- Fee tier con rebates, no VIP0.
- Latencia baja y gestión de inventario.
- Modelo de adverse selection y toxicidad de flujo.
- Infraestructura 24/7 y reconciliación.

No es una estrategia de Freqtrade. En este laboratorio no es viable.

## Conclusión

**No perseguir market making en BTCUSDT con fees retail.** Si en el futuro
quieres explorarlo, sería en otro mercado/venue con spreads más anchos y datos
propios, asumiendo que es un negocio de infraestructura, no un bot de indicadores.

Salida: `research/out/market_making.json` (`make market-making`).

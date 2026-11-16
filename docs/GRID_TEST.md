# Experimento grid / dip-buy (fallido)

Fecha: 2026-11-16.
Datos: BTC/USDT, 2024-01-01 → 2026-11-16.
Costos: 0.1 % por lado, protecciones activas (`CooldownPeriod`).
Reglas base: compra si el cierre cae bajo el máximo de la ventana; take profit fijo;
stoploss fijo. La variante `Trend` exige además cierre > SMA200.

## Versión rápida (1h) — histórica

Ventana 24 h, dip 2 %, take profit 1.5 %, stoploss -5 %, cooldown 12 velas.

| Estrategia | Trades | Win % | Retorno | Max DD | Wallet underwater | Sharpe wallet |
|---|---:|---:|---:|---:|---:|---:|
| GridDipStrategy | 368 | 73.4 | -69.59 % | 75.70 % | 75.82 % | -1.15 |
| GridDipTrendStrategy | 180 | 75.6 | -27.13 % | 52.86 % | 54.50 % | -0.38 |

## Versión lenta (4h) — actual

Ventana 7 días, dip 5 %, take profit 4 %, stoploss -8 %, cooldown 12 velas (48 h).

| Estrategia | Trades | Win % | Retorno | Max DD | Wallet underwater | Sharpe wallet |
|---|---:|---:|---:|---:|---:|---:|
| GridDipStrategy | 86 | 65.1 | -30.26 % | 47.01 % | 49.17 % | -0.25 |
| GridDipTrendStrategy | 35 | 60.0 | -30.77 % | 44.80 % | 47.07 % | -0.51 |

## Lectura

- Bajar la frecuencia redujo los trades ~4x, pero **no arregló la expectancy**:
  ambas versiones lentas siguen perdiendo ~30 % con 45-49 % underwater.
- El problema no era solo la velocidad: un dip-buy long-only con stoploss ajustado
  **no es un grid**. El stop convierte drawdowns temporales en pérdidas realizadas,
  y en tendencia bajista sigue comprando el cuchillo.
- El filtro SMA200 no ayuda lo suficiente: menos trades, pero peor Sharpe.
- No se pasa a paper ni a live. El paper actual VT7.5 está en cash y evitó la caída.

## Reproducir la versión lenta

```bash
docker compose run --rm freqtrade backtesting \
  --config /freqtrade/config/freqtrade-grid-paper.json \
  --strategy-list GridDipStrategy GridDipTrendStrategy \
  --timerange 20240101- --enable-protections
```

## Si se quiere un grid de verdad

- Usar un motor específico (Hummingbot) con detección de rango, múltiples niveles de
  compra/venta, límite de inventario, stop catastrófico y cuenta separada.
- O añadir un filtro de régimen (ADX bajo/rango) y probarlo solo en research.
- No en el paper actual.

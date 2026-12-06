# Downside BTC — análisis condicional

Fecha: 2026-11-18 (cierre diario). Precio: **63.068 USD**.
Datos: Binance BTC/USDT 1d hasta 2026-11-18. Fear & Greed hasta 2026-11-19.

No es una predicción. Es la distribución histórica de caídas desde estados
similares. La muestra es chica y los días analógicos se solapan.

## Estado actual

- Precio: 63.068 USD.
- ATH: 124.658 USD (2025-10-06); drawdown: **-49,4 %**.
- Fear & Greed: **11 / Extreme Fear**.
- RSI(14): **21,6**.
- Volatilidad realizada 30d: **44,3 % anualizada**.
- Precio bajo SMA50 (78.669) y SMA200 (72.777).
- Soporte inmediato: **62.006** (mínimo 20d/60d).
- Siguiente soporte: **57.800** (mínimo 200d).
- Zona psicológica: **50.000**.

## Análogos históricos

Filtro: `F&G <= 20`, `close < SMA200`, `drawdown <= -30 %`, `RSI <= 35`.
151 días, agrupados a 1 muestra cada 30 días = **18 clusters**.
Para cada cluster se mide el peor drawdown intradía hacia adelante.

| Horizonte | n | DD mediana | DD p10 | Precio mediana | Precio p10 | P(DD > 30 %) |
|---|---:|---:|---:|---:|---:|---:|
| 7d | 17 | -8,0 % | -30,8 % | 58.044 | 43.674 | 11,8 % |
| 30d | 17 | -11,5 % | -32,8 % | 55.838 | 42.353 | 17,6 % |
| 90d | 17 | -21,7 % | -39,5 % | 49.413 | 38.153 | 29,4 % |
| 180d | 16 | -42,1 % | -52,7 % | 36.509 | 29.831 | 75,0 % |

Filtro más profundo (`DD <= -40 %`, `RSI <= 30`): 12 clusters.

| Horizonte | n | DD mediana | DD p10 | Precio mediana | Precio p10 |
|---|---:|---:|---:|---:|---:|
| 7d | 11 | -11,2 % | -21,6 % | 55.988 | 49.424 |
| 30d | 11 | -11,9 % | -21,6 % | 55.535 | 49.423 |
| 90d | 11 | -20,2 % | -32,3 % | 50.330 | 42.707 |
| 180d | 10 | -36,9 % | -51,8 % | 39.830 | 30.403 |

## Bandas de volatilidad

Con vol 30d de 44,3 % anualizada:

| Horizonte | 1σ | 2σ | 3σ | p5 | p1 |
|---|---:|---:|---:|---:|---:|
| 7d | 59.318 | 55.791 | 52.474 | 57.019 | 54.686 |
| 30d | 55.552 | 48.931 | 43.100 | 51.187 | 46.946 |
| 90d | 50.624 | 40.635 | 32.617 | 43.934 | 37.822 |
| 180d | 46.218 | 33.870 | 24.821 | 37.823 | 30.603 |

## Lectura

- **Corto plazo**: 62.006 y 57.800 son los primeros soportes. Si se pierden,
  la zona 50.000–42.000 aparece en el tail de 30 días.
- **3 meses**: la mediana analógica es ~49.400; el p10 ~38.200. La banda 2σ
  de 90d está en ~40.600.
- **6 meses**: la mediana analógica es ~36.500–39.800; el p10 ~30.000.
  Es un escenario de bear profundo, no el caso base.
- El mercado está oversold y en miedo extremo, pero eso no garantiza suelo:
  en 7d la mediana fue -1,2 %, con p75 +5,4 % y p90 +15,3 % (rebotes posibles).
- Históricamente los bears de BTC han llegado a -83,5 % (2018) y -77,1 % (2022)
  desde ATH; el actual es -49,4 %. “Muy abajo” no es lo mismo que “suelo”.
- La muestra es pequeña (17/16 clusters) y está condicionada por el régimen
  actual; no incorpora macro, ETF flows ni liquidez.

## Para arriba

Ver `docs/UPSIDE.md` para los rebotes condicionales con los mismos análogos.

## Reproducir

```bash
make downside
```

Salida: `research/out/downside.json`.

# Upside BTC — los mismos análogos

Fecha: 2026-11-18. Precio: **63.068 USD**.
Mismos análogos que `docs/DOWNSIDE.md`: F&G ≤ 20, precio < SMA200,
drawdown ≤ -30 %, RSI ≤ 35; 18 clusters, 30 días de separación.

“MFE” = excursión favorable máxima (máximo intradía antes del horizonte).
No es una predicción ni una señal de compra.

## Rebotes históricos

| Horizonte | n | MFE mediana | MFE p75 | MFE p90 | Precio mediano | Precio p90 | P(MFE ≥ 20 %) | P(ret > 0) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 7d | 17 | +6,1 % | +8,0 % | +18,8 % | 66.892 | 74.922 | 11,8 % | 47,1 % |
| 30d | 17 | +8,0 % | +28,6 % | +40,6 % | 68.116 | 88.684 | 29,4 % | 47,1 % |
| 90d | 17 | +27,0 % | +30,9 % | +44,7 % | 80.114 | 91.261 | 58,8 % | 47,1 % |
| 180d | 16 | +30,3 % | +48,1 % | +82,4 % | 82.193 | 115.009 | 62,5 % | 31,2 % |

Probabilidades de MFE:

- 30d: ≥10 % 41,2 %, ≥30 % 17,6 %, ≥50 % 5,9 %.
- 90d: ≥10 % 76,5 %, ≥30 % 35,3 %, ≥50 % 5,9 %.
- 180d: ≥10 % 81,2 %, ≥30 % 56,2 %, ≥50 % 25,0 %.

## Resistencias

- **72.777** — SMA200 (+15,4 %).
- **78.669** — SMA50 (+24,7 %).
- **87.396** — máximo de 200d (+38,6 %).
- **124.658** — ATH (+97,7 %).

## Lectura

- **Rebote corto:** 7d mediana +6,1 % (66,9k); p90 +18,8 % (74,9k).
  Un rebote rápido es plausible, pero la mediana terminal a 7d sigue en -1,2 %.
- **1 mes:** MFE mediana +8,0 % (68,1k); p90 +40,6 % (88,7k).
  El 29 % de los análogos tocó +20 % o más.
- **3 meses:** MFE mediana +27,0 % (80,1k); p90 +44,7 % (91,3k).
  Es el típico rally de bear: fuerte, pero no necesariamente sostenido.
- **6 meses:** MFE mediana +30,3 % (82,2k); p90 +82,4 % (115,0k).
  Aun así, el retorno terminal mediano a 180d es **-13,9 %**: los rebotes
  pueden fallar.
- Para el sistema actual, la señal de mejora no es el rebote: es recuperar
  **SMA50 (~78,7k)** con el filtro de volatilidad. Mientras esté debajo, sigue
  flat por diseño.
- Muestra chica y condicionada a un bear; no incorpora macro/ETF flows.

## Reproducir

```bash
make downside
```

Salida: `research/out/downside.json`.

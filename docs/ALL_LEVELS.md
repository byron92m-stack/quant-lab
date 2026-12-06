# Niveles BTC de 0 al máximo

Fecha: 2026-12-06. Precio: **43.078,71**. ATR(14): **3.887,63**.
Máximo histórico: **126.199,63**.

Volume Profile aproximado desde OHLCV 1h. Ventanas: **all** (2017-2026)
para 0-15k, **5y** para 15-35k, **3y** para ≥35k. Los porcentajes de volumen
no son directamente comparables entre ventanas.

`Tipo`: soporte, pivot (contiene el precio) o resistencia.
`ATR`: distancia absoluta al centro / ATR.
`Conf`: volumen ≥1 % + swing + nivel redondo + ≤4 ATR (0-4, no probabilidad).

| Zona | Tipo | Centro | Dist. | ATR | Swings | Últ. swing | Vol | Ventana | Conf |
|---|---|---:|---:|---:|---:|---|---:|---|---:|
| 125-126.2k | resistance | 125,600 | +191.6% | 21.23 | 1 | 2025-10-06 | 0.08% | 3y | 2 |
| 120-125k | resistance | 122,500 | +184.4% | 20.43 | 2 | 2025-08-14 | 1.01% | 3y | 3 |
| 115-120k | resistance | 117,500 | +172.8% | 19.14 | 0 | — | 2.57% | 3y | 2 |
| 110-115k | resistance | 112,500 | +161.1% | 17.86 | 1 | 2025-05-22 | 3.66% | 3y | 3 |
| 105-110k | resistance | 107,500 | +149.5% | 16.57 | 2 | 2025-01-20 | 5.02% | 3y | 3 |
| 100-105k | resistance | 102,500 | +137.9% | 15.28 | 0 | — | 4.91% | 3y | 2 |
| 95-100k | resistance | 97,500 | +126.3% | 14.00 | 1 | 2026-01-14 | 7.27% | 3y | 2 |
| 90-95k | resistance | 92,500 | +114.7% | 12.71 | 1 | 2025-12-09 | 6.95% | 3y | 2 |
| 85-90k | resistance | 87,500 | +103.1% | 11.43 | 1 | 2026-09-21 | 6.99% | 3y | 2 |
| 80-85k | resistance | 82,500 | +91.5% | 10.14 | 1 | 2026-05-06 | 6.30% | 3y | 2 |
| 75-80k | resistance | 77,500 | +79.9% | 8.85 | 1 | 2026-03-17 | 6.39% | 3y | 2 |
| 70-75k | resistance | 72,500 | +68.3% | 7.57 | 4 | 2024-07-29 | 8.36% | 3y | 2 |
| 65-70k | resistance | 67,500 | +56.7% | 6.28 | 3 | 2026-07-21 | 15.85% | 3y | 2 |
| 60-65k | resistance | 62,500 | +45.1% | 5.00 | 3 | 2024-08-25 | 17.61% | 3y | 2 |
| 55-60k | resistance | 57,500 | +33.5% | 3.71 | 1 | 2021-05-10 | 7.53% | 3y | 3 |
| 50-55k | resistance | 52,500 | +21.9% | 2.42 | 2 | 2021-12-27 | 3.31% | 3y | 3 |
| 45-50k | resistance | 47,500 | +10.3% | 1.14 | 3 | 2024-01-11 | 2.99% | 3y | 3 |
| 40-45k | pivot | 42,500 | -1.3% | 0.15 | 5 | 2026-12-05 | 8.44% | 3y | 3 |
| 35-40k | support | 37,500 | -13.0% | 1.43 | 2 | 2024-01-23 | 0.55% | 3y | 2 |
| 30-35k | support | 32,500 | -24.6% | 2.72 | 3 | 2022-02-24 | 3.38% | 5y | 3 |
| 25-30k | support | 27,500 | -36.2% | 4.01 | 6 | 2023-08-17 | 14.29% | 5y | 2 |
| 20-25k | support | 22,500 | -47.8% | 5.29 | 3 | 2023-09-11 | 33.72% | 5y | 2 |
| 15-20k | support | 17,500 | -59.4% | 6.58 | 5 | 2023-03-10 | 33.35% | 5y | 2 |
| 10-15k | support | 12,500 | -71.0% | 7.87 | 0 | — | 10.49% | all | 1 |
| 5-10k | support | 7,500 | -82.6% | 9.15 | 14 | 2020-09-05 | 17.66% | all | 2 |
| 0-5k | support | 2,500 | -94.2% | 10.44 | 5 | 2020-03-13 | 3.36% | all | 2 |

## Lectura

- **40–45k** es el pivot actual: 8,44 % del volumen de 3y y 5 swings.
- **45–50k** es la primera resistencia; **50–55k** y **55–60k** añaden
  confluencia. **60–70k** es la gran oferta (POC de 3y ~63,5k).
- **70–75k** tiene 8,36 % de volumen y 4 swings; **75–100k** tiene volumen
  pero está a 9–15 ATR.
- Debajo: **35–40k** tiene poco volumen (0,55 %); **30–35k** es el primer
  nodo relevante; **25–30k** y **20–25k** son nodos fuertes de 5y.
- **15–20k**, **10–15k**, **5–10k** y **0–5k** son contexto histórico; el
  perfil all-history muestra valor en 5–10k (17,66 %) y 20–25k (33,72 % 5y).
- Con ATR ~3.900, 45–50k está a 1,1 ATR y 60–65k a 5 ATR. Son zonas, no
  precios exactos.

## Reproducir

```bash
make all-levels
```

Salida: `research/out/all_levels.csv`.

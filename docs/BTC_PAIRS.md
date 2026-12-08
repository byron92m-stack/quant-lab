# BTC vs un solo activo — pares (escala completa 0–100 %)

Fecha: 2026-12-08. 2018-01-02 → 2026-12-07. Rebalanceo mensual, 10 bps.
Peso de BTC 0–100 % en pasos de 10 %; el resto en un solo activo.
Train ≤2024; holdout 2025-26.

## Relaciones

| Par | Correlación full | Rolling 60d | Rolling 252d |
|---|---:|---:|---:|
| BTC-GLD | 0,132 | 0,137 | 0,133 |
| BTC-TLT | -0,028 | -0,010 | -0,015 |
| BTC-SHY | 0,026 | 0,012 | 0,015 |
| BTC-SPY | 0,299 | 0,275 | 0,297 |

## BTC + GLD

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 % | 12,1 % | 17,3 % | 0,75 | -34,9 % | 0,35 | **0,86** | -34,9 % |
| 10 % | 14,5 % | 17,6 % | **0,86** | -34,1 % | 0,43 | 0,71 | -34,1 % |
| 20 % | 16,5 % | 20,0 % | **0,86** | **-33,5 %** | **0,49** | 0,53 | -33,5 % |
| 30 % | 17,9 % | 23,9 % | 0,81 | -37,6 % | 0,48 | 0,33 | -34,2 % |
| 40 % | 18,9 % | 28,6 % | 0,75 | -46,1 % | 0,41 | 0,13 | -36,0 % |
| 50 % | **19,4 %** | 33,9 % | 0,70 | -53,8 % | 0,36 | -0,06 | -38,3 % |
| 60 % | **19,4 %** | 39,5 % | 0,65 | -60,7 % | 0,32 | -0,21 | -43,8 % |
| 70 % | 18,8 % | 45,3 % | 0,61 | -66,8 % | 0,28 | -0,34 | -49,1 % |
| 80 % | 17,7 % | 51,3 % | 0,58 | -72,2 % | 0,25 | -0,45 | -54,2 % |
| 90 % | 16,1 % | 57,4 % | 0,55 | -76,9 % | 0,21 | -0,53 | -59,0 % |
| 100 % | 14,0 % | 63,7 % | 0,53 | -81,0 % | 0,17 | -0,60 | -63,5 % |

## BTC + SPY

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 % | 13,4 % | 19,1 % | 0,75 | -33,7 % | 0,40 | **0,76** | -18,8 % |
| 10 % | 15,4 % | 20,0 % | **0,82** | -34,0 % | 0,45 | 0,53 | -19,1 % |
| 20 % | 17,0 % | 22,6 % | 0,81 | **-35,3 %** | **0,48** | 0,30 | -19,8 % |
| 30 % | 18,2 % | 26,4 % | 0,77 | -42,0 % | 0,43 | 0,09 | -20,7 % |
| 40 % | 18,9 % | 30,9 % | 0,72 | -48,4 % | 0,39 | -0,08 | -26,6 % |
| 50 % | **19,2 %** | 35,8 % | 0,67 | -54,3 % | 0,35 | -0,22 | -34,1 % |
| 60 % | 19,1 % | 41,1 % | 0,63 | -60,2 % | 0,32 | -0,33 | -41,1 % |
| 70 % | 18,5 % | 46,5 % | 0,60 | -66,5 % | 0,28 | -0,42 | -47,4 % |
| 80 % | 17,5 % | 52,1 % | 0,57 | -72,0 % | 0,24 | -0,49 | -53,3 % |
| 90 % | 16,0 % | 57,9 % | 0,55 | -76,8 % | 0,21 | -0,55 | -58,6 % |
| 100 % | 14,0 % | 63,7 % | 0,53 | -81,0 % | 0,17 | -0,60 | -63,5 % |

## BTC + TLT

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 % | -2,0 % | 15,3 % | -0,06 | -48,4 % | -0,04 | 0,07 | -12,5 % |
| 10 % | 1,5 % | 15,1 % | 0,18 | -42,6 % | 0,04 | -0,15 | -13,8 % |
| 20 % | 4,7 % | 17,5 % | 0,35 | -45,7 % | 0,10 | -0,33 | -19,5 % |
| 30 % | 7,6 % | 21,8 % | 0,44 | -50,3 % | 0,15 | -0,44 | -25,5 % |
| 40 % | 9,9 % | 26,9 % | 0,49 | -54,6 % | 0,18 | -0,50 | -31,8 % |
| 50 % | 11,9 % | 32,5 % | 0,51 | -58,8 % | 0,20 | -0,53 | -37,9 % |
| 60 % | 13,3 % | 38,4 % | 0,52 | -62,7 % | 0,21 | -0,55 | -43,6 % |
| 70 % | 14,3 % | 44,5 % | 0,53 | -66,5 % | 0,21 | -0,57 | -49,1 % |
| 80 % | 14,7 % | 50,8 % | 0,53 | -71,9 % | 0,21 | -0,58 | -54,2 % |
| 90 % | 14,7 % | 57,2 % | 0,53 | -76,8 % | 0,19 | -0,59 | -59,0 % |
| 100 % | 14,0 % | 63,7 % | 0,53 | -81,0 % | 0,17 | -0,60 | -63,5 % |

## BTC + SHY

| BTC | CAGR | Vol | Sharpe | DD | Calmar | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 % | 1,9 % | 1,7 % | **1,14** | **-5,7 %** | 0,33 | **2,02** | **-0,9 %** |
| 10 % | 5,1 % | 6,6 % | 0,79 | -15,7 % | 0,33 | 0,07 | -6,5 % |
| 20 % | 8,0 % | 12,9 % | 0,66 | -25,4 % | 0,31 | -0,29 | -14,6 % |
| 30 % | 10,4 % | 19,2 % | 0,61 | -34,3 % | 0,30 | -0,42 | -22,2 % |
| 40 % | 12,4 % | 25,5 % | 0,59 | -43,7 % | 0,28 | -0,48 | -29,4 % |
| 50 % | 13,9 % | 31,8 % | 0,57 | -52,1 % | 0,27 | -0,52 | -36,2 % |
| 60 % | 14,9 % | 38,1 % | 0,56 | -59,5 % | 0,25 | -0,54 | -42,5 % |
| 70 % | **15,5 %** | 44,4 % | 0,55 | -66,1 % | 0,23 | -0,56 | -48,3 % |
| 80 % | **15,5 %** | 50,8 % | 0,54 | -71,8 % | 0,22 | -0,58 | -53,8 % |
| 90 % | 15,0 % | 57,2 % | 0,54 | -76,7 % | 0,20 | -0,59 | -58,9 % |
| 100 % | 14,0 % | 63,7 % | 0,53 | -81,0 % | 0,17 | -0,60 | -63,5 % |

## Lectura

- **El CAGR máximo no está en 100 % BTC.** Con GLD el pico es 50–60 % BTC (19,4 %);
  con SPY, 50 % (19,2 %); con SHY, 70–80 % (15,5 %). 100 % BTC queda en 14,0 %.
  Diversificar no solo baja el DD: también sube el retorno compuesto.
- **El Sharpe máximo sí está en BTC bajo:** GLD 10–20 % (0,86), SPY 10–20 % (0,81–0,82).
  A partir de ahí el Sharpe cae de forma monótona.
- **Trade-off central (BTC+GLD):**
  - 10–20 % BTC → CAGR 14,5–16,5 %, DD ~-34 %, Sharpe 0,86.
  - 40 % BTC → CAGR 18,9 %, DD -46 %, holdout 0,13.
  - 60 % BTC → CAGR 19,4 %, DD -61 %, holdout -0,21.
- **GLD vs SPY:** GLD da mejor Sharpe y holdout con el mismo DD; SPY da algo más de CAGR
  pero más correlación (0,30) y holdout que se deteriora antes.
- **BTC+TLT no sirve en esta muestra:** TLT solo hizo -2,0 % CAGR con -48 % DD (shock de tasas 2022).
  La correlación negativa no compensa un activo que perdió dinero.
- **BTC+SHY:** mejor Sharpe/DD absoluto (1,14 / -5,7 % sin BTC), pero retorno 1,9 %.
  Solo tiene sentido como colchón de cola, no como motor. Con 10 % BTC sube a 5,1 % y DD -15,7 %.
- **Holdout 2025-26 favorece 0 % BTC en todos los pares:** el crash castiga cualquier exposición.
  Es una muestra corta y muy adversa; no invalida el full sample, pero exige prudencia.
- **Conclusión:** para reducir DD sin perder mucho CAGR, **10–30 % BTC + GLD** es la mejor zona.
  Para máximo CAGR puro (aceptando -45/-60 % DD), **40–60 % BTC + GLD/SPY**.
  100 % BTC no es óptimo ni en retorno ni en riesgo.

## Próximo paso

Tríos con los dos mejores socios: **BTC+GLD+SHY** (retorno + hedge de cola) y
**BTC+GLD+SPY** (más retorno). Añadir un tercer activo solo si mejora el Calmar/Sharpe
de forma clara frente a BTC+GLD.

## Reproducir

```bash
make btc-pairs
```

Salida: `research/out/btc_pairs_report.json`.

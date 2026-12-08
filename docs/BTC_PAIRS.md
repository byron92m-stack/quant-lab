# BTC vs un solo activo — pares

Fecha: 2026-12-08. 2018-01-02 → 2026-12-07. Rebalanceo mensual, 10 bps.
Pesos BTC 0–100 %; el resto en un solo activo. Train ≤2024; holdout 2025-26.

## Relaciones

| Par | Correlación full | Rolling 60d | Rolling 252d |
|---|---:|---:|---:|
| BTC-GLD | 0,132 | 0,137 | 0,133 |
| BTC-TLT | -0,028 | -0,010 | -0,015 |
| BTC-SHY | 0,026 | 0,012 | 0,015 |
| BTC-SPY | 0,299 | 0,275 | 0,297 |

## Resultados por par

### BTC + GLD

| BTC | CAGR | Vol | Sharpe | DD | Holdout Sharpe |
|---:|---:|---:|---:|---:|---:|
| 0 % | 12,1 % | 17,3 % | 0,75 | -34,9 % | 0,86 |
| 10 % | 14,5 % | 17,6 % | **0,86** | -34,1 % | 0,71 |
| 20 % | **16,5 %** | 20,0 % | **0,86** | **-33,5 %** | 0,53 |
| 40 % | 18,9 % | 28,6 % | 0,75 | -46,1 % | 0,13 |
| 100 % | 14,0 % | 63,7 % | 0,53 | -81,0 % | -0,60 |

### BTC + SPY

| BTC | CAGR | Vol | Sharpe | DD | Holdout Sharpe |
|---:|---:|---:|---:|---:|---:|
| 0 % | 13,4 % | 19,1 % | 0,75 | -33,7 % | 0,76 |
| 10 % | 15,4 % | 20,0 % | 0,82 | -34,0 % | 0,53 |
| 20 % | **17,0 %** | 22,6 % | 0,81 | **-35,3 %** | 0,30 |
| 40 % | 18,9 % | 30,9 % | 0,72 | -48,4 % | -0,08 |
| 100 % | 14,0 % | 63,7 % | 0,53 | -81,0 % | -0,60 |

### BTC + TLT

| BTC | CAGR | Sharpe | DD |
|---:|---:|---:|---:|
| 0 % | -2,0 % | -0,06 | -48,4 % |
| 20 % | 4,7 % | 0,35 | -45,7 % |
| 50 % | 11,9 % | 0,51 | -58,8 % |
| 100 % | 14,0 % | 0,53 | -81,0 % |

### BTC + SHY

| BTC | CAGR | Sharpe | DD | Holdout Sharpe |
|---:|---:|---:|---:|---:|
| 0 % | 1,9 % | **1,14** | -5,7 % | **2,02** |
| 10 % | 5,1 % | 0,79 | -15,7 % | 0,07 |
| 20 % | 8,0 % | 0,66 | -25,4 % | -0,29 |
| 100 % | 14,0 % | 0,53 | -81,0 % | -0,60 |

## Lectura

- **BTC+GLD** y **BTC+SPY** son los mejores pares: 10–20 % BTC baja el DD a ~-34 % y sube CAGR a 14,5–17 %.
- GLD tiene menor correlación (0,13) y DD similar; SPY tiene más retorno pero correlación 0,30.
- **BTC+TLT no funciona** en esta muestra: TLT tuvo -48 % DD por tasas; baja correlación no compensa.
- **BTC+SHY** es el mejor hedge de cola (DD -5,7 % si 100 % SHY), pero el retorno es 1,9 %; con 10 % BTC sube a 5,1 % y DD -15,7 %.
- Ningún par es “óptimo” único; 10–20 % BTC con GLD/SPY es el mejor compromiso retorno/DD.
- Próximo paso: tríos **BTC+GLD+SPY** y **BTC+GLD+SHY**; luego TLT solo si cambia el régimen de tasas.

## Reproducir

```bash
make btc-pairs
```

Salida: `research/out/btc_pairs_report.json`.

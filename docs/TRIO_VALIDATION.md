# Validación del trío 20/50/30 (BTC/GLD/SPY)

Fecha: 2026-12-08. Datos 2018-01-02 → 2026-12-07. Rebalanceo mensual, 10 bps.
Candidato: **BTC 20 % / GLD 50 % / SPY 30 %**.

Objetivo declarado: DD ≤ 30 % con el mayor CAGR posible.

## Resultado base

| Periodo | CAGR | Vol | Sharpe | Max DD | Calmar |
|---|---:|---:|---:|---:|---:|
| Full 2018-2026 | **17,0 %** | 18,8 % | **0,93** | **-29,8 %** | 0,57 |
| Holdout 2025-26 | 8,3 % | 19,5 % | 0,51 | -24,3 % | 0,34 |

El full confirma el 17 % / -30 %. El holdout ya avisa: **8,3 % y Sharpe 0,51**.

## 1. Rolling 3 años (12 ventanas, paso 6 meses)

- CAGR > 0: **100 % de las ventanas**.
- DD peor que -30 %: **0 % de las ventanas**; peor DD -29,8 %.
- CAGR mediana: **20,2 %**; rango 11,3 %–41,2 %.
- Sharpe mediana 1,02; rango 0,69–2,37.

Consistente en el tiempo, pero son ventanas solapadas in-sample.

## 2. Walk-forward (reselección anual, restricción DD ≤ 30 %)

Cada año se eligen pesos solo con datos pasados, maximizando CAGR sujeto a DD ≥ -30 %.

| Año test | Pesos elegidos | OOS CAGR | OOS Sharpe | OOS DD |
|---|---|---:|---:|---:|
| 2021 | BTC 20 / GLD 20 / SPY 60 | 33,6 % | 1,53 | -10,2 % |
| 2022 | BTC 20 / GLD 20 / SPY 60 | **-26,0 %** | -1,10 | -28,9 % |
| 2023 | BTC 20 / GLD 50 / SPY 30 | 40,2 % | 2,60 | -7,7 % |
| 2024 | BTC 20 / GLD 50 / SPY 30 | 45,1 % | 2,38 | -7,2 % |
| 2025 | BTC 20 / GLD 50 / SPY 30 | 34,8 % | 1,95 | -9,4 % |
| 2026 | BTC 20 / GLD 80 / SPY 0 | **-19,9 %** | -0,64 | **-33,5 %** |

| Estrategia (mismo OOS 2021-2026) | CAGR | Sharpe | DD |
|---|---:|---:|---:|
| **Pesos fijos 20/50/30** | **15,0 %** | **0,86** | **-29,8 %** |
| Reselección anual (WF) | 14,1 % | 0,75 | **-33,5 %** |
| 100 % BTC | 8,7 % | 0,43 | -76,6 % |
| 60/40 SPY-TLT | 4,6 % | 0,43 | -27,7 % |

**Hallazgo clave:** la reselección anual **empeoró** el resultado. En 2026 eligió 80 % oro
y rompió el -30 % (DD -33,5 %). Los pesos fijos batieron al optimizador. No conviene
re-optimizar cada año.

## 3. Bootstrap por bloques (1500 remuestreos)

| Bloque | CAGR p5 / p50 / p95 | Sharpe p5 / p50 / p95 | DD p5 / p50 / p95 |
|---|---|---|---|
| 21 días | 5,4 / 18,0 / 32,2 % | 0,36 / 0,95 / 1,56 | -48,7 / -30,1 / -20,0 % |
| 63 días | 4,1 / 17,8 / 33,3 % | 0,30 / 0,94 / 1,58 | -49,7 / -31,6 / -22,3 % |

Probabilidades:

| Evento | Bloque 21 | Bloque 63 |
|---|---:|---:|
| CAGR > 0 | 99 % | 98 % |
| CAGR > 10 % | 86 % | 82 % |
| Sharpe > 0,75 | 69 % | 70 % |
| **DD peor que -30 %** | **50 %** | **58 %** |
| **DD peor que -40 %** | **15 %** | **21 %** |

**Esto es lo importante:** el -29,8 % realizado es un punto, no una garantía. El bootstrap
dice que hay **~50-58 % de probabilidad de superar el -30 %** y **15-21 % de llegar a -40 %**.
La cola de CAGR es 4-5 % en el percentil 5.

## 4. Sensibilidad

### Pesos (full / holdout Sharpe)

| BTC | GLD | SPY | CAGR | Sharpe | DD | Hold. Sharpe |
|---:|---:|---:|---:|---:|---:|---:|
| 10 % | 50 % | 40 % | 15,4 % | 1,02 | -23,5 % | 0,76 |
| 15 % | 45 % | 40 % | 16,3 % | 0,98 | -27,1 % | 0,63 |
| **20 %** | **50 %** | **30 %** | **17,0 %** | **0,93** | **-29,8 %** | **0,51** |
| 25 % | 45 % | 30 % | 17,8 % | 0,88 | -33,9 % | 0,38 |
| 30 % | 40 % | 30 % | 18,4 % | 0,84 | -38,0 % | 0,25 |

Alrededor de 20/50/30 (±5 % en BTC y GLD) el resultado es estable: CAGR 16,9–17,1 %,
Sharpe 0,92–0,93, DD -29/-31 %. El resultado no depende de un peso exacto.

### Rebalanceo, costos e inicio

| Variante | CAGR | Sharpe | DD |
|---|---:|---:|---:|
| Mensual | 17,0 % | 0,93 | -29,8 % |
| **Trimestral** | **19,8 %** | **1,03** | -30,1 % |
| Costos 5 bps | 17,1 % | 0,94 | -29,7 % |
| Costos 30 bps | 16,9 % | 0,93 | -29,8 % |
| Inicio 2019 | 23,1 % | 1,19 | -29,8 % |
| Inicio 2020 | 20,9 % | 1,08 | -29,8 % |
| Inicio 2021 | 14,4 % | 0,84 | -29,8 % |

Costos irrelevantes (turnover bajo). Trimestral mejora, pero es un solo camino: no lo
tomaría como garantía. El CAGR depende del inicio; el DD siempre lo ancla 2022 (-29,8 %).

## Veredicto

**¿Se sostiene el 17 % con -30 %?** Parcialmente:

- **Sí en la muestra:** 100 % de ventanas rolling positivas, DD estable ~-30 %,
  robusto a pesos y costos.
- **No como promesa:** el bootstrap da ~50 % de probabilidad de romper -30 % y
  ~20 % de llegar a -40 %. El holdout 2025-26 rinde 8,3 %, no 17 %.
- **No re-optimizar:** la reselección anual hizo peor (14,1 % / -33,5 %) que los
  pesos fijos (15,0 % / -29,8 %).

## Recomendación

1. **Si -30 % es un límite duro**, el 20/50/30 está justo en el borde y el bootstrap
   lo rompe la mitad de las veces. Bajaría a **15/45/40** (DD -27 %, holdout 0,63)
   o **10/50/40** (DD -23 %, holdout 0,76).
2. **Planifica para -40 %**, no -30 %. Si no lo aguantas, reduce BTC.
3. **Fija los pesos y no los re-optimices** cada año; el walk-forward mostró que
   reseleccionar añade ruido.
4. **Espera 8-14 % forward**, no 17 %. El 17 % está cargado en 2018-2024.
5. **Rebalanceo mensual o trimestral**; costos no son el problema.

Conclusión: el 20/50/30 es un candidato **válido y robusto in-sample**, pero **no
garantiza -30 %**. Si tu restricción es firme, 15/45/40 es la versión honesta.

## Reproducir

```bash
make validate-trio
```

Salida: `research/out/trio_validation.json`.

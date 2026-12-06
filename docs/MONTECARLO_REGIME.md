# Monte Carlo condicionado por régimen

Fecha: 2026-12-06. Precio inicial: **43.078,71**.
5.000 paths, 90 días, moving-block bootstrap (bloque 20).

Régimen actual: **bear_highvol**.

Definición:
- Tendencia: `close > SMA200` = bull, si no bear.
- Volatilidad: `vol30` sobre el percentil 60 expansivo (sin lookahead) = highvol.
- Régimen usado para el retorno del día siguiente (`regime.shift(1)`).
- Historia en el régimen actual: **307 días** de 3.115.

## BTC condicional vs incondicional

| Métrica | Bear/highvol | Todos |
|---|---:|---:|
| Precio p5 | **32.793** | 26.952 |
| Precio mediana | **48.904** | 46.002 |
| Precio p95 | 83.180 | 77.257 |
| Max DD p5 | **-35,1 %** | -47,9 % |
| Max DD mediana | -22,0 % | -22,7 % |
| P(touch 40k) | 67,3 % | 66,2 % |
| P(touch 50k) | 68,8 % | 62,5 % |
| P(touch 60k) | 36,2 % | 32,8 % |
| P(touch 72k) | **16,2 %** | 11,6 % |
| P(touch 100k) | 2,5 % | 2,6 % |

## Estrategia VT7.5

| Métrica | Condicional | Incondicional |
|---|---:|---:|
| Retorno mediano 90d | **-0,2 %** | +1,8 % |
| Retorno p5 | **-1,9 %** | -5,1 % |
| Max DD mediana | **-0,7 %** | -3,2 % |
| Max DD p5 | **-2,0 %** | -11,5 % |
| Prob. pérdida | 57,7 % | 35,5 % |
| Prob. DD >20 % | 0,0 % | 0,06 % |

## Lectura

- En **bear_highvol**, el bootstrap condicional de BTC tiene mejor cola
  (p5 32,8k vs 27,0k) y mediana algo mayor, pero la muestra es solo 307 días.
- La probabilidad de volver a **40k** en 90d es ~67 %; a **72k**, ~16 %.
- VT7.5 en este régimen está casi siempre flat: mediana -0,2 %, DD ~-0,7 %.
  Renuncia al rebote condicional (BTC mediana +13,5 %) a cambio de no sufrir
  la cola.
- El Monte Carlo condicional **no crea edge**; muestra que el régimen actual
  es de baja exposición para esta estrategia.
- Limitaciones: régimen price/vol, sin macro/ETF/funding; 307 días; bloques
  filtrados no son calendario continuo.

## Reproducir

```bash
make montecarlo-regime
```

Salida: `research/out/montecarlo_regime.json`.

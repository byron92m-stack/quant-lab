# Bootstrap anidado e intervalos históricos

Fecha: 2026-12-06. Precio inicial: **43.078,71**.
200 remuestras históricas × 200 paths internos (40.000 paths), 90 días,
bloque 20. Paths diarios para el CI; el 1h se usa en el Monte Carlo principal.

## Método

- Pesos soft/pooled/hard como en `docs/MONTECARLO_SOFT.md`.
- Para cada remuestra: `multinomial(n, weights)` sobre los días históricos.
- Dentro de cada remuestra: block bootstrap de 200 paths.
- CI = percentiles 2,5–97,5 de la estadística entre las 200 remuestras.
- No incluye incertidumbre de modelo ni cambios estructurales.

## Resultados

| Método | eff_n | BTC mediana (IC 95 %) | DD mediana (IC 95 %) | P(40k) (IC 95 %) | P(72k) (IC 95 %) | Estrategia mediana (IC 95 %) |
|---|---:|---:|---:|---:|---:|---:|
| Soft | 2.633 | +1,7 % (-5,3 a +6,1) | -24,8 % (-26,9 a -22,1) | 69,8 % (66,0–77,5) | 7,1 % (4,0–12,0) | +0,7 % (0,03–1,35) |
| Pooled bear | 1.366 | -3,9 % (-9,4 a +4,4) | -26,1 % (-28,8 a -23,1) | 75,7 % (67,5–80,0) | 6,4 % (3,0–9,0) | -0,1 % (-0,44 a +0,44) |
| Hard bear_highvol | 308 | **+9,3 % (4,1 a 16,8)** | -22,1 % (-24,1 a -20,7) | 72,1 % (64,0–77,5) | 9,7 % (6,5–16,0) | 0,0 % (0,0–0,29) |

## Lectura

- **Hard** tiene CI de mediana BTC que excluye cero (+4,1 a +16,8 %), pero
  depende de una definición de régimen con solo 308 días. Soft y pooled **no
  confirman** ese sesgo: sus CI incluyen cero o negativo.
- P(volver a 40k) es 70–76 %; P(72k) 6–10 %; P(100k) casi cero. No hay una
  dirección robusta.
- VT7.5 tiene mediana ~0 % en hard y +0,7 % en soft, con CI muy estrecho:
  está casi flat. La estrategia evita la cola, no captura el rebote.
- El resultado de hard puede ser **selección de régimen**: si pruebas muchas
  definiciones, alguna tendrá CI positiva. No es un edge por sí solo.
- El CI es histórico-bootstrap, no una garantía; asume estacionariedad dentro
  del régimen y no incorpora macro/ETF/funding.

## Reproducir

```bash
make montecarlo-nested
```

Salida: `research/out/montecarlo_nested.json`.

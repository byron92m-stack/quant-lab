# Probabilidades por nivel

Fecha: 2026-12-06. Precio: **43.078,71**. ATR(14): **3.887,63**.

## Definición del evento

Para cada zona de 5k:

- Entrada long cuando el precio **entra desde arriba** (low previo > high de zona, low actual ≤ high).
- Entrada al `min(open, high)` de la vela.
- Stop: `low de zona − 0,5 ATR`.
- Target: **2R**.
- Horizonte: 60 días.
- Un evento cada 60 días para reducir solapamiento.
- Si target y stop tocan el mismo día, cuenta como pérdida.
- `p_win = wins / (wins + losses)`; `unresolved` no entra.
- IC 95 % de Wilson.
- `E[R] = p*2 − (1−p)*1 − 0,05` (costo aproximado).

**Importante:** es `P(ganar | tocar la zona)`, no `P(tocar la zona desde hoy)`.
La probabilidad de que el precio llegue a la zona es otro modelo.

## Tabla (solo zonas con ≥2 trades resueltos)

| Zona | Tipo | P(win) | n | IC 95 % | E[R] | Conf. |
|---|---|---:|---:|---:|---:|---:|
| 110-115k | resistance | 0 % | 2 | 0–66 % | -1.05 | 3 |
| 105-110k | resistance | 50 % | 2 | 9–91 % | +0.45 | 3 |
| 100-105k | resistance | 0 % | 3 | 0–56 % | -1.05 | 2 |
| 95-100k | resistance | 33 % | 3 | 6–79 % | -0.05 | 2 |
| 90-95k | resistance | 40 % | 5 | 12–77 % | +0.15 | 2 |
| 85-90k | resistance | 25 % | 4 | 5–70 % | -0.30 | 2 |
| 80-85k | resistance | 0 % | 3 | 0–56 % | -1.05 | 2 |
| 75-80k | resistance | 25 % | 4 | 5–70 % | -0.30 | 2 |
| 70-75k | resistance | 50 % | 4 | 15–85 % | +0.45 | 2 |
| 65-70k | resistance | 17 % | 6 | 3–56 % | -0.55 | 2 |
| 60-65k | resistance | 0 % | 6 | 0–39 % | -1.05 | 2 |
| 55-60k | resistance | 29 % | 7 | 8–64 % | -0.19 | 3 |
| 50-55k | resistance | 33 % | 6 | 10–70 % | -0.05 | 3 |
| 45-50k | resistance | 17 % | 6 | 3–56 % | -0.55 | 3 |
| 40-45k | pivot | 33 % | 6 | 10–70 % | -0.05 | 3 |
| 35-40k | support | 40 % | 5 | 12–77 % | +0.15 | 2 |
| 30-35k | support | 67 % | 3 | 21–94 % | +0.95 | 3 |
| 25-30k | support | 67 % | 3 | 21–94 % | +0.95 | 2 |
| 20-25k | support | 50 % | 2 | 9–91 % | +0.45 | 2 |
| 10-15k | support | 50 % | 2 | 9–91 % | +0.45 | 1 |

## Lectura

- La muestra es **diminuta**: la mayoría de zonas tiene 2–7 trades. Los IC son enormes.
- **40–45k**: p ≈ 33 % (n=6), E[R] ≈ −0,05 → sin edge después de costos.
- **45–50k**: p ≈ 17 % (n=6), E[R] ≈ −0,55 → malo para long.
- **50–55k** y **55–60k**: p 33 %/29 %, E[R] ≈ −0,05/−0,19.
- **60–65k** y **65–70k**: p 0 %/17 %, E[R] negativo; mejor como resistencia que como soporte.
- **30–35k** y **25–30k**: p 67 %, pero n=3; no es evidencia.
- La confluencia no es probabilidad; el score solo ordena zonas.

## Cómo convertirlo en estrategia

1. Definir `P(touch)` desde el precio actual (modelo de volatilidad o análogos).
2. Estimar `P(win | touch)` con más datos o agrupando zonas.
3. Calcular `EV = P(touch) × (p_win × 2R − (1−p_win) × 1R) − costos`.
4. Exigir IC inferior de `p_win × 2R > 1 + costos`.
5. Walk-forward fuera de muestra; mínimo 20–30 eventos por zona.
6. Position size = riesgo / distancia al stop.

Hoy **no hay evidencia suficiente** para usar esta tabla como estrategia. Es un mapa de niveles y un marco para seguir midiendo.

## Reproducir

```bash
make level-probabilities
```

Salida: `research/out/level_probabilities.csv`.

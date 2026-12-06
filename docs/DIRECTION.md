# Dirección con softmax (fallido)

Fecha: 2026-11-18. Precio: 63.068. Datos: Binance 1d + Fear & Greed.

Se probaron dos formas de obtener probabilidades softmax:

1. **Analog softmax**: vecinos históricos por distancia en features; pesos
   `exp(-distancia/T)`; probabilidad por clase.
2. **Logistic softmax**: regresión logística multinomial con las mismas features.

Clases: `down`, `flat`, `up`, con bandas por horizonte:
7d ±2 %, 30d ±5 %, 90d ±10 %, 180d ±15 %.

## Probabilidades actuales (analog softmax)

| Horizonte | Down | Flat | Up |
|---|---:|---:|---:|
| 7d | 30,8 % | 23,3 % | 45,9 % |
| 30d | 31,4 % | 42,9 % | 25,7 % |
| 90d | 31,9 % | 28,4 % | 39,6 % |
| 180d | 61,0 % | 11,7 % | 27,3 % |

Logistic softmax: 7d 38/30/32; 30d 37/39/24; 90d 52/25/24;
180d 55/12/33. Las dos versiones discrepan, sobre todo a 90d.

## Walk-forward 2020–2026 (logistic, 3 clases)

| Métrica | Modelo | Base rate |
|---|---:|---:|
| Accuracy | 34,2 % | 34,9 % |
| Log loss | 1,191 | 1,097 |
| Brier | 0,706 | 0,666 |

**No supera la base rate.** El modelo está sobreajustado y mal calibrado.

## Walk-forward binario (up/down, sin flat)

| Horizonte | Accuracy | Majority | Log loss | Base log loss |
|---|---:|---:|---:|---:|
| 7d | 48,6 % | 52,8 % | 0,758 | 0,695 |
| 30d | 47,9 % | 53,9 % | 0,868 | 0,700 |
| 90d | 44,7 % | 55,8 % | 1,196 | 0,744 |
| 180d | 48,0 % | 56,2 % | 0,874 | 0,740 |

Tampoco hay skill direccional. Softmax solo convierte scores en probabilidades;
no crea información.

## Lectura

- El 7d analógico inclina a rebote (up 45,9 %), pero la base histórica ya es
  up 39,2 %; no es un edge fuerte.
- El 180d analógico dice down 61 %, pero la muestra es chica, solapada y no
  validada fuera de muestra.
- La dirección sigue cerca de 50/50; con costos, peor.
- **No usar estas probabilidades para operar ni para cambiar el paper.**
- El sistema actual sigue flat hasta recuperar SMA50; ese filtro es más honesto
  que una probabilidad direccional sobreajustada.

## Reproducir

```bash
make direction
```

Salida: `research/out/direction.json`.

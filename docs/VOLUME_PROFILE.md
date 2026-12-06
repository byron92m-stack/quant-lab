# Volume Profile desde OHLCV

Construido con OHLCV de Binance, no con datos tick. Es una **aproximación**.

## Método

- Se toma una ventana (por defecto 30 días) de velas 1h o 5m.
- Cada vela reparte su volumen **uniformemente** entre su mínimo y su máximo.
- Se agrupa en 100 bins de precio.
- **POC**: bin con más volumen.
- **Value Area (70 %)**: bins contiguos alrededor del POC hasta acumular 70 %.
- **VAH/VAL**: borde superior/inferior del value area.
- **HVN/LVN**: bins de mayor/menor volumen.

Limitaciones:

- No es volumen real por precio; el reparto uniforme suaviza y exagera el rango.
- Es volumen de **Binance spot**, no de todo el mercado ni del order book.
- La ventana móvil cambia el perfil; no es un nivel fijo.
- Para una estrategia, el perfil debe construirse **solo con datos anteriores** a la señal.

## Lectura actual

Ventana: 30 días, hasta 2026-12-06.

| Perfil | POC | VAL | VAH | Último | Posición |
|---|---:|---:|---:|---:|---|
| 1h | 59.427 | 47.208 | 68.812 | 46.057 | **debajo del VAL** |
| 5m | 59.427 | 45.083 | 65.979 | 46.282 | dentro del value area, cerca del VAL |

El POC está en **~59.4k**: la zona de mayor volumen y principal resistencia de valor. El precio está en el borde bajo del value area; perdió 47k en 1h.

Niveles:

- **59.4k**: POC / imán y resistencia.
- **65.9-68.8k**: VAH.
- **45.0-47.2k**: VAL / soporte de valor.
- Si pierde **45k**, el perfil no ofrece soporte hasta la zona 42k/40k.
- Si recupera **47.2k** y luego **50k**, el primer objetivo es el POC 59.4k.

## Uso posible en estrategia

No como señal standalone. Como overlay:

- Long si recupera VAL y cierra sobre POC, con filtro SMA200.
- Salir/objetivo en POC o VAH.
- Stop debajo del VAL o del swing low.
- Evitar comprar dentro de un LVN sin confirmación.

Cualquier test serio necesita perfil rolling con datos anteriores y holdout; el 5m solo cubre 2024-2026.

## Reproducir

```bash
make volume-profile       # 1h, 30d
make volume-profile-5m    # 5m, 30d
```

Salidas: `research/out/volume_profile_*.json` y `.csv`.

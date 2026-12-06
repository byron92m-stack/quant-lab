# Ruin / leverage

Fecha: 2026-12-06. Precio inicial: **43.078,71**.
5.000 paths, block bootstrap de retornos diarios (bloque 20), sin funding ni gaps.
MMR asumido: **0,5 %**. Ruina: equity ≤ MMR × leverage (liquidación/margin call).
Buy & hold: umbral de precio `1 − 1/L + MMR`. VT7.5: retornos diarios
apalancados y rebalanceados.

## 90 días

| Lev | BTC ruin | BTC DD>50 % | BTC p5 | BTC mediana | VT ruin | VT DD>50 % | VT p5 | VT mediana |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1x | 0,0 % | 4,7 % | -38 % | +7 % | 0,0 % | 0,0 % | -5 % | +2 % |
| 2x | **3,0 %** | 39,9 % | -81 % | +14 % | 0,0 % | 0,0 % | -10 % | +4 % |
| 3x | **17,0 %** | 60,7 % | -100 % | +18 % | 0,0 % | 0,0 % | -15 % | +5 % |
| 5x | **38,0 %** | 78,5 % | -100 % | +5 % | 0,0 % | 5,3 % | -26 % | +8 % |
| 10x | **62,3 %** | 90,4 % | -100 % | -100 % | 0,0 % | 22,2 % | -55 % | +9 % |

## 365 días

| Lev | BTC ruin | BTC DD>50 % | BTC p5 | BTC mediana | VT ruin | VT DD>50 % | VT p5 | VT mediana |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1x | 0,0 % | 43,1 % | -58 % | +32 % | 0,0 % | 0,0 % | -6 % | +14 % |
| 2x | **20,0 %** | 82,4 % | -100 % | +58 % | 0,0 % | 0,0 % | -13 % | +27 % |
| 3x | **41,3 %** | 91,3 % | -100 % | +24 % | 0,0 % | 1,6 % | -21 % | +41 % |
| 5x | **61,9 %** | 95,7 % | -100 % | -100 % | 0,0 % | 28,9 % | -38 % | +63 % |
| 10x | **77,6 %** | 97,8 % | -100 % | -100 % | 1,0 % | 74,0 % | -79 % | +78 % |

## Lectura

- El **buy & hold apalancado** es brutal: a 2x, 20 % de ruina en 1 año; a 3x,
  41 %; a 5x, 62 %; a 10x, 78 %.
- La mediana positiva no importa si la cola es -100 %. La ruina no es
  recuperable.
- VT7.5 evita la mayoría de ruinas por estar flat mucho tiempo, pero a 10x
  tiene DD>50 % en 74 % de los casos y p5 -79 %. **No es usable a 10x.**
- Incluso 2x BTC tiene 20 % de ruina a 1 año en este bootstrap. Para una
  cuenta que no puede recuperarse, el sizing debe ser 1x o menos.
- Modelo simplificado: cierres diarios, sin gaps, funding, slippage ni
  margin calls intraday. En la realidad el ruino llega antes.

## Reproducir

```bash
make ruin-leverage
```

Salida: `research/out/ruin_leverage.json`.

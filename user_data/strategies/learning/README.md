# Estrategias oficiales de aprendizaje

Copiadas de `freqtrade/freqtrade-strategies`. Son ejemplos para aprender la
estructura de Freqtrade, **no sistemas listos para operar**.

## Backtest

BTC/USDT, 5m, 2024-01-01 a 2026-11-13, 10.000 USDT, una posición, fee de exchange
sin slippage.

| Estrategia | Trades | Win % | Retorno | Max DD | Sharpe |
|---|---:|---:|---:|---:|---:|
| Strategy001 | 362 | 88.7 | -67.54 % | 73.56 % | -0.82 |
| Strategy002 | 87 | 93.1 | -27.52 % | 34.07 % | -0.74 |
| Strategy003 | 175 | 94.3 | -23.44 % | 34.80 % | -0.40 |
| Strategy004 | 254 | 94.9 | -30.73 % | 43.28 % | -0.43 |
| Strategy005 | 198 | 86.4 | -37.62 % | 55.67 % | -0.34 |

## Lectura

- Un win rate alto no implica edge: pierden poco muchas veces y mucho pocas veces.
- Son estrategias de 5m pensadas para 2018 y para varios pares; en BTC 2024-2026 no funcionan.
- No se promocionan a paper ni a live.
- No se instala DeepAlpha ni FreqAI para esta fase.

## Reproducir

```bash
make official
```

O manualmente:

```bash
docker compose run --rm freqtrade backtesting \
  --config /freqtrade/config/freqtrade-research.json \
  --strategy-path /freqtrade/user_data/strategies/learning \
  --strategy-list Strategy001 Strategy002 Strategy003 Strategy004 Strategy005 \
  --timerange 20240101-
```

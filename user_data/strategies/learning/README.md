# Official learning strategies

Copied from `freqtrade/freqtrade-strategies`. They are examples for learning the
Freqtrade structure, **not systems ready to trade**.

## Backtest

BTC/USDT, 5m, 2024-01-01 to 2026-11-13, 10,000 USDT, one position, exchange fee
without slippage.

| Strategy | Trades | Win % | Return | Max DD | Sharpe |
|---|---:|---:|---:|---:|---:|
| Strategy001 | 362 | 88.7 | -67.54 % | 73.56 % | -0.82 |
| Strategy002 | 87 | 93.1 | -27.52 % | 34.07 % | -0.74 |
| Strategy003 | 175 | 94.3 | -23.44 % | 34.80 % | -0.40 |
| Strategy004 | 254 | 94.9 | -30.73 % | 43.28 % | -0.43 |
| Strategy005 | 198 | 86.4 | -37.62 % | 55.67 % | -0.34 |

## Reading

- A high win rate does not imply edge: they lose a little often and a lot rarely.
- These are 5m strategies designed for 2018 and multiple pairs; on BTC 2024-2026 they do not work.
- They are not promoted to paper or live.
- DeepAlpha and FreqAI are not installed in this phase.

## Reproduce

```bash
make official
```

Or manually:

```bash
docker compose run --rm freqtrade backtesting \
  --config /freqtrade/config/freqtrade-research.json \
  --strategy-path /freqtrade/user_data/strategies/learning \
  --strategy-list Strategy001 Strategy002 Strategy003 Strategy004 Strategy005 \
  --timerange 20240101-
```

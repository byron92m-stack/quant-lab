# Grid / dip-buy experiment (failed)

Date: 2026-11-16.
Data: BTC/USDT, 2024-01-01 → 2026-11-16.
Costs: 0.1 % per side, protections active (`CooldownPeriod`).
Base rules: buy if the close falls below the window high; fixed take profit;
fixed stoploss. The `Trend` variant also requires close > SMA200.

## Fast version (1h) — historical

24 h window, 2 % dip, take profit 1.5 %, stoploss -5 %, cooldown 12 candles.

| Strategy | Trades | Win % | Return | Max DD | Wallet underwater | Wallet Sharpe |
|---|---:|---:|---:|---:|---:|---:|
| GridDipStrategy | 368 | 73.4 | -69.59 % | 75.70 % | 75.82 % | -1.15 |
| GridDipTrendStrategy | 180 | 75.6 | -27.13 % | 52.86 % | 54.50 % | -0.38 |

## Slow version (4h) — current

7-day window, 5 % dip, take profit 4 %, stoploss -8 %, cooldown 12 candles (48 h).

| Strategy | Trades | Win % | Return | Max DD | Wallet underwater | Wallet Sharpe |
|---|---:|---:|---:|---:|---:|---:|
| GridDipStrategy | 86 | 65.1 | -30.26 % | 47.01 % | 49.17 % | -0.25 |
| GridDipTrendStrategy | 35 | 60.0 | -30.77 % | 44.80 % | 47.07 % | -0.51 |

## Reading

- Lowering the frequency cut trades ~4x, but **did not fix expectancy**:
  both slow versions still lose ~30 % with 45-49 % underwater.
- The problem was not only speed: a long-only dip-buy with a tight stoploss
  **is not a grid**. The stop turns temporary drawdowns into realized losses,
  and in a downtrend it keeps buying the knife.
- The SMA200 filter does not help enough: fewer trades, but worse Sharpe.
- It does not move to paper or live. The current VT7.5 paper is in cash and avoided the drop.

## Reproduce the slow version

```bash
docker compose run --rm freqtrade backtesting \
  --config /freqtrade/config/freqtrade-grid-paper.json \
  --strategy-list GridDipStrategy GridDipTrendStrategy \
  --timerange 20240101- --enable-protections
```

## If you want a real grid

- Use a dedicated engine (Hummingbot) with range detection, multiple buy/sell
  levels, inventory limit, catastrophic stop, and a separate account.
- Or add a regime filter (low ADX/range) and test it only in research.
- Not in the current paper.

# EMA direction + RSI momentum (failed)

Date: 2026-11-18. Data: BTC/USDT 1d, 10 bps/side.
Metrics from 2018-03-05 (EMA200 warmup) → 2026-11-18.
Train: ≤ 2024-12-31. Holdout: 2025-01-01 → 2026-11-18.
5 configurations (1 control + 4 variants). 39 trials. t-hurdle 3.22.

Rule: entry if fast EMA > slow EMA and RSI(14) > threshold; exit if
the EMA is lost or RSI < exit threshold. Sizing vol target 7.5 % on entry,
max 1x. No daily rebalancing.

| Strategy | Train Sharpe | Train DD | Holdout Sharpe | Holdout DD | Holdout trades | t | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| SMA50_VT7.5 (control) | 1.141 | -15.2 % | **0.461** | -7.4 % | 23 | 2.98 | weak |
| EMA20/50 + RSI50 | 1.175 | -14.3 % | -0.641 | -7.7 % | 19 | 3.07 | weak |
| EMA50/200 + RSI50 | 1.144 | -12.3 % | -0.247 | -5.7 % | 22 | 2.99 | weak |
| EMA20/50 + RSI55 | 1.228 | -12.4 % | -0.708 | -7.3 % | 14 | 3.21 | weak |
| EMA20/50 + RSI45 | 1.131 | -13.3 % | -0.745 | -10.2 % | 20 | 2.96 | weak |

PBO family: **0.786**. No configuration passes the train gate; the holdout is not
used for selection.

## Read

- The EMA/RSI variants lower the train drawdown, but **lose in holdout**.
- RSI as momentum adds nothing: it adds whipsaw and worse exits. The EMA
  direction already contains the trend information; RSI does not improve the timing.
- The best train Sharpe (`EMA20/50 + RSI55`) fails in holdout: classic overfit.
- The SMA50/VT7.5 control remains the best holdout (0.461), although it also
  ends up "weak" with the stricter 39-trial hurdle.
- **No variant is promoted. Paper VT7.5 unchanged.**

## Reproduce

```bash
make validate-ema-rsi
```

Outputs: `research/out/validation_ema_rsi_summary.csv` and
`validation_ema_rsi_walkforward.csv`.

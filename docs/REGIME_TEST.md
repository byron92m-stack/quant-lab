# Regime filters on VT7.5 (failed)

Date: 2026-11-16.
Data: BTC/USDT 1d. Metrics from 2018-03-05 (SMA200 warmup) to 2026-11-12.
Train: up to 2024-12-31. Holdout: 2025-01-01 → 2026-11-12.
Costs: 10 bps/side. DSR trials: 34. Family PBO: 1.000.

Rules: SMA50 entry + vol target 7.5 % on entry; exit close < SMA50.
Variants: only enter if `close > SMA200`, or if `ADX(14) > 25`.

## Results

| Strategy | Train Sharpe | Train max DD | Holdout Sharpe | Holdout max DD | DSR | t | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| SMA50_VT7.5 (control) | 1.141 | -15.2 % | 0.463 | -7.4 % | 0.998 | 2.98 | weak |
| + SMA200 | 1.167 | -12.9 % | 0.155 | -4.9 % | 0.999 | 3.05 | weak |
| + ADX25 | 1.147 | -12.8 % | -0.895 | -9.2 % | 0.998 | 3.00 | weak |

## Reading

- The filters reduce the drawdown, but **make the holdout worse**: SMA200 drops from 0.463
  to 0.155; ADX25 turns it negative (-0.895).
- None passes the t-hurdle (3.18) and the **family PBO is 1.000**: the selection
  is not robust.
- The walk-forward chose ADX25 in all 4 folds, but the final 2025-2026 holdout
  contradicts it. It is a good reminder that walk-forward is not enough.
- No filter is promoted. **VT7.5 paper unchanged.**

## Reproduce

```bash
make validate-regime
```

Outputs: `research/out/validation_regime_summary.csv` and
`validation_regime_walkforward.csv`.

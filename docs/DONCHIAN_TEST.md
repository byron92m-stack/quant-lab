# Donchian entry-sized (failed)

Date: 2026-11-16.
Data: BTC/USDT 1d, **2017-10-16 → 2026-11-12** (9,1 years).
Train: up to 2024-12-31. Holdout: 2025-01-01 → 2026-11-12.
Costs: 10 bps/side. DSR trials: 31. Family PBO: 0.143.

Rules: Donchian 20 on 1d; entry if close > high of the previous 20 candles; exit
if close < low of the previous 20 candles; vol target 7.5 %/10 % on entry. The
`SMA200` variant also requires close > SMA200 for entry.

## Results

| Strategy | Train Sharpe | Train max DD | Holdout Sharpe | Holdout max DD | DSR | t | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| SMA50_VT7.5 (control) | 1.181 | -15.7 % | 0.463 | -7.4 % | 0.954 | 3.17 | ok |
| DONCH20_VT7.5 | 0.913 | -23.1 % | -0.650 | -12.1 % | 0.830 | 2.45 | weak |
| DONCH20_VT10 | 0.948 | -26.8 % | -0.659 | -15.7 % | 0.853 | 2.55 | weak |
| DONCH20_VT7.5_SMA200 | 0.534 | -21.1 % | -1.241 | -10.3 % | 0.474 | 1.43 | reject |

## Reading

- Donchian stays below SMA50 in train and **loses in the holdout**.
- The SMA200 filter makes the result worse: fewer trades and a more negative holdout.
- The SMA50_VT7.5 control remains the best; positive but modest holdout (0.463).
- Donchian is not promoted. **Current VT7.5 paper unchanged.**

## Reproduce

```bash
make validate-donchian
```

Outputs: `research/out/validation_donchian_summary.csv` and
`validation_donchian_walkforward.csv`.

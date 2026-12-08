# Optimal BTC proportion

Date: 2026-12-08. 2018-01-02 → 2026-12-07. Monthly rebalance, 10 bps.
Two sleeves without BTC: 60/40 SPY-TLT and risk budget ex-BTC
(GLD/SPY/TLT/AAPL + SHY residual, caps and 10% vol target).
BTC is blended with the sleeve and the BTC weight is swept 0–100%.

## 60/40 sleeve

| BTC | CAGR | Vol | Sharpe | DD | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|
| 0% | 7.4% | 12.1% | 0.65 | -27.7% | **0.68** | -11.4% |
| 10% | 10.0% | 14.0% | **0.76** | -32.7% | 0.38 | -12.3% |
| 20% | 12.3% | 17.9% | 0.74 | -39.1% | 0.11 | -13.9% |
| 40% | 15.5% | 28.2% | 0.65 | -50.8% | -0.23 | -28.6% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | -0.60 | -63.5% |

## Risk budget ex-BTC sleeve

| BTC | CAGR | Vol | Sharpe | DD | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|
| 0% | 8.0% | 8.8% | 0.92 | -19.6% | **1.06** | -7.6% |
| 5% | 9.4% | 9.7% | **0.98** | -22.0% | 0.84 | -8.3% |
| 10% | 10.6% | 11.3% | 0.95 | -25.4% | 0.61 | -9.0% |
| 20% | 12.9% | 16.0% | 0.84 | -33.2% | 0.24 | -13.6% |
| 40% | 16.0% | 27.2% | 0.68 | -47.1% | -0.19 | -28.1% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | -0.60 | -63.5% |

## Reading

- **Full sample:** the best Sharpe is at **5% BTC** with the risk budget ex-BTC
  (0.98), or 10% with 60/40 (0.76). More BTC raises CAGR but destroys Sharpe/DD.
- **Holdout 2025-26:** the best is **0% BTC**; the crash punishes any
  exposure. 5% BTC still holds a holdout of 0.84 with DD -8.3%.
- If the objective is **maximum Sharpe/contained DD:** 5–10% BTC.
- If the objective is **more CAGR accepting DD:** 10–20% BTC.
- Above **20–25%**, DD approaches -33/-40% and the holdout
  deteriorates. 100% BTC is the worst risk-adjusted.
- There is no single "optimal" proportion: it depends on your DD constraint and your
  horizon. The OOS evidence does not justify more than 10–20%.

## Reproduce

```bash
make btc-allocation
```

Output: `research/out/btc_allocation.json`.

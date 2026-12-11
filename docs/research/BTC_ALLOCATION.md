# Optimal BTC proportion

Date: 2026-12-11. 2018-01-02 → 2026-12-07. Monthly rebalance, 10 bps.
Two sleeves without BTC: 60/40 SPY-TLT and risk budget ex-BTC
(GLD/SPY/TLT/AAPL + SHY residual, caps and 10% vol target).
BTC is blended with the sleeve and the BTC weight is swept 0–100%.

## 60/40 sleeve

| BTC | CAGR | Vol | Sharpe | DD | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|
| 0% | 7.5% | 12.1% | 0.66 | -27.6% | **0.68** | -11.4% |
| 10% | 10.2% | 14.0% | **0.77** | -32.5% | 0.37 | -12.4% |
| 20% | 12.5% | 17.9% | 0.75 | -39.0% | 0.10 | -14.1% |
| 40% | 15.8% | 28.3% | 0.66 | -50.7% | -0.25 | -28.8% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | -0.60 | -63.5% |

## Risk budget ex-BTC sleeve

| BTC | CAGR | Vol | Sharpe | DD | Holdout Sharpe | Holdout DD |
|---:|---:|---:|---:|---:|---:|---:|
| 0% | 8.1% | 8.8% | 0.94 | -19.5% | **1.06** | -7.6% |
| 5% | 9.5% | 9.6% | **1.00** | -21.9% | 0.83 | -8.3% |
| 10% | 10.8% | 11.3% | 0.97 | -25.4% | 0.60 | -9.1% |
| 20% | 13.1% | 16.0% | 0.85 | -33.2% | 0.23 | -13.5% |
| 40% | 16.3% | 27.3% | 0.69 | -47.1% | -0.20 | -28.3% |
| 100% | 14.0% | 63.7% | 0.53 | -81.0% | -0.60 | -63.5% |

## Reading

- **Full sample:** the best Sharpe is at **5% BTC** with the risk budget ex-BTC
  (1.00), or 10% with 60/40 (0.77). More BTC raises CAGR but destroys Sharpe/DD.
- **Holdout 2025-26:** the best is **0% BTC**; the crash punishes any
  exposure. 5% BTC still holds a holdout of 0.83 with DD -8.3%.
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

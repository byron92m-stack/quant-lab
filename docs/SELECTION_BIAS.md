# Selection bias — 20/50/30

The external audit raised the most uncomfortable point: **20/50/30 is not an
independent finding, it is the argmax of 231 portfolios on the DD ≤ -30% edge**. This
document quantifies that bias instead of hiding it.

## What was done

- Grid of 231 portfolios (BTC/GLD/SPY in 5% steps) over 2018-2026.
- Selection rule: maximize CAGR subject to **max DD ≥ -30%** in train.
- Holdout 2025-26 untouched.
- PBO by CSCV: train is split into S blocks, the best in-sample is chosen in
  each combination and its out-of-sample rank is measured.
- `research/pbo_trio.py`, `make pbo-trio`.

## Results

| Metric | Value |
|---|---:|
| Portfolios in the grid | 231 |
| 20/50/30 full | 17.2% CAGR / 0.94 Sharpe / -29.7% DD |
| 20/50/30 holdout | 8.1% CAGR / 0.50 Sharpe / -24.5% DD |
| Rank of 20/50/30 by OOS Sharpe | **81 / 231** |
| PBO CSCV S=6 | **0.60** |
| PBO CSCV S=8 | **0.50** |
| PBO CSCV S=10 | **0.53** |
| Best portfolio by Sharpe in train | 10/55/35 |
| That portfolio in holdout | **13.0% CAGR / 0.76 Sharpe / -23.4% DD** |
| Its OOS rank | 39 / 231 |

## Reading

- **PBO 0.50-0.60**: high. The in-sample winner is not a reliable OOS winner.
- **20/50/30 comes 81st of 231** by OOS Sharpe: it is in the middle, not at the head.
- The selection rule matters: the best train Sharpe is **10/55/35**, not
  20/50/30. The DD ≤ -30% constraint pushes toward more BTC (and more DD) than
  pure Sharpe would have chosen.
- **10/55/35** had a better holdout than 20/50/30 (13.0% / 0.76 vs 8.1% / 0.50).
  That does not make it "the winner", but it does show that 20/50/30 is not robust.
- Mitigating factor: the weights are fixed, they are not re-optimized every year; the
  annual walk-forward reselection already showed that it gets worse (14.3% vs 15.1%).
- The honest conclusion: **20/50/30 is an in-sample candidate, not an OOS edge**.
  For a robust base, 5/50/45 (holdout 0.89) or 10/50/40 (0.76) are better.

## The optimum depends on the policy

The 12.9% from the audit is **buy & hold 20/50/30**, not a drop from the 17.2%
rebalanced. Separating policies, the optimum changes:

| Policy | Objective | Portfolio | CAGR | Sharpe | DD | Holdout |
|---|---|---:|---:|---:|---:|
| Buy & hold | Max CAGR DD ≤ 30% | 5/15/80 | 13.2% | 0.80 | -29.3% | 0.60 |
| Buy & hold | Max Sharpe | 0/55/45 | 12.7% | 0.94 | -21.7% | 0.94 |
| Rebalanced | Max CAGR DD ≤ 30% | **20/50/30** | **17.2%** | 0.94 | -29.7% | 0.50 |
| Rebalanced | Max Sharpe | **5/50/45** | 14.5% | **1.03** | -20.6% | **0.89** |
| Rebalanced | Max Sharpe without BTC | 0/55/45 | 13.3% | 0.99 | -20.7% | **1.01** |

- If you rebalance, 20/50/30 is the maximum in-sample CAGR, but **5/50/45** has
  better Sharpe, less DD and a holdout of 0.89. **0/55/45** has a holdout of 1.01.
- If you do not rebalance, the optimum is mostly SPY; 20% BTC is not the BH optimum.
- **10/50/40** is a good compromise: 15.5% / 1.02 / -23.4%, holdout 0.76.

## What I would do with this

1. Do not present 20/50/30 as "the best portfolio"; present it as the in-sample
   optimum under a DD constraint.
2. Report PBO and OOS rank alongside the backtest, not afterwards.
3. Use **5/50/45** or **10/50/40** as the robust base; **15/45/40** if more CAGR
   is wanted; 20/50/30 only if the objective is maximum in-sample CAGR.
4. If you want to continue with 20/50/30, do it in paper with fixed weights and measure the
   forward track; do not re-optimize.

## Reproduce

```bash
make pbo-trio
make attribution
make policy-optimum
```

Outputs: `research/out/pbo_trio.json`, `research/out/attribution.json`.

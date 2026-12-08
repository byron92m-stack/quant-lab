# Case study — BTC quant research lab

> **Scope:** this document covers the BTC/Freqtrade strategy track. For the
> multi-asset portfolio and the main result, see `docs/EXECUTIVE_SUMMARY.md` and
> `docs/PORTFOLIO_RESULTS.md`.

## Problem

Is there a robust edge in BTC spot 1d with simple rules, after costs, for
a retail account? The project had to answer that without self-deception and without putting
real capital into an unvalidated hypothesis.

## Constraints

- BTC/USDT spot, long/flat, one position, no leverage.
- Public data; no keys in research.
- Costs 10 bps per side.
- Reproducible with Docker/Freqtrade.
- Paper only until the gates are completed.

## Method

- Baselines: SMA, momentum, Donchian, vol targeting, RSI.
- Backtest with Freqtrade and an aligned entry-sized harness.
- Train ≤2024-12-31; holdout 2025-2026.
- DSR/PBO, walk-forward, costs.
- Monte Carlo, trade bootstrap, ruin/leverage and regime stress.
- Level research: volume profile, swings, ATR.

## What survived

**SMA50 + VT7.5** is the control:

- Full sample: +15.1% CAGR, DD -15.7%.
- Stress 2018/2020/2021/2022/2025-26: DD ≤15.7%.
- Trade bootstrap: historical +300.8%/DD -8.1%, but DD p5 -24.8%.
- Paper: 0 trades at the start; there is not enough forward evidence.

## What was discarded

- Grid 1h/4h: -27% to -70%.
- Active DCA: full sample -14% and DD 52%.
- Donchian entry-sized: negative holdout.
- SMA200/ADX filters: lower DD, worsen holdout; PBO 1.0.
- EMA/RSI: negative holdout.
- Directional softmax: no skill.
- Retail market making: spread << fees.
- DCA with F&G: cash drag; boost only as a tilt, not an edge.

## Risk

- BTC ruin 2x at 1 year: 20%; 3x: 41%; 5x: 62%.
- VT7.5 at 10x: DD>50% in 74% of paths; not usable.
- Conclusion: 1x or less; paper only.

## Conclusion

No robust directional edge was found. The project demonstrates:

- data engineering and backtesting;
- OOS validation and multiple-testing;
- simulation and risk engineering;
- the ability to document and kill ideas.

The next step is not another indicator: it is 3-6 months of paper, tested operations
and, at most, funding carry as a separate structural line.

## Links

- `README.md`
- `docs/bot/STRATEGY.md`
- `docs/archive/STRESS_TEST.md`
- `docs/archive/TRADE_BOOTSTRAP.md`
- `docs/archive/MONTECARLO_NESTED.md`
- `docs/archive/RUIN_LEVERAGE.md`
- `docs/archive/FUNDING_CARRY_SIM.md`

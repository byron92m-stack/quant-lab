# Decisions

| Decision | Reason |
|---|---|
| `obm` remains as an audit at `3efb1e0` | Separate data/audit from execution; the lab lives in `quant` |
| Freqtrade as the engine | Backtest, dry-run, execution and DB in one place |
| BTC/USDT spot, 1d, long/flat, 1x | Less noise, lower costs, simpler validation |
| Simple strategies before ML | 3,375 daily candles are not independent samples; ML would be overfitting |
| No DeepAlpha/FreqAI for now | Complexity and risk before having a validated base |
| SMA50 + 10% vol target on entry | Historical VT10: train Sharpe 1.207, max DD -20.1% (borderline), holdout 0.507 |
| VT7.5 entry-sized | Train DD -15.7%, holdout 0.513/-7.4%; paper on VT7.5 since 2026-11-13 |
| VT5 entry-sized | Train DD -11.2%, but t 3.135 < 3.144; too conservative for now |
| Entry-sized harness | The daily-rebalanced harness did not measure the real strategy; validate_entry.py was added |
| On-chain CDD/fees/hashrate z30 | Tested as filter/sizing; no material improvement and PBO 0.900; not promoted |
| Discard VT20 | +1819% but 31.10% underwater; does not respect risk |
| Protections before leaving paper unattended | Block entries after a daily loss, drawdown or stop cascade |
| External watchdog | The protections do not detect a hung process or stale data |
| Flatten + alerts before live | A stop without closing the position does not protect in live; local API with auth and external alerts |
| Do not use directional softmax in paper | Walk-forward 2020-2026 does not beat the base rate; no skill |
| Funding carry only in research/paper | Structural carry is plausible, but net 5-8% and with margin/basis risks |
| Do not do BTCUSDT market making | Spread far below retail fees; it is an HFT business |
| DCA base + boost only as accumulation | Improvement vs base DCA, but it is beta/timing; it is not an edge and does not go to paper |
| No live until 3-6 months of paper | The backtest is not enough evidence |
| 20/50/30 portfolio in paper | Maximum selection-window CAGR with DD ≤ -30% (17.2% / 0.94); OOS 8.1% / 0.50 and PBO ~0.5-0.6 are accepted; fixed weights, paper only |

## 2026-12-08 — 20/50/30 portfolio as the paper base

- Chosen for **maximum selection-window CAGR with DD ≤ -30%**: 17.2% / 0.94 / -29.7%.
- Accepted risk: OOS 2025-26 8.1% / 0.50; PBO ~0.5-0.6; **stress -40%**.
- Fixed weights, monthly rebalancing, **no annual re-optimization**.
- Paper only; monthly review. If DD exceeds -40% or the forward does not hold,
  it is reviewed against **10/50/40** (holdout 0.76) and **5/50/45** (holdout 0.89).
- **2026-12-08:** paper is reset as a **clean forward of $10,000 from
  2026-12-07**. The dashboard shows the 2018-2026 backfill; the forward runs
  separately and is not shown. The backfill is kept in
  `state/portfolio-paper-backfill-2018-2026.sqlite` (local, ignored).

## 2026-12-11 — Keep 20/50/30 as the paper base after the robustness review

- The review compared 20/50/30 with 15/45/40, 10/50/40, 5/50/45 and 0/55/45
  across full sample, holdout, rolling 3-year windows, subperiods, turnover,
  block bootstrap tails and OOS rank.
- **20/50/30 remains the chosen base because it matches the author's risk
  profile:** highest historical CAGR/upside, accepting -29.7% full DD, OOS
  8.1% / 0.50, PBO ~0.5-0.6 and **-40% stress**.
- **5/50/45 is the documented fallback** if risk tolerance falls; 10/50/40 is
  the growth compromise. 0/55/45 is a no-BTC benchmark.
- No weight, data or metric changes. Analysis:
  [`research/BASE_ROBUSTNESS.md`](research/BASE_ROBUSTNESS.md).

## Official strategies

`Strategy001` to `Strategy005` were tested on 5m 2024-2026 and all lost
(-23% to -68%, drawdowns 34-74%). They are kept in
`user_data/strategies/learning/` only as study material.

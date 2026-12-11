# Methodology — portfolio research

This document consolidates **how the 20/50/30 portfolio was built, measured and validated**.
The idea is that a reviewer can reproduce the result and spot debatable assumptions
without reading the whole repository.

## 1. Question and success criteria

**Question:** what mix of BTC, gold and SPY maximizes return per unit of
drawdown, and does the result hold out-of-sample?

**Success criteria:**

- Out-of-sample Sharpe higher than that of 60/40 and 100% BTC.
- Max drawdown lower than 100% BTC.
- Positive in most windows, not only in the full sample.
- Robust to weights, costs and rebalancing frequency.
- If it does not meet them, it is archived as research; it is not forced.

## 2. Universe and data

| Asset | Role | Source | Frequency |
|---|---|---|---|
| BTCUSDT | return / tail | Binance API | 1d |
| GLD | real diversifier | Yahoo Finance | 1d |
| SPY | equity beta | Yahoo Finance | 1d |
| TLT / SHY | control and comparison | Yahoo Finance | 1d |
| DFII10, HY OAS, DXY, WALCL | macro overlay (tested, not adopted) | FRED CSV | daily/weekly |

- Portfolio period: **2018-01-02 → 2026-12-07** (common dates of the three assets).
- DCA: **2016-12 → 2026-12** (121 months).
- ETF prices: `adj_close` (includes splits/dividends). BTC: `close`.
- Common dates (inner join). **No** forward-fill is done for trading.
- No OpenBB as a dependency: direct public APIs are used.

## 3. Portfolio construction

- Target weights: **BTC 20% / GLD 50% / SPY 30%**.
- **Monthly** rebalancing, on the first common trading day of the month, at the close.
- **Costs:** `turnover × equity × cost_bps / 1e4`; default **10 bps**.
- Between rebalances the weights **drift** with prices (there is no daily rebalancing).
- No leverage, no short, no non-zero cash (except residual).
- The **paper bot** processes the already-closed daily candle and rebalances at the close
  of the first common day of the month. The engine and research simulators use the same
  calendar; remaining differences are rounding/units, not a calendar offset.

### 3.1 Research window

The window is fixed in `src/quantlab/config.py` (`RESEARCH_START = "2018-01-01"`),
not in the ingestion flag. Thus, changing `make ingest-data --start` does not change the
headline result.

Why 2018? It is the first full year after the 2017 BTC bull and the start
of the direct ETL; it prevents a single exceptional year from dominating the conclusion. It is a
**methodological choice**, not an objective fact. Sensitivity:

| Start | CAGR 20/50/30 |
|---|---:|
| 2017-08 (external audit) | ~20.5% |
| **2018-01** | **17.2%** |
| 2019-01 | 23.1% |
| 2020-01 | 21.0% |
| 2021-01 | 14.4% |

The result depends on the start; that is why the window and the sensitivity are reported,
and the 17.2% is not presented as a constant.

## 4. Metrics

With `E_t` the equity and `r_t` the daily return:

| Metric | Definition |
|---|---|
| CAGR | `(E_final / E_initial)^(365.25 / days) - 1` |
| Volatility | `std(r) × sqrt(252)` |
| Sharpe | `mean(r) / std(r) × sqrt(252)` (without risk-free rate) |
| Max drawdown | `min(E_t / cummax(E_t) - 1)` |
| Calmar | `CAGR / |Max DD|` |
| XIRR (DCA) | IRR of the monthly cash flows, annualized |

The Sharpe is **daily annualized**, not monthly. The risk-free rate is not subtracted;
it is a relative Sharpe for comparing portfolios, not an absolute excess.

### 4.1 Attribution: rebalancing vs buy & hold

| Portfolio | CAGR | Sharpe | Max DD |
|---|---:|---:|---:|
| 20/50/30 rebalanced | 17.2% | 0.94 | -29.7% |
| 20/50/30 buy & hold | 12.9% | 0.69 | -39.7% |
| 20/50/30 without costs | 17.3% | 0.94 | -29.7% |

The difference (**+4.3 pp of CAGR, +0.25 Sharpe, +10.0 pp of DD**) is rebalancing/diversification
premium, not alpha. Costs explain only 0.09 pp.
Script: `research/attribution.py`, `make attribution`.

## 5. Validation protocol

### 5.1 Train / holdout

- Train: **2018-01-02 → 2024-12-31**.
- Holdout: **2025-01-01 → 2026-12-07**.
- The holdout is **not** used to choose weights or hyperparameters.
- OOS convention: returns with date **> 2024-12-31** are used; the first return
  is **2025-01-02** and the boundary day is not excluded. Buy & hold and portfolio use
  the same convention.

### 5.2 Walk-forward with annual reselection

- Each year, from 2021, weights are chosen using **only past data**.
- Criterion: maximize CAGR subject to **max DD ≥ -30%** in train.
- Those weights are applied to the following year (out-of-sample) and chained.
- It is compared with the **fixed weights 20/50/30**.
- Result: the fixed weights won (15.1% vs 14.3%); re-optimizing added noise.

### 5.3 Block bootstrap

- Circular block bootstrap with blocks of **21 and 63 days** (preserves autocorrelation and
  volatility clustering).
- **1,500 resamples**; CAGR, Sharpe and max DD are recomputed.
- Percentiles 5/50/95 and probabilities are reported:
  `P(CAGR > 10%)`, `P(Sharpe > 0.75)`, `P(DD < -30%)`, `P(DD < -40%)`.
- It does not assume normality; it models the sequence, not only the average.

### 5.4 Sensitivity

- Weights around 20/50/30 (±5% in BTC and GLD).
- Costs: 5, 10, 20 and 30 bps.
- Rebalancing: monthly vs quarterly.
- Start: 2018, 2019, 2020 and 2021.
- Rolling windows of 3 years with a 6-month step.

### 5.5 Falsification

The result is considered fragile if:

- OOS Sharpe falls below 60/40;
- OOS DD exceeds the budget;
- the result depends on an exact weight or on a single year;
- the bootstrap shows an unacceptable DD tail;
- annual reselection does not beat the fixed weights.

### 5.6 Selection bias (PBO)

- The grid has **231 portfolios**; 20/50/30 is the argmax with DD ≤ -30% in train.
- **PBO CSCV**: 0.60 (S=6), 0.50 (S=8), 0.53 (S=10). It is high.
- **20/50/30 ranks 81st/231** by OOS Sharpe.
- The best train Sharpe is **10/55/35**, with holdout **13.0% / 0.76 / -23.4%**
  (rank 39/231), better than 20/50/30.
- Conclusion: 20/50/30 is an in-sample candidate, not an OOS winner. For a robust
  base, 5/50/45 or 10/50/40. Detail: `docs/SELECTION_BIAS.md`.

### 5.7 Optimum by policy

The 12.9% is buy & hold 20/50/30, not a drop from the rebalanced 17.2%. Separating
policies:

| Policy | Objective | Portfolio | CAGR | Sharpe | DD | Holdout |
|---|---|---|---:|---:|---:|---:|
| Buy & hold | Max CAGR DD ≤ 30% | 5/15/80 | 13.2% | 0.80 | -29.3% | 0.60 |
| Buy & hold | Max Sharpe | 0/55/45 | 12.7% | 0.94 | -21.7% | 0.94 |
| Rebalanced | Max CAGR DD ≤ 30% | 20/50/30 | 17.2% | 0.94 | -29.7% | 0.50 |
| Rebalanced | Max Sharpe | 5/50/45 | 14.5% | 1.03 | -20.6% | 0.89 |
| Rebalanced | Max Sharpe without BTC | 0/55/45 | 13.3% | 0.99 | -20.7% | 1.01 |

Script: `research/policy_optimum.py`, `make policy-optimum`.

## 6. Decisions and discards

- **Macro overlay** (HY OAS +50 bp/20d, real yield +25 bp/20d, DXY +2%/20d):
  it reduces DD (-19% vs -21%) but also return/Sharpe. **Not adopted** without further
  validation. FRED's public `BAMLH0A0HYM2` series only covers from 2023-12, so
  the HY OAS leg is partial and the number of risk-off days changes (387 in the
  current run, not 994). The overlay is exploratory, not a production signal.
- **TLT** did not work in the sample (CAGR -2%, DD -48% due to the 2022 rate shock).
- **AAPL** as a 5-10% satellite improves Sharpe, but adds concentration and earnings
  risk; it is not used in the base portfolio.
- **More than 20-25% BTC** raises DD faster than CAGR; the CAGR peak is at
  50-55% BTC but with -54% DD and negative holdout.
- **20/50/30** is the maximum in-sample CAGR with DD ≤ -30% for the rebalanced
  policy, not the maximum Sharpe nor the best OOS. **5/50/45** and **10/50/40**
  are better robust bases; 20/50/30 remains an in-sample candidate.

## 7. Limitations

- A single historical window; dominated by 2022 and the 2025-26 crash.
- No taxes, no real slippage, no order book, no financing costs.
- FRED delivers revised data, not a point-in-time vintage.
- BTC trades 24/7; ETFs have holidays and different hours.
- The paper bot uses already-closed daily data; the first common day is taken from the price panel.
- The current `paper bot` is a **backfill** 2018-2026; the real forward track starts
  on the account creation date.
- The -30% is a sample result, not a guarantee.
- PBO ~0.5-0.6: weight selection is not robust out-of-sample.

## 8. Reproduce

```bash
make ingest-data        # public data to Parquet + manifests
make portfolio-backtest # multi-asset portfolio
make btc-trio           # trio grid
make validate-trio      # walk-forward + bootstrap + sensitivity
make attribution        # rebalancing vs buy & hold + OOS
make pbo-trio           # PBO / selection rank
make policy-optimum     # buy & hold vs rebalanced optimum
make dca-trio           # 10-year DCA
make charts             # docs/img/ charts
make paper-run          # paper bot up to date
make dashboard          # HTML dashboard
make test
```

## 9. Glossary

- **OOS:** out-of-sample, data not used to choose the portfolio.
- **DD:** drawdown, decline from the previous peak.
- **Turnover:** sum of absolute weight changes in a rebalance.
- **XIRR:** annualized return of irregular cash flows (DCA).
- **Block bootstrap:** resampling of complete sequences to preserve temporal
  dependence.

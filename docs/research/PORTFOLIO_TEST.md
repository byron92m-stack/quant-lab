# Portfolio backtest — BTC, GLD, SHY, SPY, TLT, AAPL

> **Coverage note (2026-12):** the public download of `BAMLH0A0HYM2` only
> returns data from 2023-12, so the HY OAS leg of the macro overlay is partial.
> The number of risk-off days changes (387 in the current run; 994 with the
> historical series used when this doc was written). The overlay is exploratory and
> **is not adopted**. See `docs/DATA_PIPELINE.md`.

> **Snapshot note:** the 60/40 and risk-budget rows are from 2026-12-08. Current
> engine values after the 2026-12-11 calendar alignment are in
> [`BTC_ALLOCATION.md`](BTC_ALLOCATION.md).

Date: 2026-12-08. Direct data: Binance BTC; Yahoo GLD/SPY/TLT/SHY/AAPL.
Common period: 2018-01-02 → 2026-12-07 (2,245 days). Costs 10 bps.
Monthly rebalancing. Train ≤2024-12-31; holdout 2025-2026.
Risk budget: inverse vol, caps (BTC 20%, GLD 20%, SPY 30%, TLT 30%, AAPL 10%),
target vol 10% annual, no leverage; SHY receives the residual.
Macro overlay: risk-off if HY OAS +50 bp/20d, real yield +25 bp/20d or DXY +2%/20d;
cut risk 50%.

| Portfolio | CAGR | Vol | Sharpe | Max DD | Holdout Sharpe | Holdout DD |
|---|---:|---:|---:|---:|---:|---:|
| 100% BTC | **14.0%** | 63.7% | 0.53 | **-81.0%** | -0.60 | -63.5% |
| 60/40 SPY-TLT | 7.4% | 12.1% | 0.65 | -27.7% | **0.68** | -11.4% |
| Equal weight | 11.8% | 15.6% | 0.80 | -33.4% | 0.21 | -16.0% |
| Risk budget | 6.7% | 10.0% | 0.69 | -23.7% | 0.51 | -9.7% |
| Risk budget + AAPL 5% | 7.5% | 10.3% | 0.76 | -22.0% | 0.57 | -8.9% |
| **Risk budget + AAPL 10%** | 8.3% | 10.6% | **0.81** | **-20.8%** | 0.61 | -9.1% |
| Risk budget + macro + AAPL 5% | 6.4% | 9.5% | 0.70 | **-19.1%** | 0.55 | -8.6% |
| Risk budget + macro | 5.5% | 9.3% | 0.63 | -20.5% | 0.48 | -9.3% |

## Reading

- 100% BTC has the highest CAGR, but DD -81% and holdout -0.60 Sharpe.
- 60/40 is the best holdout (0.68), but lower return.
- Equal weight improves Sharpe (0.80), but DD -33%.
- Risk budget + AAPL 10% has the best full-sample Sharpe (0.81), DD -20.8% and
  holdout 0.61: the best full/holdout trade-off.
- AAPL as a 5–10% satellite improves Sharpe, but adds concentration and
  earnings risk; it should not grow beyond 10%.
- The macro overlay reduces DD (-19.1%) but also return/Sharpe; the risk-off
  signal is sensitive (387 of 2,245 days with the current FRED coverage; 994 with
  the historical series). I would not adopt it without further validation.
- There is no absolute winner; the decision depends on DD tolerance.

## Reproduce

```bash
make ingest-data
make portfolio-backtest
```

Output: `research/out/portfolio_backtest.json`.

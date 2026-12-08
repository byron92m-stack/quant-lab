# Research

This directory contains the baselines and the validation harnesses. It does not execute
orders; it only measures.

**Docs vs research:** `docs/` contains the writeups and results; `research/` contains
the executable scripts that generate them. They are not duplicate folders. The full
documentation index is `docs/INDEX.md`.

## Portfolio research scripts

| Script | Generates |
|---|---|
| `src/quantlab/cli/portfolio.py` | `docs/PORTFOLIO_RESULTS.md` |
| `btc_trio.py` | `docs/research/BTC_TRIO.md` |
| `validate_trio.py` | `docs/TRIO_VALIDATION.md` |
| `attribution.py` | `docs/PORTFOLIO_RESULTS.md` |
| `pbo_trio.py` | `docs/SELECTION_BIAS.md` |
| `policy_optimum.py` | `docs/SELECTION_BIAS.md` |
| `allocation_grid.py` | `docs/ALLOCATION_GRID.md` |
| `dca_trio.py` | `docs/research/DCA_TRIO.md` |
| `make_charts.py` / `make_dashboard.py` | `docs/dashboard.html` |

## Files

| File | What it does |
|---|---|
| `common.py` | Loads OHLCV, RSI, exposure, costs and metrics |
| `baselines.py` | HODL, SMA200, MOM90, RSI, Donchian and vol targeting |
| `validate.py` | Family of 22 configurations with daily exposure (reference) |
| `onchain.py` | Point-in-time on-chain features from `obm` capa3 |
| `validate_entry.py` | Aligned harness: sizing on entry, train/holdout, on-chain |
| `validate_donchian.py` | Donchian entry-sized vs SMA50, 2017-10-16 → 2026 |
| `validate_regime.py` | SMA200/ADX filters on SMA50_VT7.5 |
| `dca.py` | Passive DCA vs lump sum benchmark |
| `out/` | Generated results (ignored by git) |

## Input data

- `user_data/data/binance/BTC_USDT-1d.feather` (price).
- `data/external/obm_capa3/*.csv` (on-chain, 2009-2026-10-08).

The aligned harness uses daily candles and log returns. Binance data
starts on 2017-08-17; there is no 2016 from Binance. The on-chain holdout ends on
2026-10-08 due to `obm_capa3` coverage.

## Costs

- 10 bps per side by default (`--cost-bps`).
- In `validate.py`: cost on daily turnover.
- In `validate_entry.py`: cost on entry and exit, without daily rebalancing.
- No slippage, funding or market impact.

## Validation

`validate.py` (reference, daily exposure):

- Anchored walk-forward with 5 folds.
- DSR with N = 22 configurations.
- PBO/CSCV with 8 blocks.
- `oos_last` is the last 20% of the same sample; **it is not a real holdout**.

`validate_entry.py` (aligned with the strategy):

- Volatility sizing only on entry; the position is held until the exit.
- Train: 2017-08-17 → 2024-12-31.
- Holdout: 2025-01-01 → 2026-10-08.
- Selection only with train; the holdout is reported, not used for choosing.
- DSR with 27 trials (22 previous + 5 new) and PBO of the family of 5.

## Aligned results

| Variant | Train Sharpe | Train max DD | Holdout Sharpe | Holdout ann_log | Holdout max DD |
|---|---:|---:|---:|---:|---:|
| SMA50_VT10 | 1.207 | -20.1% | 0.507 | 0.045 | -9.7% |
| + CDD filter | 1.215 | -20.0% | 0.529 | 0.047 | -9.4% |
| + Fees filter | 1.205 | -19.9% | 0.507 | 0.045 | -9.7% |
| + CDD size | 1.190 | -18.5% | 0.424 | 0.036 | -9.9% |
| + Hashrate filter | 1.198 | -20.2% | 0.593 | 0.052 | -8.2% |

On-chain family PBO: **0.900**. No material improvement; not promoting.

## Entry-sized vol target variants

`validate_entry.py --family voltarget`:

| Variant | Train Sharpe | Train max DD | Holdout Sharpe | Holdout max DD | Verdict |
|---|---:|---:|---:|---:|---|
| SMA50_VT10 | 1.207 | -20.1% | 0.507 | -9.7% | ok, borderline |
| SMA50_VT7.5 | 1.185 | -15.7% | 0.513 | -7.4% | ok |
| SMA50_VT5 | 1.154 | -11.2% | 0.518 | -5.0% | weak (t 3.135 < 3.144) |

Family PBO: **0.371**. `VT7.5` is the best trade-off: it enters the 15-20%
budget and keeps the holdout Sharpe. `VT5` is too conservative (it does not pass the
t-hurdle). `VT10` is borderline. Paper uses VT7.5 since 2026-11-13.

## Reference results (`validate.py`)

| Strategy | Net Sharpe | Max DD | DSR | Last OOS | Verdict |
|---|---:|---:|---:|---:|---|
| SMA50_VT10 | 1.321 | -14.6% | 0.973 | 0.264 | ok |
| SMA50_VT15 | 1.303 | -21.1% | 0.969 | 0.245 | ok |
| SMA50_VT20 | 1.286 | -27.3% | 0.964 | 0.227 | ok |
| DONCH20_VT20 | 0.986 | -28.5% | 0.797 | -0.764 | weak |

These results are from the variant with daily exposure, **not** from the strategy
implemented in paper. The aligned harness shows more drawdown (-20.1% train).

## Regime filters

`validate_regime.py` tests SMA50_VT7.5 with SMA200 and ADX25 filters from 2018-03-05.
The filters lower drawdown but worsen holdout; PBO 1.000. None is
promoted. Details in `docs/archive/REGIME_TEST.md`.

## Donchian entry-sized

`validate_donchian.py` compares Donchian 20 + VT7.5/10 against SMA50_VT7.5, with
metrics from 2017-10-16 to 2026-11-12. Donchian loses on holdout; the SMA50
control remains better. Details in `docs/archive/DONCHIAN_TEST.md`.

## DCA benchmark

`dca.py` compares lump sum, weekly/monthly DCA and variants with SMA200. In 2017-2026
lump sum wins (ROI 1,566% vs 370%), but DCA reduces the max drawdown (-68% vs
-83%). It is accumulation, not alpha. Details in `docs/archive/DCA_TEST.md`.

## On-chain

`onchain.py` computes, from `obm_capa3`:

- `cdd_z30`: 30d z-score of CDD.
- `fees_z30`: 30d z-score of fees.
- `hashrate_z30`: 30d z-score of hashrate.

All use the previous day's value (`shift(1)`). NUPL and MVRV Z need realized
value, which is not in the audit-only copy. The tested filters/sizing did not improve
robustly; PBO 0.900.

## Reproduce

```bash
make download
make baselines
make validate
make validate-entry
make validate-entry-vol
make validate-donchian
make validate-regime
make dca
```

Outputs in `research/out/`:

- `baselines.csv`
- `validation_summary.csv`
- `validation_walkforward.csv`
- `validation_entry_summary.csv`
- `validation_entry_walkforward.csv`
- `validation_entry_vol_summary.csv`
- `validation_entry_vol_walkforward.csv`
- `validation_donchian_summary.csv`
- `validation_donchian_walkforward.csv`
- `validation_regime_summary.csv`
- `validation_regime_walkforward.csv`
- `onchain_features.csv`
- `dca_summary.csv`

## Limitations

- One asset, daily data, ~3-5 market cycles.
- The 2025-2026 holdout was already known from previous studies; it is not a virgin holdout.
- The on-chain family has PBO 0.900; "ok" by DSR/t-stat is not enough.
- No promoted on-chain features; the tested ones did not improve.
- No slippage.
- Paper is the real out-of-sample validation.

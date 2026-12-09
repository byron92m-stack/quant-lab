# BTC event study: buying sell-offs and low sweeps

**Question:** after a sharp down day or a sweep of the prior low, what did BTC do
next in the 2018-2026 sample?

This is a **descriptive** study with fixed, ex-ante definitions. There is no
threshold search and no parameter optimization. The point is to test the
"buy the dip" instinct against the sample, not to build a signal.

## Definitions

| Event | Definition |
|---|---|
| `drop_15` | Daily close-to-close return <= **-15%** |
| `sweep_20` | Low below the prior **20-day** low, close back above it |
| `breakdown_20` | Close below the prior 20-day low (control group) |

Forward returns are measured at 1, 3, 5, 10 and 20 trading days. The baseline is
the unconditional return over the same horizon. Data: BTCUSDT daily,
2018-01-01 -> 2026-12-08. Costs and slippage are not included.

## Results

### `drop_15` (n = 4)

Dates: 2018-01-16, 2018-02-05, 2020-03-12, 2022-06-13. All four are in the
train window; there is no holdout observation.

| Horizon | Mean | Median | Hit rate | Baseline mean | Excess |
|---:|---:|---:|---:|---:|---:|
| 1d | +6.43% | +5.54% | 75% | +0.10% | +6.34 pp |
| 5d | +5.95% | +8.23% | 75% | +0.45% | +5.50 pp |
| 10d | +15.22% | +11.45% | 75% | +0.96% | +14.26 pp |
| 20d | +6.54% | +12.04% | 50% | +2.10% | +4.43 pp |

The sample says the average -15% day was followed by a bounce. But **n = 4**, all
before 2023, and the dispersion is huge. This is not enough evidence to trade.

### `sweep_20` (n = 148)

| Window | Horizon | Mean | Median | Hit rate | Baseline mean |
|---|---:|---:|---:|---:|---:|
| Full | 5d | **-0.90%** | -0.80% | 44.9% | +0.45% |
| Full | 10d | **-1.09%** | -0.48% | 48.3% | +0.96% |
| Train | 5d | -0.48% | -0.26% | 48.5% | +0.68% |
| Holdout | 5d | **-2.08%** | -3.01% | **34.9%** | -0.40% |
| Holdout | 10d | **-3.37%** | -2.39% | **34.9%** | -0.63% |

The "sweep and reclaim" did **not** work as a long signal. On average it was
followed by more weakness than the baseline, and in the 2025-26 holdout the
hit rate was only 35%. The sweep is a warning, not an entry.

### `breakdown_20` (n = 122)

| Window | Horizon | Mean | Median | Hit rate | Baseline mean |
|---|---:|---:|---:|---:|---:|
| Full | 5d | +0.24% | +1.14% | 57.0% | +0.45% |
| Train | 5d | +1.04% | +1.48% | 62.4% | +0.68% |
| Holdout | 5d | **-1.64%** | -1.31% | 44.4% | -0.40% |
| Holdout | 10d | **-2.10%** | -1.77% | 45.7% | -0.63% |

The sign flips between train and holdout. In the full sample the average is
slightly positive but below baseline; in 2025-26 it is negative. There is no
stable edge.

## What this means

1. **The only positive "buy the dip" evidence is four crash days.** It is an
   anecdote, not a rule.
2. **Buying a low sweep was a losing trade in this sample**, especially in the
   holdout. The 40,000 limit was a sweep/limit buy without confirmation; the
   data does not support it.
3. **Waiting for a reclaim is different from buying the low.** The study does
   not test the reclaim entry; it tests the sweep itself. The playbook requires
   a close back above the level, not a limit below it.
4. **The regime matters.** The 2025-26 bear dominates the holdout; signals that
   worked in 2019-2021 often failed there.

## Caveats

- Events overlap: consecutive sweep days are not independent observations. The
  effective sample is smaller than `n`.
- `drop_15` has only four events; any mean is dominated by one or two dates.
- Daily bars hide intraday wicks; the paper broker (Coinbase) and Binance differ
  slightly (40,787.96 vs 40,832.87 on 2026-12-05).
- No costs, slippage or funding; a real strategy would need all three.
- No significance test is claimed. The output is a map of the sample, not proof
  of an edge.
- The thresholds are fixed before looking, but they are still choices. Do not
  tune them to make the result look better.

## Reproduce

```bash
make btc-event-study
```

Output: `research/out/btc_event_study.json` (gitignored) and the table above.

## Link to the playbook

The event study supports the playbook rules:

- do not buy a sweep without a reclaim;
- do not use a limit below the low as a substitute for a trigger;
- require confirmation and a stop below the structure;
- judge a setup over many trades, not over the last one.

See [`risk/PLAYBOOK.md`](../../risk/PLAYBOOK.md) and the
[post-mortem](../../risk/POSTMORTEM_2026-12.md).

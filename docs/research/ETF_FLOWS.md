# BTC ETF flows: data and first analysis

**Question:** do US spot BTC ETF flows add information for BTC trades, or are
they mostly a coincident narrative?

This is a **descriptive** study, not a signal. The flow data is a manual CSV from
Farside Investors; the analysis is reproducible with `make etf-flows`.

## Data

- **Source:** Farside Investors, US spot BTC ETFs.
  - https://farside.co.uk/bitcoin-etf-flow-all-data/
  - https://farside.co.uk/btc/
- **Coverage:** 2024-01-11 -> 2026-12-08 (daily, USD millions).
- **Funds:** IBIT, FBTC, BITB, ARKB, BTCO, EZBC, BRRR, HODL, BTCW, MSBT, GBTC, BTC
  (Grayscale Mini).
- **Units:** USD millions; negative = net outflow.
- **Local file:** `data/external/etf_flows/btc_etf_flows.csv` (gitignored).
  Update manually after the US close; see
  `data/external/etf_flows/README.md`.
- **Provenance:** `make etf-flows` writes
  `data/external/etf_flows/manifest.json` (source, URL, rows, range, SHA-256).
  `make etf-flows-check` verifies it; `make verify-data` runs the same check.

### Timing and look-ahead

The flow for day T is published **after the US close**. The analysis therefore
enters at the **close of T+1** and exits h days later. It never uses the flow of
T to trade the close of T.

## Latest reading

As of **2026-12-08**:

| Metric | Value |
|---|---:|
| 1-day net flow | **+418.2** |
| 5-day cumulative | **-428.9** |
| 10-day cumulative | -2,240.2 |
| 20-day cumulative | **-5,464.2** |
| 5-day ex-GBTC | -347.2 |
| 5-day z-score (vs 60d) | **+0.02** |
| Breadth (funds with inflow) | 17% |

The last two sessions were positive (+214.0 on Dec 7, +418.2 on Dec 8), but the
5-day and 20-day totals are still negative. This is a **two-day bounce in flows**,
not a regime change.

## Conditional forward returns

Five-day forward BTC return, entry at the close of T+1:

| Regime | n | Mean | Median | Hit rate | Baseline mean | Excess |
|---|---:|---:|---:|---:|---:|---:|
| 5d flow > 0 | 437 | +1.02% | +0.47% | 53.3% | +0.34% | +0.67 pp |
| 5d flow < 0 | 285 | **-0.63%** | -0.17% | 48.4% | +0.34% | -0.98 pp |
| 5d z-score >= +1 | 133 | +0.56% | +0.13% | 52.6% | +0.34% | +0.22 pp |
| 5d z-score <= -1 | 146 | **-2.24%** | -1.46% | **39.0%** | +0.34% | -2.59 pp |
| Weak rally (price up, flows down) | 56 | **-1.21%** | -1.38% | 42.9% | +0.34% | -1.55 pp |
| Accumulation (price down, flows up) | 119 | **+2.00%** | +0.90% | 55.5% | +0.34% | +1.65 pp |

### Lead-lag

| Pair | Correlation |
|---|---:|
| Flow T vs same-day return | **+0.424** |
| Flow T vs next-day return | +0.020 |
| 5d flow vs next 5d return | +0.136 |

The flow is mostly **contemporaneous** with price. The next-day correlation is
effectively zero. The 5-day regime has a weak positive relationship, but it is
not a standalone timing signal.

## Reading

1. **Flows confirm, they do not lead.** The same-day correlation is high; the
   next-day correlation is ~0. A flow print is a narrative update, not a
   next-open signal.
2. **The 5-day regime has some information.** Positive 5d flows were followed by
   better 5d returns than negative flows; the spread is ~1.6 pp.
3. **Extreme outflows are a warning.** After a 5d z-score <= -1, the average next
   5d return was -2.24% with a 39% hit rate. This is the strongest pattern in the
   sample, but also the most regime-dependent.
4. **Divergences matter.** Price up with negative flows ("weak rally") was
   followed by -1.21% on average; price down with positive flows
   ("accumulation") by +2.00%. Both are small samples within a single 2024-2026
   window.
5. **GBTC distorts the total.** Ex-GBTC flows are reported because GBTC's
   high-fee outflows can dominate the headline.

## Use in the playbook

Flows are a **filter**, not a trigger:

- Do not short a support bounce only because flows are negative; require the
  level to break.
- Do not buy a resistance break only because flows are positive; require price
  confirmation.
- Prefer longs when 5d flows are positive or accumulation is present; prefer
  fades when 5d flows are negative and price is diverging.
- Record the flow regime **at the fill** (1d, 5d, 20d, ex-GBTC, z-score) in the
  journal; the post-mortem can then separate "level failed" from "flow regime
  changed".

## Caveats

- Overlapping forward windows: the `n` values are not independent observations.
  No significance test is claimed.
- 2024-2026 includes very different regimes (ETF launch, 2024 bull, 2025-26
  bear). The conditional means are sample-specific.
- Farside data is auto-generated and can be revised; cross-check with SoSoValue,
  CoinGlass or CoinShares.
- US spot ETFs only; no global funds, no futures ETFs.
- No costs, slippage or funding; the table is descriptive.
- The flow of T is known only after the close; the analysis respects that, but
  it still cannot capture the immediate post-close reaction.

## Reproduce

```bash
make etf-flows
make etf-flows-check
```

Output: `research/out/etf_flows.json` (gitignored), the manifest, and the tables
above. `make verify-data` also checks the ETF manifest when the CSV is present.

# BTC positioning: funding, basis, OI and sentiment

**Question:** is the BTC move supported by positioning, or is it crowded and
fragile?

This is a **regime filter**, not a signal. The data comes from the external
manual route; every file has a manifest and a checksum check.

## Data

| Series | Source | Frequency | Objective |
|---|---|---|---|
| Funding | Binance USD-M | 8h | Crowding / carry |
| Spot / perp 8h | Binance | 8h | Basis |
| Open interest | Binance USD-M | Daily (30d history) | Leverage / crowding |
| Fear & Greed | Alternative.me | Daily | Sentiment |
| Liquidations | Manual export | Daily, optional | Flush / deleveraging |

Timing: funding is known at the 8h settlement; daily OI/F&G are known after the
day. The report uses the latest complete observations; it does not claim
intraday predictive power.

## Latest reading

As of **2026-12-09**:

| Metric | Value | Percentile |
|---|---:|---:|
| Funding, last | **+4.8% ann** | 55.8% (1y) |
| Funding, 7d mean | +1.8% ann | — |
| Funding, 30d mean | +4.3% ann | — |
| Basis, last | **-3.7 bp** | 85.9% (1y) |
| Basis, 7d mean | -5.2 bp | — |
| Open interest | **109,544 BTC ($5.18b)** | 83.3% (30d) |
| OI, 7d change | **+7.3%** | — |
| Fear & Greed | **5 (Extreme Fear)** | 0.8% (1y) |
| Liquidations | not available | — |

Flags: **extreme fear**, **negative basis**.

## Reading

1. **Funding is not crowded.** +4.3% annualized over 30 days is low; longs are not
   paying a large premium. This is not a classic crowded-long setup.
2. **Basis is slightly negative.** Perp trades at a small discount to spot. The
   percentile is high because the last year has often been more negative, not
   because basis is bullish.
3. **Open interest is high-ish** (+7.3% in 7 days, 83rd percentile of the last
   30 days). High OI with low funding means leverage is building without a
   long-premium; the market is fragile to a squeeze in either direction.
4. **Fear is extreme** (5/100). Contrarian bounces are common from here, but
   “extreme fear” can persist; it is not a buy trigger.
5. **Liquidations are missing.** Without them, the deleveraging flag cannot
   confirm a flush; the manual CSV is optional.

## What it means for the open trades

- **Short 52,200:** extreme fear + negative basis + low funding is a poor
  backdrop for adding short size. The level is still resistance, but a squeeze
  is a real risk. Keep the stop at 54,800; do not add.
- **Long 47,400:** fear supports a contrarian bounce, but high OI means stops can
  be swept. The 44,600 stop is below the 44-45k HVN; size stays at 1%.
- **Short 59,400:** if the squeeze extends, the POC is reachable; the 61,800 stop
  is essential. Low funding means the rally is not purely leverage-driven, so do
  not assume it must fail.

## Rules derived

These are filters, not entries:

- **No new long** if funding 30d > **+20% ann** and OI percentile > **80%**
  (crowded long at resistance).
- **No new short** if funding 30d < **-10% ann** and OI percentile > **80%**
  (crowded short at support).
- **Extreme fear (<20) + negative basis:** do not initiate shorts without a
  clear rejection; squeeze risk is elevated.
- **Extreme greed (>80):** do not initiate longs without a clear reclaim;
  reversal risk is elevated.
- **OI +10% in 7d with price stalling:** reduce size or wait; deleveraging risk.
- Record funding, basis, OI percentile and F&G **at the fill** in the journal.

The thresholds are heuristics, not optimized. They exist to stop obvious
mistakes, not to predict the next candle.

## Caveats

- Funding and basis are exchange-specific (Binance here).
- Binance OI history in this endpoint is only 30 days; the 30d percentile is a
  short window.
- Liquidations are manual and optional; absent means the flag is unavailable.
- F&G is a survey/index, not a flow; it can stay extreme for weeks.
- No costs, slippage or funding carry are modeled in this report.
- The flags are descriptive; the trade still needs a price trigger and a stop.

## Reproduce

```bash
make positioning-refresh   # fetch + manifests
make positioning           # regime report
make positioning-check     # verify checksums
```

Output: `research/out/positioning.json` (gitignored) and the tables above.

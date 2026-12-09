# Post-mortem: 10x BTC long, December 2026

Anonymized review of one closed **paper** trade and the pending order that
followed it. The point is not the P&L (about -1% of the account); it is the
trade structure. All times are chart time (UTC-5).

> Paper account, 100,000 USD simulated equity. No real money, no exchange keys.
> This is an educational review, not investment advice.

## Summary

A long at ~45,000 with a stop at 42,000 and a take-profit at 50,000 was stopped
out at 42,002.70. The low came 2.5 hours later at 40,787.96 and the market then
rallied toward 50,000. The direction was right; the structure was not.

The stop was not a liquidation. At 10x, liquidation would have been ~40,717,
only ~71 USD below the low. The stop saved roughly 499 USD relative to a full
liquidation, but a 3x position with a stop below the wick would have survived
and reached the target.

## What the account did

| Time | Price | Event |
|---|---:|---|
| Dec 4, 18:40 | 45,000 | buy limit 0.33 BTC; SL 42,000; TP 50,000 |
| Dec 4, 18:52 | 44,991.59 | filled |
| Dec 5, 05:33 | 42,002.70 | stop filled; TP cancelled |
| Dec 5, 08:00 | **40,787.96** | low of the move; stop already out |
| Dec 5, 11:25 | ~43,000 | new buy limit 0.25 BTC @ 40,000; SL 36,000; TP 50,000 |
| Dec 12, 11:25 | — | pending order expires |
| Dec 9 | ~49,660 | pending 40,000 order still working, ~19% below spot |

## Trade math

| Item | Value |
|---|---:|
| Entry / exit | 44,991.59 / 42,002.70 |
| Size | 0.33 BTC |
| Notional | 14,847.22 USD |
| Leverage / margin | 10x / 1,485 USD |
| Stop distance | 6.67% |
| Loss | **-986.33 USD** |
| Return on notional | -6.64% |
| Return on margin | **-66.4%** |
| Return on equity | -0.99% |
| R multiple | **-1.00 R** |

The risk was **1.0% of the account**. That part was correct: the loss did not
damage the account. The problem was how the position was built, not how much
was risked.

## Stop vs liquidation

For a long with isolated margin:

```text
liquidation = entry * (1 - 1/leverage + maintenance_margin)
            = 44,991.59 * (1 - 0.10 + 0.005)
            = 40,717.42
```

The low was **40,787.96**, only **70.54 USD** above liquidation (0.16% of entry).
The stop at 42,000 was **2.85% of entry above liquidation**: executable, but with
almost no room. The stop did its job; 10x made the job impossible to do well.

## Pending order: the same flaw

The order placed after the stop was:

| Item | Value |
|---|---:|
| Buy limit | 40,000 |
| Size | 0.25 BTC |
| Leverage / margin | 10x / 1,000 USD |
| Stop | 36,000 |
| Take profit | 50,000 |
| Liquidation at 10x | **~36,200** |

The stop at 36,000 is **below liquidation**. If the order fills, the exchange
liquidates at ~36,200 before the stop executes. The real risk is roughly
`(40,000 - 36,200) * 0.25 = 950 USD`, or **95% of the margin**, not the 10%
implied by the stop distance. The order is still working and expires on
Dec 12; at ~49,660 it is ~19% below spot.

## Why it failed

1. **Entry into a falling knife.** The buy limit filled at ~45,000 on a day BTC
   fell from 52,853 to 42,000. There was no confirmation of a low.
2. **Stop at an obvious level.** 42,000 was the prior day's low, a round number
   and a liquidity pocket. It was swept at 42,002.70, then price went to
   40,787.96 and reversed.
3. **10x left no room for a wider stop.** The stop had to be inside the noise
   because liquidation was only ~9.5% below entry. A survivable stop at 40,000
   was impossible at 10x.
4. **Re-entry after the move.** The 40,000 order was placed at 11:25, after the
   08:00 low and after the rebound had started. The limit missed the low by
   ~2% and the market never came back.
5. **The R:R was an illusion.** 3,000 risk to 5,000 reward is 1.67 R, but only
   because the stop was inside the wick. A stop below the structure at 40,000
   gives 1.00 R to the same 50,000 target.
6. **The pending order repeats the leverage error.** A 10x position with a 10%
   stop is a liquidation, not a stop.

## What worked

- Risk was capped at ~1% of equity; the account survived a -66% margin loss.
- The bracket/OCO orders existed from the start: no naked position.
- The stop prevented a full liquidation (by ~71 USD).
- It was paper. The lesson cost 986 simulated USD, not real money.

## Counterfactual: same thesis, survivable structure

| | Original | 3x, stop below structure |
|---|---:|---:|
| Entry | 45,000 | 45,000 |
| Size | 0.33 BTC | 0.20 BTC |
| Leverage | 10x | 3x |
| Margin | 1,485 | 3,000 |
| Stop | 42,000 (-6.7%) | 40,000 (-11.1%) |
| Risk | 986 (-1.0%) | 1,000 (-1.0%) |
| Liquidation | 40,717 | 30,225 |
| Low 40,788 | stopped | survives |
| TP 50,000 | +1,653 | +1,000 |
| R multiple | 1.67 | 1.00 |

The 3x version risks the same 1% of the account but **survives the wick**. It
gives up the extra reward because the stop is wider; that is the honest price
of a stop that can actually execute.

A better expression of the same idea is a lower entry or a higher target, not a
tighter stop:

- Entry 42,000 after a reclaim, stop 40,000 (-4.8%), target 50,000 (+19.0%):
  R:R ~4.0.
- Scale in at 45,000 / 43,000 / 41,000 with one stop below 39,500: average
  ~43,000, risk ~8.1%, target 50,000 (~16.3%), R:R ~2.0.

## Opportunity cost

At ~49,660:

- The closed 0.33 BTC long would have been **+1,540** (at 50,000: +1,653).
- The pending 0.25 BTC order, if filled at 40,000, would have been **+2,415**
  (at 50,000: +2,500).
- Realized result: **-986**.

The swing between the executed trade and the intended plan is roughly
**3,400 USD**. That is the cost of the structure, not of the direction.

## Rules derived

The full ruleset is in [`PLAYBOOK.md`](PLAYBOOK.md). The short version:

1. Risk 0.5-1% of equity per trade.
2. Leverage 2-3x maximum; spot preferred.
3. Stop below the structure, not at the prior low or a round number.
4. The calculator must say the stop is executable; otherwise reduce leverage
   or skip the trade.
5. After a stop, wait for a new trigger; do not place a limit below the low
   after the flush.
6. Require R:R >= 1.5 with a stop that survives the recent range; otherwise
   the trade is not worth taking.
7. Journal the trade before and after; review the stats, not the story.

## Reproduce the math

```bash
make position-size EQUITY=100000 RISK=1 ENTRY=45000 STOP=42000 LEV=10 TP=50000
make position-size EQUITY=100000 RISK=1 ENTRY=45000 STOP=40000 LEV=3 TP=50000
make position-size EQUITY=100000 RISK=1 ENTRY=40000 STOP=36000 LEV=10 TP=50000
```

The third command exits non-zero: the stop is below liquidation.

## Caveats

- One trade is an anecdote, not evidence. The journal and the event study are
  the tools that turn anecdotes into a sample.
- The 0.5% maintenance-margin assumption is an approximation; exchanges differ.
- The low and the fill are from the paper broker's data; Binance daily data
  shows a slightly different low (40,832.87).
- Result is paper-only. Nothing here is financial advice.

# Manual trading playbook

Rules for discretionary BTC trades around the research lab. The lab itself
stays **paper-only**: no live orders, no exchange keys, no real money. This
playbook is a personal risk process, not a promise of edge and not financial
advice.

The goal is not to predict better. It is to make the same mistake expensive only
once, and to collect enough journaled trades to know which setups survive.

## 1. Hard limits

| Rule | Limit |
|---|---|
| Risk per trade | **0.5-1.0% of equity** |
| Leverage | **2-3x maximum**; spot preferred |
| Concurrent positions | 1 |
| Concurrent risk | <= 2% of equity |
| Daily loss limit | -2% -> stop for the day |
| Weekly loss limit | -5% -> stop, review the journal |
| Monthly loss limit | -8% -> stop, paper only until the review |
| Drawdown from peak | -10% -> half size; -15% -> stop and review |
| Stop executable | liquidation must be **at least 1.5x the stop distance** away |
| R:R to first target | >= 1.5 |
| Re-entry after a stop | no entry for 24h; new trigger required |

If a rule and a feeling disagree, the rule wins. If the rule is wrong, change it
after the review, not in the middle of a trade.

## 2. Pre-trade checklist

Do not open a position until every box is true.

- [ ] **Regime:** for longs, price is above the 200-day SMA, or there is a
      confirmed higher low after a downtrend. No longs in a free fall.
- [ ] **Setup:** one named setup (pullback, reclaim, breakout-retest, range
      low). "It looks cheap" is not a setup.
- [ ] **Trigger:** a specific price or close that confirms the setup. A limit
      order alone is not a trigger.
- [ ] **Invalidation:** a specific level where the idea is wrong. The stop goes
      beyond that level, not at a round number.
- [ ] **Stop distance:** >= 1.5x ATR(14), or beyond the recent swing. If the
      stop is closer than 2%, skip.
- [ ] **Liquidation check:** the calculator says `Stop executable: YES`.
- [ ] **Size:** comes from risk and stop distance, not from available margin.
- [ ] **R:R:** >= 1.5 to the first target with the actual stop.
- [ ] **Event risk:** no entry immediately before macro events or known
      catalysts; no entry during a >5% daily drop without a confirmation.
- [ ] **Journal:** the pre-trade row is written before the order is placed.

## 3. Positioning filters (BTC)

Before a BTC entry, run `make positioning` and record funding, basis, OI
percentile and F&G in the journal. These are filters, not triggers.

- **No new long** if 30d funding > **+20% annualized** and OI percentile > **80%**
  (crowded long).
- **No new short** if 30d funding < **-10% annualized** and OI percentile > **80%**
  (crowded short).
- **Extreme fear (<20) + negative basis:** do not initiate shorts without a clear
  rejection; squeeze risk is elevated.
- **Extreme greed (>80):** do not initiate longs without a clear reclaim.
- **OI +10% in 7 days with price stalling:** reduce size or wait; deleveraging
  risk.
- **Missing liquidations:** the deleveraging flag is unavailable; do not assume
  it is false.

## 4. Entry rules

A long is allowed only when at least one of these is true:

1. **Pullback in an uptrend:** price above the 200-day SMA, pullback to a
   defined support, bullish rejection or reclaim.
2. **Reclaim after a breakdown:** price closes back above the broken level and
   holds it for one daily close.
3. **Breakout-retest:** breakout above a range, retest holds, stop below the
   retest low.
4. **Range low with confirmation:** a sweep of the range low followed by a
   close back inside the range; not the sweep itself.

A long is **not** allowed because:

- price fell a lot;
- a round number is near;
- the last trade was a loss and you want it back;
- funding is negative or the crowd is short;
- a 10x position "only needs a small move".

## 5. Exit rules

- **Stop:** fixed at the invalidation level. Never widen it. Move it to
  breakeven only after +1R and a confirmed higher low.
- **First target:** take 50% at +1R, or use a fixed target >= 1.5R. Do not move
  the target mid-trade without a new thesis.
- **Trail:** after +1R, trail below the last higher low or the 20-day EMA.
- **Time stop:** if the thesis needs a move within N days and it has not
  happened, exit. N is defined before entry (default 10 trading days).
- **Thesis stop:** if the reason for the trade disappears (regime change, broken
  level, news), exit even if the stop is not hit.

## 6. Re-entry rules

- After a stop, wait **24 hours** and require a **new trigger**.
- Do not place a limit below the low after a flush. If the level is interesting,
  set an alert and reassess when price gets there.
- Maximum **two attempts** per idea. After two stops, stand aside and review.
- Never increase size after a loss to recover it.
- Never move the stop to "give it room". If it needs more room, the size was too
  big or the stop was in the wrong place.

## 7. Account circuit breakers

| Trigger | Action |
|---|---|
| -2% day | Close the platform for the day; write the journal |
| -5% week | No new trades until the weekly review |
| -8% month | Paper only for the next month |
| -10% from peak | Half size until a new equity high |
| -15% from peak | Stop; full review of rules and journal |
| 3 consecutive losses | Half size for the next 3 trades |
| Rule broken | No new trade for 24h; write what happened |

The circuit breakers are not suggestions. They are the reason the account is
still there after a bad week.

## 8. Journal

Every trade gets one row, before and after. Template:
[`journal_template.csv`](journal_template.csv). Instructions:
[`JOURNAL.md`](JOURNAL.md).

Pre-trade fields: date, symbol, side, setup, rule_id, entry, stop, take_profit,
size, leverage, risk_amount, R:R, thesis, invalidation.
Post-trade fields: exit, pnl, r_multiple, fees, rule followed (yes/no), mistake,
lesson.
Context fields: ETF flow 5d/20d, funding 30d, basis, OI percentile, F&G and flags.

Before the entry, run `make etf-flows` and `make positioning`, then
`make journal-context` after writing the row. The helper uses only data
available on or before `date_open`.

```bash
make journal-context JOURNAL=state/manual_journal.csv
make journal-stats JOURNAL=state/manual_journal.csv
```

Review weekly:

- win rate, expectancy in R, profit factor, max drawdown;
- stats by setup and by rule;
- rule adherence: how many trades followed the checklist?
- the three worst trades: which rule would have prevented them?

## 9. Promotion gate to real money

The repo stays paper-only. If you decide to trade real money, it is outside this
repo and your responsibility. Before that, require:

- **30-50 closed paper trades**, or at least 20 per setup;
- positive expectancy after fees and slippage;
- profit factor > 1.2;
- max drawdown within the budget (<= 10-15%);
- rule adherence >= 90% (journaled, not remembered);
- at least one full review cycle (weekly and monthly).

Then start real at **10-25% of the intended size**, with risk capital only, and
scale only after 20+ real trades with similar stats. If the stats degrade, go
back to paper. Never skip the gate because the last trade was a winner.

## 10. Common failure modes

- 10x leverage with a stop inside the daily range.
- A stop at the prior low or a round number, where liquidity sits.
- Buying a sweep without a reclaim; the event study shows sweeps were followed
  by more weakness in this sample.
- Re-entering below the low after the flush, when the move has already happened.
- Moving the stop, averaging down, or doubling size after a loss.
- Judging a rule by one trade, or by the last three trades.
- Mixing the discretionary P&L with the systematic paper portfolio.

## 11. Disclaimer

This is an educational risk process for a paper-trading lab. It is not
financial advice, not a signal service, and not a guarantee. Markets can gap
through stops; liquidation prices are exchange-specific; past samples are small.
If you trade real money, use only what you can afford to lose.

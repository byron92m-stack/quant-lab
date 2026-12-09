# Pre-registered experiment: three BTC limits, December 2026

Status: **open** (orders placed 2026-12-09, paper account).
Purpose: test whether the three limit zones from the 2026-12 analysis behave as
expected, and separate **process** from **outcome** in the post-mortem.

> Paper only. No real money, no keys. This is a test of the rules, not a
> prediction contest.

## Deviation from the playbook

The playbook cap is 3x leverage and 2% concurrent risk. The TradingView paper
account is fixed at **10x**, and the three orders are live at once:

- risk is still **1% per trade** because size comes from the stop distance;
- total concurrent risk is **~3.0%** if all three stop out;
- liquidation buffers are thinner at 10x, but all three stops are executable.

This is a deliberate experiment, not a new rule. The post-mortem must say so.

## The three orders

| # | Side | Limit | Stop | TP1 | TP2 | Size | Margin (10x) | Liquidation | Risk |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Short | 52,200 | 54,800 | 47,800 | 44,800 | 0.385 BTC | 2,009.70 | 57,159 | 1,001 |
| 2 | Long | 47,400 | 44,600 | 51,800 | 55,400 | 0.357 BTC | 1,692.18 | 42,897 | 1,000 |
| 3 | Short | 59,400 | 61,800 | 55,400 | 52,000 | 0.417 BTC | 2,476.98 | 65,043 | 1,001 |

Total margin if all fill: **6,178.86**. Total risk if all stop: **~3,002**
(3.0% of the 99,013.67 equity).

### Order ids

| # | Parent order | TP order | SL order | Placed | Expiry |
|---|---|---|---|---|---|
| 1 | 3914632660 | 3914632662 | 3914632661 | 2026-12-09 08:58:50 | 2026-12-16 08:58:50 |
| 2 | 3914634246 | 3914634248 | 3914634247 | 2026-12-09 08:59:12 | 2026-12-16 08:59:12 |
| 3 | 3914634998 | 3914635000 | 3914634999 | 2026-12-09 08:59:21 | 2026-12-16 08:59:21 |

## Thesis for each order

### 1. Short 52,200

- **Level:** 51-53k volume shelf (first supply above spot).
- **Trend:** price below SMA20/50/200; ADX 54 with -DI dominant.
- **Expected:** the bounce fails at the shelf; price returns to 47.8k, then 44.8k.
- **Invalidation:** daily close above 55k or a clean break of 56k.

### 2. Long 47,400

- **Level:** 30d VAL 47,208 and 14d VAL 46,775; 44-45k HVN below.
- **Context:** oversold bounce from 40.8k; mean reversion, not a trend trade.
- **Expected:** the value-area low holds; price returns to 51.8k, then 55.4k.
- **Invalidation:** daily close below 46,800, or a breakdown with volume.

### 3. Short 59,400

- **Level:** 30d POC 59,427, 90d VAL 59,924; HVN 59.4-60.5k.
- **Context:** if the bounce extends into the major POC without a regime change,
  it is a premium short.
- **Expected:** rejection at the POC; price returns to 55.4k, then 52k.
- **Invalidation:** daily close above 61,800 or a strong break of 60.5k.

## Flow context at entry

Latest complete Farside print before the orders (2026-12-08 close):

| Metric | Value |
|---|---:|
| 1-day net flow | +418.2m |
| 5-day cumulative | -428.9m |
| 20-day cumulative | -5,464.2m |
| 5-day ex-GBTC | -347.2m |
| 5-day z-score | +0.02 |
| Breadth | 17% |

Two positive sessions (+214.0m and +418.2m) inside a 20-day outflow. That is a
short-term headwind for the two shorts and short-term support for the long, but
it is not a flow regime change. Record these values in the post-mortem; the
analysis lives in `docs/research/ETF_FLOWS.md`.

## Positioning context at entry

Latest `make positioning` before the orders (2026-12-09):

| Metric | Value |
|---|---:|
| Funding, last | +4.8% ann |
| Funding, 30d mean | +4.3% ann |
| Basis, last | -3.7 bp |
| Open interest | 109,544 BTC ($5.18b) |
| OI, 7d change | +7.3% |
| F&G | 5 (Extreme Fear) |
| Flags | extreme fear, negative basis |

Low funding says longs are not crowded; high-ish OI plus extreme fear says the
market is fragile to squeezes in both directions. That is a warning against
adding size to either short, not a reason to flip long. Record these values in
the post-mortem.

## Evaluation protocol

For each order, record:

1. **Fill:** did the limit fill before expiry? Fill time and price.
2. **Outcome:** did TP1 hit before SL? R multiple at exit.
3. **Excursions:** MFE/MAE in R; how close it came to TP1/SL.
4. **Thesis:** did the level behave as expected (held/rejected) or did the
   regime change?
5. **Process:** was the order placed and managed as planned? Any deviation
   (leverage, size, cancel/replace, moving the stop)?
6. **Counterfactual:** what would have happened at 3x, or with no trade?
7. **Classification:** one of
   - *justification worked* (thesis + process + outcome aligned);
   - *right idea, wrong execution*;
   - *wrong idea* (level/regime failed);
   - *no trade* (limit never filled; opportunity cost only).

A win does not prove the thesis; a loss does not disprove it. Grade process and
thesis separately from P&L.

## What would make the experiment informative

- At least one fill; three no-fills would say the zones were too far from price.
- At least one TP and one SL, to see both sides of the distribution.
- A regime change during the test (e.g., a daily close above 56k) would test
  whether the rules adapt or freeze.

## Results

_Fill this section after the orders expire or all are closed. Do not edit the
plan above; add results below with dates._

| # | Filled? | Exit | R | Thesis | Process | Notes |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |

## Caveats

- Three trades are an anecdote, not a sample. The journal target is 30-50.
- The paper account is 10x, not the 3x in the playbook.
- The three orders can fill in a whipsaw; two opposing positions would partly
  hedge, so their P&L is not independent.
- Volume profile is an OHLCV approximation; levels are zones, not exact prices.
- No ETF flow data; the thesis does not rely on it.

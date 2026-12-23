# Pre-registered experiment: BTC limits, December 2026

Status: **open — long 0.45 BTC filled 2026-12-23 10:19 at 46,186.98 (TP
49,500 / SL 44,000); long limit 42,200 and short limit 51,800 working until
2026-12-28 09:20 chart time.** Account balance **99,671.36 USD**, equity
**100,018.36 USD**, realized PnL **−328.64 USD**. Amended 2026-12-14
(Amendments 2 and 3), 2026-12-16 (Amendment 4), 2026-12-21 (Amendment 5),
2026-12-22 (Amendment 6), 2026-12-23 (Amendments 7, 8, 9 and 10): the original
three orders were cancelled unfilled; Amendment 1 left two orders; Amendment
2 restored a third parent order to keep three slots active; Amendment 3
aligned all pending limit expiries to the Monday review; Amendment 4 re-entered
long near 44k after the cooldown; Amendment 5 reset the short zones to the
week's real resistance after the 51.5k/55.4k no-fills; Amendment 6 records the
short fills, the long netting close and a discretionary partial close of the
49k short; Amendment 7 closed the remaining short; Amendment 8 opened the
46,200 long (filled); Amendment 9 added the 1h-profile channel orders;
Amendment 10 replaces them with wider 4h/1d channel levels.
Purpose: test whether the three limit zones from the 2026-12 analysis behave as
expected, and separate **process** from **outcome** in the post-mortem.

> Paper only. No real money, no keys. This is a test of the rules, not a
> prediction contest.

## Deviation from the playbook

The playbook cap is 3x leverage and 2% concurrent risk. The TradingView paper
account is fixed at **10x**. The original three orders were 3% concurrent; the
amendment is back to the playbook limit: **1% per trade, 2% total**.

- risk is still **1% per trade** because size comes from the stop distance;
- total concurrent risk is **~2.0%** if both amendment orders stop out;
- liquidation buffers are thinner at 10x, but both stops are executable.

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

## Amendment 1 — 2026-12-10

**Outcome of the original plan:** no fills. The market made a Fed-day range of
**46,831-51,100**: the 47,400 long missed by 105 USD (0.22%) and the 52,200 short
missed by 1,100 USD (2.1%). The 59,400 short was a tail far above the range.

**Change:** enter inside the zone, not at the outer edge; keep 1% risk per trade
and 2% total; cancel the tail.

| # | Side | Limit | Stop | TP1 | TP2 | Size | Margin (10x) | Liquidation | Risk | Order |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | Long | **47,600** | 44,600 | 52,100 | 55,400 | 0.333 BTC | 1,585.08 | 43,078 | 999 | 3920269706 |
| 2 | Short | **51,500** | 53,700 | 47,800 | 44,800 | 0.455 BTC | 2,343.25 | 56,392 | 1,001 | 3920270216 |

Total margin if both fill: **3,928.33**. Total risk if both stop: **~2,000**
(2.0% of equity). Expiry: **2026-12-17**.

**Context at the amendment entry:** ETF flow 5d **-442.0m**, 20d **-5,192.1m**;
funding 30d **4.05%**; basis **-5.8 bp**; OI percentile **83.3** (30d); F&G **5**.
Flags: `extreme_fear`, `negative_basis`.

**Why this is not pure hindsight:** the original limits were at the outer edges
of the same zones (47.4 vs VAL 47.2-47.8; 52.2 vs shelf 51-53). The amendment
enters inside the zone with the same risk and a documented rule, and the
original pre-registration is kept above.

## Amendment 2 — 2026-12-14

**Rule change:** maintain **three parent orders at all times** (active positions
plus working entry limits). Attached TP/SL orders and inactive legs do not
count. A fill keeps its slot; an expired or closed slot is replaced by a new
valid limit. After a stop, wait 24h and require a new trigger before re-entering.
Do not chase price to keep the count.

**Risk:** 3 × 1% = **3% concurrent paper risk**. This is an explicit deviation
from the playbook's 2% cap, for this paper experiment only; 10x is unchanged.
TP2 remains a reference level because the TradingView bracket supports one TP
(the attached TP1 is the bracket exit).

| # | Side | Limit | Stop | TP1 | TP2 | Size | Margin (10x) | Liquidation | Risk | Order |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 3 | Short | **55,400** | 58,000 | 51,000 | 48,000 | 0.380 BTC | 2,105.20 | ~60,663 | 988 | 3936843841 |

Order 3 placed **2026-12-14 09:21:19 chart time**; parent expiry
**2027-01-15 09:20:00**. Attached SL/TP IDs `3936843843` / `3936843844`;
attached expiry 2027-03-15 09:20:00. TP1 51,000 is the attached exit; TP2
48,000 is a reference target.

**Execution status at 2026-12-14:**

- Long 0.333 filled 2026-12-10 at 47,595.11; open; TP 52,100 / SL 44,600.
- Short 51,500 (0.455) working; no fill; expiry 2026-12-17 07:59.
- Short 55,400 (0.380) working; no fill; expiry 2027-01-15 09:20.
- Total risk if all three stop: ~2,988 USD (3.0% of equity).

## Amendment 3 — 2026-12-14 (Monday expiries)

**Rule change:** all pending limit entries expire on **Monday 09:20 chart time**
(14:20 UTC in EST), so the Monday review decides whether to renew, replace or
free the slot. TP/SL attached to an active position keep their own longer
expiry and are not moved. `expiry` is a review cadence, not a directional
signal.

TradingView's Modify Order dialog does not expose expiry, so both working
limits were cancelled unfilled and re-placed with identical price, size and
bracket:

| # | Side | Limit | Stop | TP1 | Size | Old order | New order | New parent expiry | New attached expiry |
|---|---|---:|---:|---:|---:|---|---|---|---|
| 2 | Short | 51,500 | 53,700 | 47,800 | 0.455 BTC | 3920270216 | **3936945306** | 2026-12-21 09:20 | 2027-02-21 09:20 (SL 3936945307, TP 3936945308) |
| 3 | Short | 55,400 | 58,000 | 51,000 | 0.380 BTC | 3936843841 | **3936952498** | 2026-12-21 09:20 | 2027-02-21 09:20 (SL 3936952499, TP 3936952500) |

Replacements placed 2026-12-14 at 09:33:31 and 09:34:04 chart time; both
working, no fills. The long position and its TP/SL are unchanged.

**Execution status at 2026-12-14 (latest):**

- Long 0.333 filled 2026-12-10 at 47,595.11; open; TP 52,100 / SL 44,600.
- Short 51,500 (0.455) working; no fill; order 3936945306; parent expiry
  **2026-12-21 09:20 chart time**.
- Short 55,400 (0.380) working; no fill; order 3936952498; parent expiry
  **2026-12-21 09:20 chart time**.
- Total risk if all three stop: ~2,988 USD (3.0% of equity).

## Amendment 4 — 2026-12-16 (paper re-entry long near 44k)

**Decision:** after the 47,600 long stopped out on 2026-12-15 and the 24h
cooldown lapsed, the user approved a paper re-entry near 44k with a stop below
the lows. This is an explicit discretionary paper deviation from the playbook
(price below SMA200 and no confirmed higher low); it is not a new playbook rule.

| Item | Value |
|---|---|
| Entry | Market buy **0.28 BTC** filled at **43,974.78** on 2026-12-16 16:36:24 chart time (21:36:24 UTC) |
| Stop / TP | SL **40,500** (below the 2026-12-16 low 42,507 and the 2026-12-05 low 40,864); TP **52,100**; TP2 55,400 reference |
| Risk / margin | ~**972.94 USD** (~0.99% of equity); margin 1,231.29 USD at 10x; liquidation ~39,800 |
| R:R to TP1 | ~**2.35** |
| Orders | parent market `3950965907` (filled); SL `3950965908`; TP `3950965909`; bracket expiry 2027-03-16 16:36:24 |
| Slot / expiry | restores the third parent slot (a filled position, so no pending-entry expiry); the two short limits keep the Monday 2026-12-21 09:20 expiry |

**Execution status at 2026-12-16:**

- Long 0.28 filled 2026-12-16 at 43,974.78; open; TP 52,100 / SL 40,500.
- Short 51,500 (0.455) working; no fill; order 3936945306; expiry 2026-12-21 09:20 chart time.
- Short 55,400 (0.380) working; no fill; order 3936952498; expiry 2026-12-21 09:20 chart time.
- Total risk if all three stop: ~2,962 USD (3.0% of equity).

## Amendment 5 — 2026-12-21 (short limits reset closer to structure)

**Context:** both prior short limits (51,500 order `3936945306` and 55,400
order `3936952498`) expired at **2026-12-21 09:20 chart time** with no fill;
the market traded roughly 42,507–48,032 during their life and never reached
either zone. The long 0.28 from Amendment 4 remains open.

**Change:** replace the two expired short slots with limits inside the actual
resistance zones of the week, keeping 1% risk per trade and a Monday expiry.
The first stop sits above the 48,745 swing high; the second entry/stop sits in
the 49k supply above it, above the old 51.5k wall.

| Slot | Side | Limit | Stop | TP1 | TP2 ref. | Size | Margin (10x) | Liquidation | Risk | Order |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | Short | **46,900** | 48,750 | 43,800 | 42,500 | 0.53 BTC | 2,485.70 | ~51,355 | 980.50 | 3968936706 |
| 3 | Short | **49,000** | 50,600 | 44,500 | 42,500 | 0.61 BTC | 2,989.00 | ~53,655 | 976.00 | 3968942864 |

Order 2 placed 2026-12-21 10:20:57 chart time: SL `3968936707`, TP
`3968936708`, attached expiry 2027-02-28 09:20. Order 3 placed 2026-12-21
10:21:32 chart time: SL `3968942866`, TP `3968942867`, attached expiry
2027-02-28 09:20. Both parents expire **2026-12-28 09:20 chart time**.

**Execution status at 2026-12-21:**

- Long 0.28 filled 2026-12-16 at 43,974.78; open; TP 52,100 / SL 40,500.
- Short 46,900 (0.53) working; no fill; expiry 2026-12-28 09:20 chart time.
- Short 49,000 (0.61) working; no fill; expiry 2026-12-28 09:20 chart time.
- Total risk if all three stop: ~**2,929 USD (~3.0% of equity)**.

## Amendment 6 — 2026-12-22 (fills, long netting close, partial short close)

- **Short 46,900** (`3968936706`, 0.53 BTC) filled **2026-12-22 15:51:18**
  chart time at **46,908.46**. It netted the open 0.28 long: the long closed
  at **46,908.46** with **+821.43 USD (+0.844R)** and its TP/SL were
  cancelled. The remaining 0.25 short stopped at **48,730.33** on
  2026-12-22 17:13:22 (`3968936707`), loss **−455.47 USD**.
- **Short 49,000** (`3968942864`, 0.61 BTC) filled **2026-12-22 17:23:04**
  at **49,008.48**, with TP 44,500 / SL 50,600.
- **Discretionary partial close:** user bought back **0.40 BTC** at market
  **46,926.25** on 2026-12-22 21:16:19 (`3975806137`) because BTC upside
  momentum looked strong; realized **+832.89 USD** on that portion. Remaining
  **0.21 BTC short @ 49,008.48**, TP 44,500 (`3968942867`) / SL 50,600
  (`3968942866`), attached expiry 2027-02-28 09:20.
- No pending limit orders remain; only the open 0.21 short and its bracket.
  Paper account at verification (2026-12-23 13:53 UTC): balance **99,211.37**,
  realized **−788.63**, unrealized **+455.82**, equity **99,667.18**, margin
  **1,074.76**, available **98,592.42**.

## Amendment 7 — 2026-12-23 (remaining short closed)

**Decision:** the user closed the remaining **0.21 BTC short @ 49,008.48** at
market **46,818.02** on **2026-12-23 10:01:25 chart time** (order
`3978253859`) because lower prices were no longer expected and the bias turned
long. TP 44,500 (`3968942867`) and SL 50,600 (`3968942866`) were cancelled.

- Realized on the close: **+460.00 USD (+1.376R** on residual risk 334.22 USD).
- Account after close: balance/equity **99,671.36 USD**, realized PnL
  **−328.64 USD**, margin 0.00, available funds 99,671.36.
- No positions and no pending orders remain; all three parent slots are free.

## Amendment 8 — 2026-12-23 (new long limit at 46,200)

**Decision:** after closing the remaining short and with the bias turning
long, the user approved a new **long limit at 46,200** with stop at **44,000**.

| Item | Value |
|---|---|
| Order | Buy limit **0.45 BTC @ 46,200**, order `3978387728` |
| Stop / TP | SL **44,000** (`3978387729`); TP **49,500** (`3978387731`); TP2 52,100 reference |
| Risk / margin | **990.00 USD** (~0.99% of equity); margin **2,079.00 USD** at 10x; liquidation ~41,811 |
| R:R | **1.50** to TP1; ~2.68 to TP2 reference |
| Placed / expiry | 2026-12-23 10:15:19 chart time; parent expiry **2026-12-28 09:20 chart time**; attached expiry 2027-02-28 09:20 |
| Status | working, no fill; account flat before fill (equity 99,671.36) |

## Amendment 9 — 2026-12-23 (channel-low long and channel-high short)

**Context:** the 46,200 long filled at **46,186.98** on 2026-12-23 10:19:05
chart time (order `3978387728`) and is open in profit; user kept it running.
Fresh 1h volume profiles (through 2026-12-23 15:00 UTC, 60 bins, 70% value
area) put the channel low/value area at 44,500-45,600 (7d/14d POC ~45,150;
VAL 44,512-44,631; Dec 21 low 44,468) and channel high/VAH at ~47,800 (14d
VAH 47,806; 30d HVN 47,080-47,437). Thin volume sits at 48,900-49,200 (LVN).

| Slot | Side | Limit | Stop | TP1 | TP2 ref. | Size | Margin (10x) | Risk | Order | Expiry |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| 2 | Long | **44,500** | 42,300 | 48,100 | 49,500 | 0.45 BTC | 2,002.50 | 990.00 | 3979064242 | 2026-12-28 09:20 |
| 3 | Short | **47,800** | 49,750 | 44,600 | 42,500 | 0.51 BTC | 2,437.80 | 994.50 | 3979065767 | 2026-12-28 09:20 |

- Long 44,500 placed 2026-12-23 12:12:05 chart time: SL `3979064243`, TP
  `3979064244`, attached expiry 2027-02-28 09:20.
- Short 47,800 placed 2026-12-23 12:12:28 chart time: SL `3979065768`, TP
  `3979065769`, attached expiry 2027-02-28 09:20.
- Existing long 0.45 @ 46,186.98: TP 49,500 (`3978387731`) / SL 44,000
  (`3978387729`) unchanged.
- Total risk if all three stop: ~2,968.6 USD (~2.97% of equity).
- Account at verification: balance 99,671.36, unrealized +287.13, equity
  99,958.49, margin 2,107.13, available 97,851.37.

## Amendment 10 — 2026-12-23 (4h/1d channel levels)

**Context:** user said the 1h channel range was too short. Fresh 4h/1d volume
profiles: 4h 30d POC **47,436**, VAL **41,904**, VAH **51,898**; 4h 60d POC
47,346, VAL 41,519; 1d 90d POC 46,167, VAL 40,833; 4h 30d HVNs 44,938,
45,294, 46,722, 47,079-47,436. Channel low ~41.9-42.5k; channel high ~51.9k
(old 51.1k/51.5k shelf).

The 44,500 long limit (`3979064242`) and 47,800 short limit (`3979065767`)
were **cancelled unfilled** and replaced by:

| Slot | Side | Limit | Stop | TP1 | TP2 ref. | Size | Margin (10x) | Risk | Order | Expiry |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| 2 | Long | **42,200** | 40,300 | 47,400 | 49,500 | 0.53 BTC | 2,236.60 | 1,007.00 | 3979202955 | 2026-12-28 09:20 |
| 3 | Short | **51,800** | 53,300 | 47,400 | 45,000 | 0.66 BTC | 3,418.80 | 990.00 | 3979204446 | 2026-12-28 09:20 |

- Long 42,200 placed 2026-12-23 12:47:01 chart time: SL `3979202956`, TP
  `3979202957`, attached expiry 2027-02-28 09:20.
- Short 51,800 placed 2026-12-23 12:47:24 chart time: SL `3979204447`, TP
  `3979204448`, attached expiry 2027-02-28 09:20.
- Existing long 0.45 @ 46,186.98: TP 49,500 / SL 44,000 unchanged (running in
  profit).
- Total risk if all three stop: ~2,981 USD (~2.98% of equity).
- Account at verification: balance 99,671.36, unrealized +347.00, equity
  100,018.36, margin 2,113.11, available 97,905.25.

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

_Updated 2026-12-23 (all times chart time, UTC-5, unless noted). Do not edit
the plan above; add results below with dates._

Original orders: **cancelled 2026-12-10, no fills** (range 46,831-51,100).

### 1. Long 47,600 — closed at a loss

| Item | Value |
|---|---|
| Order / fill | Order `3920269706` placed 2026-12-10 07:59:32; filled 2026-12-10 10:02:08 at **47,595.11** |
| Size / leverage | 0.333 BTC / 10x |
| Bracket | TP 52,100 (`3920269708`, cancelled); SL 44,600 (`3920269707`) |
| Exit | SL filled **44,588.64** at **2026-12-14 23:07:48 chart time** (2026-12-15 04:07:48 UTC) |
| PnL / R | **−1,001.16 USD / −1.001R** (risk 1,000 USD) |
| Excursions | MFE +0.38R (48,745); MAE −0.65R before exit (45,649); exit −1.00R |
| Thesis | **Failed.** Daily close 2026-12-14 was 45,740.22, below the 46,800 invalidation; the hard SL was then swept on the 2026-12-15 low of 43,675. |
| Process | 10x deviation; entry placed before CPI (Dec 10); the 46,800 thesis stop was not an automated order, so the exit happened at the 44,600 hard stop instead of the 45,740 daily close (~0.38R worse). |
| Classification | **Wrong idea / level failed**, with process deviation on the unautomated thesis stop. |

Account after the close: equity **98,012.51 USD**; realized PnL **−1,987.49 USD**
including the earlier stopped long. Post-stop rule: wait 24h and require a new
trigger before re-entering (cooldown ends 2026-12-16 04:07 UTC).

### Expired unfilled — 2026-12-21 09:20 chart time

- Short 51,500 (0.455 BTC, order `3936945306`): **expired, no fill**; no PnL.
- Short 55,400 (0.380 BTC, order `3936952498`): **expired, no fill**; no PnL.
- Both replaced under Amendment 5.

### 2. Long 43,974.78 re-entry — closed in profit

| Item | Value |
|---|---|
| Entry | Market buy 0.28 BTC filled **2026-12-16 16:36:24** at **43,974.78** |
| Exit | Netted by short 46,900 fill at **46,908.46** on **2026-12-22 15:51:18**; TP 52,100 / SL 40,500 cancelled |
| PnL / R | **+821.43 USD / +0.844R** (risk 972.94 USD) |
| Thesis | **Worked:** entering near 44k with stop below 40,500 captured the bounce; exit occurred via order netting before the 52,100 target. |

### 3. Short 46,900 — netting and residual stop

| Item | Value |
|---|---|
| Fill | 0.53 BTC at **46,908.46** on 2026-12-22 15:51:18; 0.28 netted the long, 0.25 opened short |
| Residual exit | 0.25 stopped at **48,730.33** on 2026-12-22 17:13:22 (order `3968936707`; $19.67 slippage vs 48,750) |
| PnL / R | **−455.47 USD / −0.989R** on the residual 0.25 risk (460.39 USD) |
| Process | Planned resistance order worked; stop protected the residual short. |

### 4. Short 49,000 — partial close and remaining position

| Item | Value |
|---|---|
| Fill | 0.61 BTC at **49,008.48** on 2026-12-22 17:23:04 (`3968942864`) |
| Partial close | 0.40 BTC bought back at **46,926.25** on 2026-12-22 21:16:19 (`3975806137`) |
| Realized on partial | **+832.89 USD / +1.308R** on 0.40 risk (636.61 USD) |
| Remaining close | 0.21 BTC bought back at **46,818.02** on **2026-12-23 10:01:25** (`3978253859`) |
| Realized on remainder | **+460.00 USD / +1.376R** on 0.21 risk (334.22 USD) |
| Total on short 49k | **+1,292.89 USD** from 0.61 BTC (~1.33R on initial 976 risk) |

### Flat after 2026-12-23 (before Amendment 8)

- No positions, no working orders at 10:01 chart time.
- Account: balance/equity **99,671.36 USD**, realized **−328.64 USD**, margin 0.
- Journal: 6 closed trades, 2 historical no-fill rows with blank exit; total
  journal PnL **−328.64 USD**.

### Open after 2026-12-23 (Amendment 10)

| # | Side / type | Entry or limit | Stop | TP1 | Size | Order | Status / expiry |
|---|---|---:|---:|---:|---:|---|---|
| 5 | Long (active) | 46,186.98 filled | 44,000 | 49,500 | 0.45 BTC | 3978387728 | open in profit; TP/SL working until 2027-02-28 09:20 |
| 6 | Long limit | 42,200 | 40,300 | 47,400 | 0.53 BTC | 3979202955 | working, no fill; expiry 2026-12-28 09:20 |
| 7 | Short limit | 51,800 | 53,300 | 47,400 | 0.66 BTC | 3979204446 | working, no fill; expiry 2026-12-28 09:20 |

Cancelled unfilled in Amendment 10: long 44,500 (`3979064242`) and short
47,800 (`3979065767`).

## Caveats

- Two trades are an anecdote, not a sample. The journal target is 30-50.
- The paper account is 10x, not the 3x in the playbook.
- The two orders can fill in a whipsaw; opposing positions would partly hedge,
  so their P&L is not independent.
- Volume profile is an OHLCV approximation; levels are zones, not exact prices.
- ETF flows are a filter, not a trigger; the amendment uses them as context.

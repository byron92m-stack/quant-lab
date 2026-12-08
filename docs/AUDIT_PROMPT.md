> **Historical note:** this prompt describes the state prior to the P1 fixes.
> The current results (entry-sized harness, on-chain and kill switch) are in
> `docs/STRATEGY.md` and `research/README.md`.

# External audit prompt

Copy and paste this prompt into another session and another model. The audit is **read-only**:
it must not modify the repo, the bot, the data or systemd.

---

Act as an independent auditor of a local quant lab. Your job is to
find errors, biases, risk holes and unverified claims. You must not
fix anything; only audit and report.

Respond in English. Be adversarial, specific and evidence-based.

## 1. Context

- Project: local systematic BTC/USDT trading lab.
- Path: `/opt/quant`
- Status: **paper trading**, not live.
- Owner's goal: trade BTC like a systematic quant desk, with honest
  validation and controlled risk.
- There are two separate projects that are NOT part of execution:
  - `<obm>`: OBM on-chain audit, frozen at commit `3efb1e0`.
  - `<bitcoin-node>`: Bitcoin Core node. Do not start or modify it.
- The lab consumes a copy of the 23 on-chain series from `obm` in
  `data/external/obm_capa3/`, but **does not use them yet** for signals.

## 2. Environment

- Fedora, Docker + Docker Compose, systemd.
- Freqtrade 2026.9, image pinned by digest:
  `freqtradeorg/freqtrade@sha256:9d67afb8eb5f4e1210f4fb067efcbd5e005bd4f1c27f6f3888b8b9fc7f9b5199`
- Paper container: `quant-freqtrade`.
- Paper DB: `user_data/tradesv3.sma50vol.dryrun.sqlite`.
- systemd installed and enabled:
  - `quant-freqtrade.service`
  - `quant-watchdog.timer` → `quant-watchdog.service`
- The owner does not want live until 3-6 months of paper are completed.

## 3. Declared state (verify it, do not assume it)

- Active strategy: `SmaVolTargetStrategy`.
- Market: BTC/USDT spot, 1d, long/flat, one position, 1x.
- Entry: close > SMA50.
- Exit: close < SMA50.
- Sizing: 10 % annual target volatility, computed with 30d std of log-returns × √365,
  cap 1x, implemented in `custom_stake_amount`.
- Stoploss: -50 % catastrophic. Minimum ROI disabled.
- Orders: market.
- Protections in the strategy:
  - `DailyLossGuard`: daily realized loss > 3 % of the initial balance → blocks
    new entries until the next UTC day.
  - `MaxDrawdown`: equity drawdown > 20 % in 365 days → blocks entries for 30 days.
  - `StoplossGuard`: 3 stoplosses in 365 days → blocks entries for 30 days.
- Watchdog: `ops/watchdog.py`, timer every 5 minutes; checks container, heartbeat,
  freshness of Binance 1d data and recent errors; restarts if the container is
  down or the heartbeat exceeds 10 minutes, at most once every 30 minutes.
- Last known watchdog state: `healthy: true`.
- Git: clean repo, recent commits:
  - `523dd2f` Initial quant lab
  - `2303c9f` Add SMA50 vol-target strategy and risk-budget validation
  - `22f814e` Add paper trading protections: daily loss, max drawdown, stoploss guard
  - `ca851b4` Add external watchdog and systemd units for unattended paper
  - `16d9b8f` Document watchdog maintenance stop order
  - `504dac5` Document quant terminal: strategy, research, data, decisions and roadmap
  - HEAD may include this prompt; report `git rev-parse HEAD`.

## 4. Key files

- `README.md`
- `docs/ARCHITECTURE.md`
- `docs/STRATEGY.md`
- `docs/RUNBOOK.md`
- `docs/DECISIONS.md`
- `docs/ROADMAP.md`
- `docs/DATA.md`
- `research/README.md`
- `risk/README.md`
- `docker-compose.yml`
- `config/freqtrade-paper-sma50-vol.json`
- `config/freqtrade-paper.json`
- `config/freqtrade-research.json`
- `user_data/strategies/SmaVolTargetStrategy.py`
- `user_data/strategies/SmaTrendStrategy.py`
- `user_data/strategies/learning/`
- `user_data/protections/DailyLossGuard.py`
- `research/common.py`
- `research/baselines.py`
- `research/validate.py`
- `research/out/*.csv`
- `ops/watchdog.py`
- `ops/systemd/quant-freqtrade.service`
- `ops/systemd/quant-watchdog.service`
- `ops/systemd/quant-watchdog.timer`
- `user_data/data/binance/BTC_USDT-{1d,4h,5m}.feather`
- `data/external/obm_capa3/`
- `state/watchdog.json`
- `user_data/logs/freqtrade.log`

## 5. Data

- Binance spot via Freqtrade.
- 1d: 3,375 candles, 2017-08-17 → 2026-11-12.
- 4h: 20,237 candles, 2017-08-17 04:00 → 2026-11-13 12:00.
- 5m: 301,741 candles, 2024-01-01 → 2026-11-13.
- `data/external/obm_capa3/`: 23 daily series, 2009-01-03 → 2026-10-08,
  copied from `obm` commit `3efb1e0`, with `SHA256SUMS`.
- Local data is ignored by git.

## 6. Declared results

### Harness `research/validate.py`

22 configurations, 10 bps per side, walk-forward 5 folds, PBO/CSCV 8 blocks,
DSR with N=22, t-hurdle 3.05. Family PBO: 0.000.

| Strategy | Net Sharpe | Max DD | DSR | Last OOS | Verdict |
|---|---:|---:|---:|---:|---|
| SMA50_VT10 | 1.321 | -14.6 % | 0.973 | 0.264 | ok |
| SMA50_VT15 | 1.303 | -21.1 % | 0.969 | 0.245 | ok |
| SMA50_VT20 | 1.286 | -27.3 % | 0.964 | 0.227 | ok |
| DONCH20_VT20 | 0.986 | -28.5 % | 0.797 | -0.764 | weak |

### Freqtrade backtest `SmaVolTargetStrategy` (VT10)

2017-10-16 → 2026-11-12: 89 trades, +477.68 %, Sharpe 1.24,
max wallet underwater 18.38 %, absolute drawdown 15.71 %, win rate 23.6 %.
No slippage configured.

The VT20 variant gave +1819 % with 31.10 % underwater; it was discarded.

### Official strategies

`Strategy001` to `Strategy005` on BTC/USDT 5m, 2024-01-01 → 2026-11-13:
all negative (-23 % to -68 %, drawdowns 34-74 %). They are isolated in
`user_data/strategies/learning/` and are not used in paper/live.

## 7. What you must verify

### A. Look-ahead and leakage

- Does the harness use only information available before the return it measures?
- Does `apply_costs_log` apply the cost to the correct turnover?
- Are the signals shifted by one candle?
- Does `custom_stake_amount` use the `target_exposure` of the current candle or the previous one?
  Is there look-ahead in the volatility calculation?
- Does `SmaVolTargetStrategy` enter at the next open or at the close of the signal candle?
- Are `process_only_new_candles`, `startup_candle_count` and `startup_candle_count=60`
  enough for SMA50 + vol30?
- Do `daily loss`, `MaxDrawdown` and `StoplossGuard` use the correct data/trades?
- Do the Freqtrade backtest and the harness measure the same thing? Why do they differ:
  Sharpe 1.24 vs 1.321 and drawdowns 18.38 % vs 14.6 %?

### B. Statistics and validation

- Is the DSR formula correct? Is the Sharpe variance computed over the correct family?
  Is N=22 the honest number of trials?
- Is PBO/CSCV implemented correctly? Is 0.000 plausible with 22 configs?
- Is the walk-forward really out-of-sample? Is there embargo/purge?
- Was the 20 % holdout used for selection? Is there data snooping?
- Are the t-hurdle and the DSR consistent?
- Are returns logarithmic and are metrics annualized with √365?
- Is there survivorship, selection or bull-market bias?
- Was the family of 22 configurations chosen before or after seeing results?

### C. Data

- Are there gaps, duplicates, inconsistent timezone or incomplete candles?
- Does the 1d/4h/5m come from Binance spot and is it well aligned?
- The 5m starts in 2024; does that affect the official strategies?
- Are the external on-chain data complete and with verifiable hashes?
- Does the watchdog's Binance API measure the real freshness of the data the bot consumes?

### D. Execution and costs

- Does Freqtrade apply exchange fees? Slippage? Market impact?
- Are market orders realistic on 1d?
- Are `stoploss_on_exchange=False` and the -50 % stoploss sufficient?
- Does the backtest assume impossible fills?
- Does volatility sizing respect `min_stake`/`max_stake`?
- Is the paper vs backtest difference acceptable?

### E. Risk and kill switch

- Does `DailyLossGuard` use the correct UTC day? Is `starting_balance` the right one?
- Does `Trade.get_trades_proxy` return only trades closed that day?
- What happens if there are unrealized losses? Does the guard not see them?
- Does `MaxDrawdown` with `calculation_mode: equity` measure what is believed?
- Does `StoplossGuard` count the correct stops?
- Do the protections block entries but not liquidate positions? Is that enough?
- What happens if the process hangs with an open position?
- What happens if the data is stale but the heartbeat continues?
- Is there a kill switch that closes positions? Is it needed for live?

### F. Watchdog and systemd

- Are the heartbeat parsing and the timezone correct?
- Is the log reading robust (rotation, size, truncated lines)?
- Can the watchdog restart in a loop? Does the cooldown work?
- Is `docker compose up -d` vs `restart` correct?
- Does the service run as `quant` with `SupplementaryGroups=docker`; does it work after reboot?
- Does the timer start after reboot? Are `OnBootSec`/`OnUnitActiveSec` correct?
- Does stopping the bot with `make down` while the timer is active cause the watchdog to restart it?
- Is the `state/watchdog.json` state enough or are alerts needed?
- Is there a risk that the watchdog restarts during maintenance?

### G. Security and reproducibility

- Are there secrets in the repo? `.env`, keys, tokens?
- Does the container run as uid 1000? Are DB/log/state permissions correct?
- Could the dashboard (not implemented) expose the bot?
- Is the image pinned by digest? Is the repo clean?
- Are research results reproducible if `research/out` is ignored?
- Does the documentation match the code? Point out discrepancies.

## 8. Audit rules

- **Do not modify** `/opt/quant` nor `<obm>` nor `<bitcoin-node>`.
- **Do not** make commits, install packages, change systemd, change Docker.
- **Do not** run `make backtest`, `make validate`, `ops/watchdog.py`,
  `docker compose up/down/restart`, `systemctl start/stop`, `freqtrade trade`,
  `forceexit` or anything that writes, restarts or could trade.
- **Do not** start or stop the Bitcoin node.
- Allowed commands: `git status/log/show/diff`, `find`, `grep`, `sed -n`, `head`,
  `tail`, `cat`, `docker compose ps`, `docker compose logs --tail=200 freqtrade`,
  `docker inspect`, `systemctl status/list-timers/cat --no-pager`, `cat state/watchdog.json`,
  SQLite queries in read-only mode, `python3` in `/tmp` for read-only calculations,
  `sha256sum -c`.
- If you need to run something dynamic, copy the repo to `/tmp/quant-audit-<name>`
  and use another Compose project name. Never touch the running paper.
- If you cannot verify something, say so explicitly.

## 9. Report format

1. **Executive summary** (max 10 lines).
2. **Severity table**:

| ID | Severity | Title | Evidence | Impact | Recommended fix |
|---|---|---|---|---|---|

Severities:

- **P0**: invalidates the backtest or makes paper/live unsafe.
- **P1**: material risk or probable error.
- **P2**: important robustness/operations improvement.
- **P3**: hygiene/documentation.

3. **Detailed findings** with `file:line`, command and relevant output.
4. **Claim verification**: table with "claim / verified / evidence".
5. **What is good**.
6. **Final verdict**: paper only / ready for more / blockers before live.
7. **Open questions** and things you could not verify.
8. **Metadata**: `git rev-parse HEAD`, date, model/session.

Do not take the documentation figures at face value. Recalculate or verify what you can.

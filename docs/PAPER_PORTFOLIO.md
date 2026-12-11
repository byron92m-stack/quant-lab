# Paper portfolio bot — 20/50/30

**Simulation** bot for the 20% BTC / 50% GLD / 30% SPY portfolio. It does not place
orders, does not use exchange keys and does not touch real money. It keeps a virtual
account in SQLite, marks it to market with public daily closes and rebalances on the
first business day of each month.

## Why not Freqtrade

Freqtrade trades per pair and allocates stake per trade; it is not a portfolio engine with
target weights. This bot is a small separate portfolio engine:

- Binance (BTC) + Yahoo (GLD, SPY) for daily prices, fetched **directly**.
- Target weights, monthly rebalance, costs and drift between rebalances.
- Auditable state: daily history, trades and heartbeat.
- No keys: public APIs only.

**Data route:** the paper bot does **not** read
`data/processed/prices_daily.parquet`. It keeps its own direct price route so the
paper track stays independent from the research ETL. `make paper-check` validates
the local state; `make verify-data` covers the research Parquet, not the paper
closes.

## How it works

1. **T+1 data.** It only processes closed daily candles. If today is 2026-12-08,
   it processes up to the 2026-12-07 close. This is the honest behavior for a
   daily strategy.
2. **Monthly rebalance.** The first common day with prices for all three assets of
   each month goes back to 20/50/30.
3. **Costs.** `turnover × equity × cost_bps / 1e4`, same as the backtest.
   Default 10 bps.
4. **Drift.** Between rebalances the weights float with prices; `status`
   shows the drift against the target.
5. **Persistence.** Everything goes to `state/portfolio-paper.sqlite` (ignored by Git).

Internally, persistence (`paper_store.py`), pure accounting (`paper_engine.py`)
and orchestration/reporting (`paper.py`) are separate. `run_once` accepts an
injected store and price loader, so its orchestration is tested without network.

The first run does a *backfill* from `start_date` (2018-01-01 by default),
so the bot starts with a full track record and then follows day by day.

**Chosen base (2026-12-08): 20/50/30**, for maximum in-sample CAGR with DD ≤ -30%.
OOS 8.1% / 0.50, PBO ~0.5-0.6 and -40% stress are accepted. Fixed weights, paper only.

### Backfill vs forward

- If `created_at` is much later than `start_date`, the state is **backfill**: the
  history was simulated when the account was created, it was not lived day by day.
- If `start_date` is the creation date (or a day earlier), the state is
  **forward**: a real track from that close.
- `status.mode` exposes `"backfill"` or `"forward"`; `forward_days` counts the days
  since `created_at`.
- The dashboard shows the **backfill research 2018-2026** (`RESEARCH · BACKFILL`);
  the $10k forward runs separately and **is not shown** in the dashboard.
- **Current state:** a clean forward of **$10,000 since 2026-12-07**. The 2018-2026 backfill
  is kept locally in
  `state/portfolio-paper-backfill-2018-2026.sqlite` (ignored by Git) and in the
  research docs/charts. To reproduce the backfill, use another `db_path` and
  `start_date = 2018-01-01`; do not reset the forward.

## Quick start

```bash
make paper-init      # creates the account (10,000 USD by default)
make paper-run       # processes the latest available close
make paper-status    # equity, DD, weights, drift, next rebalance
make paper-check     # validates state, freshness and heartbeat
```

Typical output:

```text
portfolio-20-50-30  ·  paper portfolio
last date       2026-12-07  ·  stale 1d (max 5d)
equity          9,990.00 USD  (-0.10% since inception)
cash            0.00 USD
CAGR            n/a
max drawdown    +0.00%
weights         BTCUSDT 20.0% | GLD 50.0% | SPY 30.0%
target          BTCUSDT 20.0% | GLD 50.0% | SPY 30.0%
drift           BTCUSDT -0.0% | GLD +0.0% | SPY +0.0%
last rebalance  2026-12-07
next rebalance  2027-01-01
```

## Commands

| Command | What it does |
|---|---|
| `make paper-init` | Creates the account with `start_date` and `initial_cash` from the config |
| `make paper-run` | Processes the new closes (idempotent) |
| `make paper-loop` | Same, but in a loop every hour (foreground) |
| `make paper-status` | Readable snapshot; exits with code 1 if stale |
| `make paper-check` | Validates DB, history, heartbeat, freshness and trade fields |
| `make paper-reset` | Deletes the state and recreates the account |

Directly in the container:

```bash
docker compose run --rm research -m quantlab.cli.paper_portfolio status --json
docker compose run --rm research -m quantlab.cli.paper_portfolio run --as-of 2026-12-08
docker compose run --rm research -m quantlab.cli.paper_portfolio check
docker compose run --rm research -m quantlab.cli.paper_portfolio check --fetch
```

`check --fetch` also compares the last rebalance trade prices with a fresh
Binance/Yahoo fetch; it needs network. The default check is offline.

`--as-of` lets you simulate a date "as if today were" that date, useful for testing.

## Configuration

`config/portfolio-paper.json`:

```json
{
  "name": "portfolio-20-50-30",
  "weights": {"BTCUSDT": 0.20, "GLD": 0.50, "SPY": 0.30},
  "initial_cash": 10000.0,
  "cost_bps": 10.0,
  "start_date": "2018-01-01",
  "db_path": "state/portfolio-paper.sqlite",
  "max_stale_days": 5
}
```

To start from scratch **today** instead of doing a backfill:

```bash
make paper-reset                      # goes back to 2018
# or edit start_date and run:
make paper-reset
make paper-run
```

Changing weights: edit `weights`, `make paper-reset`, `make paper-run`.

## Leaving it running on its own

With `systemd` (recommended), using the files in `ops/systemd/`:

```bash
sudo cp ops/systemd/quant-portfolio-paper.* /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now quant-portfolio-paper.timer
systemctl list-timers | grep quant-portfolio
journalctl -u quant-portfolio-paper -f
```

The timer runs `make paper-run` every hour; since it is idempotent, it only processes
new days. You can also use `nohup make paper-loop &` if you do not use systemd.

## Health and status

- `state/portfolio-paper.heartbeat.json` is written on every run:

```json
{
  "name": "portfolio-20-50-30",
  "updated_at": "2026-12-08T21:46:54+00:00",
  "last_date": "2026-12-07",
  "stale_days": 1,
  "equity": 9990.0,
  "ok": true
}
```

- `make paper-status` returns **code 1** if `stale_days > max_stale_days`.
  That lets you use it in a cron/watchdog without parsing text.
- The SQLite database contains `account`, `positions`, `history`, `trades` and `meta`.

## Dashboard

```bash
make dashboard
```

Generates `docs/dashboard.html` (self-contained, no CDN) with equity, drawdown,
current vs target allocation, monthly returns, latest trades and the research
validation. The dashboard shows the **backfill research 2018-2026**; the $10k forward
runs separately and is not shown. It also leaves `docs/index.html` as a redirect
for GitHub Pages and `docs/dashboard_data.json` with the same numbers.
The research summaries (`docs/data/*.json`) are versioned so that the
dashboard also works in a clean clone.

## Limitations

- **It is a simulation**, not a broker. There are no orders, fills or real slippage.
- **T+1 data** and no intraday: a daily portfolio does not need ticks.
- **No holiday calendar**: "first business day" is a Monday-to-Friday approximation;
  if the market is closed, the rebalance happens on the next day with data.
- **No taxes** or withholdings.
- **No leverage** and no short.
- The backfill track record differs from the research simulator by **$0.53
  (0.0013%)** because the paper deducts costs from equity before investing while
  the simulator subtracts them from the period return; rounding adds a little.
  Both use the same documented calendar. The price source is not the cause: a
  paper backfill from the same Parquet ends at 41,307.2300, so the source effect
  is only **$0.0029**.
- This is not financial advice.

## Relationship to the results

The bot tracks the backtest in `docs/PORTFOLIO_RESULTS.md`; the backfill is shown
separately:

| Metric | Backtest | Backfill research | Forward $10k |
|---|---:|---:|---:|
| CAGR | 17.2% | 17.2% | n/a (1 close) |
| Max DD | -29.7% | -29.7% | 0.0% |
| Sharpe | 0.94 | ≈0.94 | n/a |
| Equity | — | 41,307 | 9,990 |

The backfill validates the implementation (direct Binance/Yahoo prices,
rebalancing). Engine and backfill use the same first-common-close calendar; the
$0.53 gap (41,307.23 vs 41,307.76, 0.0013%) is paper cost timing/compounding plus
rounding, not the price source. The forward is not compared yet: it has one
close. Do not mix the two.

## Paper check

`make paper-check` is the local data check for the paper route. It verifies:

- the SQLite DB and account exist;
- history is non-empty, unique, sorted and matches `last_processed`;
- equity/initial cash are positive and cash is not negative;
- target and current weights sum to 1 and match the config;
- trade prices, units, notionals and costs are finite and non-negative;
- `status.stale_days` is within `max_stale_days`;
- the heartbeat exists, is `ok`, has the same last date and equity.

`--fetch` adds a network check that the last rebalance trade prices still match a
fresh Binance/Yahoo fetch. The paper closes are intentionally **not** part of the
research Parquet manifests; this check is the paper-specific alternative.

## Next step

- Compare the paper bot against the backtest month by month.
- Alerts if the heartbeat goes stale or if the drift exceeds a threshold.
- Optional: a Streamlit view over `history` if interactive filtering is needed.

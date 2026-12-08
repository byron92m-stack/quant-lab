# Runbook

## Download data

```bash
make download
```

Downloads BTC/USDT 1d and 4h from 2017. The files are left in
`user_data/data/binance/`.

## Backtest

```bash
make backtest              # SmaVolTargetStrategy
make backtest-protections   # SmaVolTargetStrategy + protections
make backtest-trend         # SmaTrendStrategy (baseline)
```

Results are saved in `user_data/backtest_results/`.

## Research

```bash
make baselines
make validate
make validate-entry
```

Outputs in `research/out/`:

- `baselines.csv`
- `validation_summary.csv`
- `validation_walkforward.csv`
- `validation_entry_summary.csv`
- `validation_entry_walkforward.csv`
- `onchain_features.csv`

## Paper trading

```bash
make up
make logs
```

Stop with the watchdog installed:

```bash
sudo systemctl stop quant-watchdog.timer
make down
```

Resume:

```bash
make up
sudo systemctl start quant-watchdog.timer
```

If the watchdog killed the bot (`state/killed`), resume with:

```bash
make resume
```

The paper DB is `user_data/tradesv3.sma50vol.dryrun.sqlite`. It contains no keys.

## Protections

The strategy defines:

- `DailyLossGuard`: blocks entries until the next UTC day if the day's realized
  loss exceeds 3 % of the initial balance.
- `MaxDrawdown`: blocks entries for 30 days if the equity drawdown exceeds 20 % in
  365 days.
- `StoplossGuard`: blocks entries for 30 days after 3 stoplosses in 365 days.

Verify at startup:

```bash
docker compose logs freqtrade | grep 'Using Protections'
```

The protections block new entries; they do not close open positions. The watchdog
adds a hard kill switch that attempts to close positions via the local API before
stopping the bot.

## Local API and alerts

The watchdog uses Freqtrade's local REST API for flatten. The API listens only on
`127.0.0.1:8082` on the host, with Basic Auth and without OpenAPI. Credentials live in
`.env` (gitignored); create from `.env.example`:

```bash
cp .env.example .env
chmod 600 .env
```

Variables:

- `FREQTRADE_API_USERNAME`, `FREQTRADE_API_PASSWORD`;
- `FREQTRADE_API_JWT_SECRET`, `FREQTRADE_API_WS_TOKEN`;
- `WATCHDOG_API_URL` (default `http://127.0.0.1:8082/api/v1`);
- `WATCHDOG_TELEGRAM_BOT_TOKEN` + `WATCHDOG_TELEGRAM_CHAT_ID` (optional);
- `WATCHDOG_ALERT_WEBHOOK` (optional).

Without Telegram/webhook, alerts are left in `state/alerts.jsonl`.

```bash
make watchdog-api          # ping + open trades
make watchdog-test-alert   # alert test
make test-watchdog         # flatten with mock API
```

## Watchdog

Checks every 5 minutes:

- container `quant-freqtrade` running;
- last heartbeat under 5 minutes and status `RUNNING`;
- bot's `data_through` less than 3 days old;
- equity, drawdown and daily realized loss from the DB;
- errors in the last hour.

State: `state/watchdog.json`. Manual run:

```bash
make watchdog
python3 ops/watchdog.py --dry-run
```

Hard kill switch: if `data_through` exceeds 3 days, the daily realized loss exceeds
3 % or the drawdown exceeds 20 %, it writes `state/killed`, attempts to close positions with
`POST /forceexit` (45 s timeout), stops the container and does **not** restart it. If the
flatten fails, it still stops the bot and raises a critical alert. To resume:

```bash
make resume
```

If the container is not running or the heartbeat exceeds 10 minutes, it restarts at most
once every 30 minutes. If the heartbeat does not exist, it also restarts (with a
5-minute grace period from startup).

## systemd

Install the bot service and the watchdog timer:

```bash
make install-systemd
```

Verify:

```bash
systemctl status quant-freqtrade.service
systemctl status quant-watchdog.timer
```

## Pre-live checklist

- [ ] Backtest with costs and slippage.
- [ ] Documented walk-forward and holdout.
- [ ] DSR/PBO reviewed.
- [ ] 3-6 months of paper.
- [ ] Max drawdown within budget.
- [ ] Trade-only keys, no withdrawal.
- [ ] IP allowlist and subaccount.
- [x] Watchdog flatten implemented and tested with mock API.
- [ ] Flatten tested with a real position in paper.
- [ ] Telegram/webhook alerts tested with real credentials.
- [ ] Position reconciliation tested.

## Common issues

- No data: run `make download` and check `user_data/data/binance/`.
- The strategy cannot find the pair: check `pair_whitelist` in the config.
- Permissions: the container runs as uid 1000; the directories must belong to the local user.
- Invalid config: run `docker compose config` and check the Freqtrade log.

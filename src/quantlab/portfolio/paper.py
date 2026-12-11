"""Paper portfolio bot for the 20/50/30 (BTC/GLD/SPY) allocation.

It is a *simulator*: it never talks to an exchange account and never needs API
keys. It marks a virtual account to market with public daily closes and
rebalances to the target weights on the first trading day of each month.

Design choices
--------------
- Daily closes, T+1: the bot only processes completed daily bars, so it runs
  with one day of lag. This is the honest behaviour for a daily strategy.
- Monthly rebalance: first processed day of a new month, at that day's close.
- Costs: ``turnover * equity * cost_bps / 1e4`` (same convention as the
  backtest in ``quantlab.portfolio.backtest``).
- State: SQLite under ``state/`` (gitignored). Nothing is sent to a broker.

The module is intentionally dependency-light: pandas plus the existing public
data providers.
"""

import json
import math
import sqlite3
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pandas as pd

from quantlab.data.providers.binance import fetch_klines
from quantlab.data.providers.yahoo import fetch_chart
from quantlab.portfolio.target import TARGET_ID, TARGET_WEIGHTS

# Backwards-compatible alias for callers that imported the old constant.
DEFAULT_WEIGHTS = TARGET_WEIGHTS
YAHOO_BTC_FALLBACK = "BTC-USD"

SCHEMA = """
CREATE TABLE IF NOT EXISTS account (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    cash REAL NOT NULL,
    initial_cash REAL NOT NULL,
    start_date TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS positions (
    asset TEXT PRIMARY KEY,
    units REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS history (
    date TEXT PRIMARY KEY,
    equity REAL NOT NULL,
    cash REAL NOT NULL,
    units_json TEXT NOT NULL,
    weights_json TEXT NOT NULL,
    turnover REAL NOT NULL,
    cost REAL NOT NULL,
    rebalance INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    asset TEXT NOT NULL,
    side TEXT NOT NULL,
    units REAL NOT NULL,
    price REAL NOT NULL,
    notional REAL NOT NULL,
    cost REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def load_config(path):
    """Load and validate a JSON config."""

    data = json.loads(Path(path).read_text())
    data.setdefault("weights", DEFAULT_WEIGHTS)
    data.setdefault("initial_cash", 10000.0)
    data.setdefault("cost_bps", 10.0)
    data.setdefault("start_date", "2018-01-01")
    data.setdefault("db_path", "state/portfolio-paper.sqlite")
    data.setdefault("max_stale_days", 5)
    total = sum(float(w) for w in data["weights"].values())
    if abs(total - 1.0) > 1e-6:
        raise ValueError(f"weights must sum to 1, got {total}")
    if any(float(w) < 0 for w in data["weights"].values()):
        raise ValueError("weights must be non-negative")
    return data


def _retry(fn, attempts=3, delay=2.0):
    last = None
    for attempt in range(attempts):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001 - network boundary
            last = exc
            if attempt + 1 < attempts:
                time.sleep(delay)
    raise last


def fetch_prices(start, end):
    """Fetch daily closes for BTCUSDT, GLD and SPY on common dates.

    Returns a DataFrame indexed by date with the three asset columns. Uses
    Binance for BTC and falls back to Yahoo ``BTC-USD`` if Binance is blocked.
    """

    start = str(start)
    end = str(end)
    # Yahoo treats ``period2`` as exclusive at midnight and Binance can drop the
    # bar that opens exactly at ``end``; ask for one extra day and filter back.
    fetch_end = (pd.Timestamp(end) + pd.Timedelta(days=1)).date().isoformat()

    def btc_frame():
        frame = fetch_klines("BTCUSDT", "1d", start=start, end=fetch_end)
        if frame.empty:
            raise RuntimeError("Binance returned no BTC rows")
        return frame[["date", "close"]].rename(columns={"close": "BTCUSDT"})

    def btc_yahoo():
        frame = fetch_chart(YAHOO_BTC_FALLBACK, start=start, end=fetch_end)
        return frame[["date", "adj_close"]].rename(columns={"adj_close": "BTCUSDT"})

    try:
        btc = _retry(btc_frame)
    except Exception:  # noqa: BLE001 - explicit fallback
        btc = _retry(btc_yahoo)

    gld = _retry(
        lambda: fetch_chart("GLD", start=start, end=fetch_end)[["date", "adj_close"]]
    ).rename(columns={"adj_close": "GLD"})
    spy = _retry(
        lambda: fetch_chart("SPY", start=start, end=fetch_end)[["date", "adj_close"]]
    ).rename(columns={"adj_close": "SPY"})

    frame = btc.merge(gld, on="date").merge(spy, on="date")
    frame["date"] = pd.to_datetime(frame["date"]).dt.normalize()
    frame = frame.drop_duplicates("date").set_index("date").sort_index()
    frame = frame[~frame.isna().any(axis=1)]
    frame = frame[frame.index <= pd.Timestamp(end)]
    return frame[["BTCUSDT", "GLD", "SPY"]]


def _first_business_day(year, month):
    return pd.bdate_range(pd.Timestamp(year=year, month=month, day=1), periods=1)[0].date()


class PaperPortfolio:
    """SQLite-backed paper account with monthly rebalancing."""

    def __init__(
        self,
        db_path,
        weights=None,
        initial_cash=10000.0,
        cost_bps=10.0,
        name=TARGET_ID,
    ):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.weights = {k: float(v) for k, v in (weights or DEFAULT_WEIGHTS).items()}
        self.initial_cash = float(initial_cash)
        self.cost_bps = float(cost_bps)
        self.name = name
        self.assets = [a for a, w in self.weights.items() if w > 0]
        self._conn = sqlite3.connect(self.db_path)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(SCHEMA)
        self._conn.commit()

    # ------------------------------------------------------------------ setup
    @classmethod
    def from_config(cls, config):
        return cls(
            db_path=config["db_path"],
            weights=config.get("weights"),
            initial_cash=config.get("initial_cash", 10000.0),
            cost_bps=config.get("cost_bps", 10.0),
            name=config.get("name", TARGET_ID),
        )

    def close(self):
        self._conn.close()

    def initialized(self):
        return self._conn.execute("SELECT 1 FROM account WHERE id = 1").fetchone() is not None

    def _require_init(self):
        if not self.initialized():
            raise RuntimeError("paper account is not initialized; run `init` first")

    def _delete_all(self):
        with self._conn:
            for table in ("account", "positions", "history", "trades", "meta"):
                self._conn.execute(f"DELETE FROM {table}")

    def init(self, start_date=None, cash=None, reset=False):
        if self.initialized():
            if not reset:
                raise RuntimeError("paper account already exists; use reset or --reset")
            self._delete_all()
        cash = float(self.initial_cash if cash is None else cash)
        start = str(start_date or date.today().isoformat())
        last = (pd.Timestamp(start) - pd.Timedelta(days=1)).date().isoformat()
        now = datetime.now(UTC).isoformat(timespec="seconds")
        with self._conn:
            self._conn.execute(
                "INSERT INTO account (id, cash, initial_cash, start_date, created_at, updated_at) "
                "VALUES (1, ?, ?, ?, ?, ?)",
                (cash, cash, start, now, now),
            )
            for asset in self.assets:
                self._conn.execute("INSERT INTO positions (asset, units) VALUES (?, 0)", (asset,))
            self._set_meta("last_processed", last)
            self._set_meta("last_month", "")
        return self

    def reset(self, start_date=None, cash=None):
        self.init(start_date=start_date, cash=cash, reset=True)
        return self

    # ------------------------------------------------------------------ state
    def _set_meta(self, key, value):
        self._conn.execute("INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)", (key, value))

    def _get_meta(self, key):
        row = self._conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None

    def last_processed(self):
        value = self._get_meta("last_processed")
        return pd.Timestamp(value).date() if value else None

    def _cash(self):
        return float(self._conn.execute("SELECT cash FROM account WHERE id = 1").fetchone()["cash"])

    def _set_cash(self, cash):
        self._conn.execute("UPDATE account SET cash = ?, updated_at = ? WHERE id = 1", (cash, datetime.now(UTC).isoformat(timespec="seconds")))

    def _units(self):
        rows = self._conn.execute("SELECT asset, units FROM positions").fetchall()
        return {row["asset"]: float(row["units"]) for row in rows}

    def _set_units(self, units):
        for asset in self.assets:
            self._conn.execute(
                "UPDATE positions SET units = ? WHERE asset = ?", (units[asset], asset)
            )

    # ------------------------------------------------------------------ engine
    def process(self, prices):
        """Process new daily closes. Returns the number of days processed."""

        self._require_init()
        if prices is None or prices.empty:
            return 0
        frame = prices.copy()
        frame.index = pd.to_datetime(frame.index).normalize()
        frame = frame.sort_index()
        for asset in self.assets:
            if asset not in frame.columns:
                raise ValueError(f"missing price column: {asset}")

        last = self.last_processed()
        if last is not None:
            frame = frame[frame.index > pd.Timestamp(last)]

        processed = 0
        for timestamp, row in frame.iterrows():
            price = {asset: float(row[asset]) for asset in self.assets}
            if not all(v > 0 and math.isfinite(v) for v in price.values()):
                continue

            cash = self._cash()
            units = self._units()
            equity = cash + sum(units[a] * price[a] for a in self.assets)
            if equity <= 0:
                raise RuntimeError(f"non-positive equity on {timestamp.date()}")

            month_key = f"{timestamp.year}-{timestamp.month:02d}"
            previous_month = self._get_meta("last_month") or ""
            rebalance = previous_month != month_key

            turnover = 0.0
            cost = 0.0
            if rebalance:
                current_w = {
                    a: (units[a] * price[a] / equity if equity > 0 else 0.0) for a in self.assets
                }
                target = {a: self.weights.get(a, 0.0) for a in self.assets}
                turnover = sum(abs(target[a] - current_w[a]) for a in self.assets)
                cost = equity * turnover * self.cost_bps / 1e4
                investable = equity - cost
                new_units = {a: investable * target[a] / price[a] for a in self.assets}

                notional_total = sum(
                    abs(new_units[a] - units[a]) * price[a] for a in self.assets
                )
                for asset in self.assets:
                    delta = new_units[asset] - units[asset]
                    notional = abs(delta) * price[asset]
                    if notional < 1e-9:
                        continue
                    trade_cost = cost * notional / notional_total if notional_total > 0 else 0.0
                    self._conn.execute(
                        "INSERT INTO trades (date, asset, side, units, price, notional, cost) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (
                            timestamp.date().isoformat(),
                            asset,
                            "buy" if delta > 0 else "sell",
                            abs(delta),
                            price[asset],
                            notional,
                            trade_cost,
                        ),
                    )
                cash = investable - sum(new_units[a] * price[a] for a in self.assets)
                units = new_units
                self._set_units(units)
                self._set_cash(cash)

            equity_after = cash + sum(units[a] * price[a] for a in self.assets)
            weights_after = {
                a: (units[a] * price[a] / equity_after if equity_after > 0 else 0.0)
                for a in self.assets
            }
            self._conn.execute(
                "INSERT OR REPLACE INTO history "
                "(date, equity, cash, units_json, weights_json, turnover, cost, rebalance) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    timestamp.date().isoformat(),
                    equity_after,
                    cash,
                    json.dumps({a: units[a] for a in self.assets}, sort_keys=True),
                    json.dumps(weights_after, sort_keys=True),
                    turnover,
                    cost,
                    1 if rebalance else 0,
                ),
            )
            self._set_meta("last_processed", timestamp.date().isoformat())
            self._set_meta("last_month", month_key)
            processed += 1

        self._conn.commit()
        return processed

    # ------------------------------------------------------------------ read
    def history(self):
        rows = self._conn.execute("SELECT * FROM history ORDER BY date").fetchall()
        if not rows:
            return pd.DataFrame()
        frame = pd.DataFrame([dict(row) for row in rows])
        frame["date"] = pd.to_datetime(frame["date"])
        return frame.set_index("date").sort_index()

    def trades(self):
        rows = self._conn.execute("SELECT * FROM trades ORDER BY id").fetchall()
        return pd.DataFrame([dict(row) for row in rows])

    def status(self):
        self._require_init()
        account = self._conn.execute("SELECT * FROM account WHERE id = 1").fetchone()
        history = self.history()
        units = self._units()
        last_date = self.last_processed()

        if history.empty:
            equity = float(account["cash"])
            weights = {a: 0.0 for a in self.assets}
            total_return = None
            cagr = None
            max_dd = None
        else:
            last_row = history.iloc[-1]
            equity = float(last_row["equity"])
            weights = json.loads(last_row["weights_json"])
            total_return = equity / float(account["initial_cash"]) - 1
            series = history["equity"].astype(float)
            days = (series.index[-1] - series.index[0]).days
            cagr = (
                (series.iloc[-1] / series.iloc[0]) ** (365.25 / days) - 1
                if days > 0 and series.iloc[0] > 0
                else None
            )
            max_dd = float((series / series.cummax() - 1).min())

        stale_days = (date.today() - last_date).days if last_date else None
        last_rebalance_row = self._conn.execute(
            "SELECT date FROM history WHERE rebalance = 1 ORDER BY date DESC LIMIT 1"
        ).fetchone()
        last_rebalance = last_rebalance_row["date"] if last_rebalance_row else None

        if last_date is None:
            anchor = date.today()
        else:
            anchor = last_date
        year, month = (anchor.year + 1, 1) if anchor.month == 12 else (anchor.year, anchor.month + 1)
        next_rebalance = _first_business_day(year, month).isoformat()

        created_at = account["created_at"]
        created_date = pd.Timestamp(created_at).date()
        start_date = pd.Timestamp(account["start_date"]).date()
        # A few days of lag (weekend/holiday) is still a forward start; only a
        # material gap means the history was simulated as a backfill.
        mode = "backfill" if (created_date - start_date).days > 7 else "forward"
        forward_days = max(0, (last_date - created_date).days) if last_date else 0

        return {
            "name": self.name,
            "db_path": str(self.db_path),
            "start_date": account["start_date"],
            "created_at": created_at,
            "mode": mode,
            "forward_days": forward_days,
            "last_date": last_date.isoformat() if last_date else None,
            "stale_days": stale_days,
            "equity": equity,
            "cash": float(account["cash"]),
            "initial_cash": float(account["initial_cash"]),
            "total_return": total_return,
            "cagr": cagr,
            "max_dd": max_dd,
            "weights": {a: float(weights.get(a, 0.0)) for a in self.assets},
            "target": {a: self.weights[a] for a in self.assets},
            "drift": {a: float(weights.get(a, 0.0)) - self.weights[a] for a in self.assets},
            "units": units,
            "last_rebalance": last_rebalance,
            "next_rebalance": next_rebalance,
            "updated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        }

    def write_heartbeat(self, status, max_stale_days=5):
        path = self.db_path.with_suffix(".heartbeat.json")
        stale = status.get("stale_days")
        payload = {
            "name": self.name,
            "updated_at": status["updated_at"],
            "last_date": status["last_date"],
            "stale_days": stale,
            "equity": status["equity"],
            "ok": stale is not None and stale <= max_stale_days,
        }
        path.write_text(json.dumps(payload, indent=2) + "\n")
        return path


def run_once(config, as_of=None):
    """Fetch new closes, process them and write the heartbeat."""

    portfolio = PaperPortfolio.from_config(config)
    try:
        if not portfolio.initialized():
            portfolio.init(start_date=config.get("start_date"))
        end = (as_of or date.today()) - timedelta(days=1)
        last = portfolio.last_processed()
        fetch_start = config.get("start_date", "2018-01-01")
        if last is not None:
            fetch_start = max(pd.Timestamp(fetch_start), pd.Timestamp(last) - pd.Timedelta(days=7))
        prices = fetch_prices(pd.Timestamp(fetch_start).date(), end)
        processed = portfolio.process(prices)
        status = portfolio.status()
        portfolio.write_heartbeat(status, config.get("max_stale_days", 5))
        return processed, status
    finally:
        portfolio.close()

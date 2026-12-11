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

The persistence and pure accounting live in ``paper_store`` and
``paper_engine``; this module owns the orchestration and reporting.
"""

import json
import math
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pandas as pd

from quantlab.data.providers.binance import fetch_klines
from quantlab.data.providers.yahoo import fetch_chart
from quantlab.portfolio.paper_engine import process_day
from quantlab.portfolio.paper_store import PaperStore
from quantlab.portfolio.target import TARGET_ID, TARGET_WEIGHTS

# Backwards-compatible alias for callers that imported the old constant.
DEFAULT_WEIGHTS = TARGET_WEIGHTS
YAHOO_BTC_FALLBACK = "BTC-USD"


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
        db_path=None,
        weights=None,
        initial_cash=10000.0,
        cost_bps=10.0,
        name=TARGET_ID,
        store=None,
        read_only=False,
    ):
        self.weights = {k: float(v) for k, v in (weights or DEFAULT_WEIGHTS).items()}
        self.initial_cash = float(initial_cash)
        self.cost_bps = float(cost_bps)
        self.name = name
        self.assets = [a for a, w in self.weights.items() if w > 0]
        self.store = store or PaperStore(db_path, self.assets, read_only=read_only)
        self.db_path = Path(db_path) if db_path is not None else self.store.db_path

    # ------------------------------------------------------------------ setup
    @classmethod
    def from_config(cls, config, read_only=False):
        return cls(
            db_path=config["db_path"],
            weights=config.get("weights"),
            initial_cash=config.get("initial_cash", 10000.0),
            cost_bps=config.get("cost_bps", 10.0),
            name=config.get("name", TARGET_ID),
            read_only=read_only,
        )

    def close(self):
        self.store.close()

    def initialized(self):
        return self.store.initialized()

    def _require_init(self):
        if not self.initialized():
            raise RuntimeError("paper account is not initialized; run `init` first")

    def init(self, start_date=None, cash=None, reset=False):
        if self.initialized():
            if not reset:
                raise RuntimeError("paper account already exists; use reset or --reset")
            self.store.delete_all()
        cash = float(self.initial_cash if cash is None else cash)
        start = str(start_date or date.today().isoformat())
        last = (pd.Timestamp(start) - pd.Timedelta(days=1)).date().isoformat()
        now = datetime.now(UTC).isoformat(timespec="seconds")
        mode = "backfill" if (date.today() - pd.Timestamp(start).date()).days > 7 else "forward"
        self.store.initialize(start, cash, now, last, mode=mode)
        return self

    def reset(self, start_date=None, cash=None):
        self.init(start_date=start_date, cash=cash, reset=True)
        return self

    # ------------------------------------------------------------------ state
    def last_processed(self):
        return self.store.last_processed()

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

            month_key = f"{timestamp.year}-{timestamp.month:02d}"
            previous_month = self.store.get_meta("last_month") or ""
            rebalance = previous_month != month_key
            cash = self.store.cash()
            units = self.store.units()
            result = process_day(
                cash,
                units,
                price,
                self.weights,
                self.cost_bps,
                self.assets,
                rebalance,
                timestamp.date(),
            )

            if result.rebalance:
                for trade in result.trades:
                    self.store.insert_trade(timestamp.date().isoformat(), trade)
                self.store.set_units(result.units)
                self.store.set_cash(result.cash)

            self.store.insert_history(
                timestamp.date().isoformat(),
                result.equity,
                result.cash,
                result.units,
                result.weights,
                result.turnover,
                result.cost,
                result.rebalance,
            )
            self.store.set_meta("last_processed", timestamp.date().isoformat())
            self.store.set_meta("last_month", month_key)
            processed += 1

        self.store.commit()
        return processed

    # ------------------------------------------------------------------ read
    def history(self):
        return self.store.history()

    def trades(self):
        return self.store.trades()

    def status(self):
        self._require_init()
        account = self.store.account()
        history = self.history()
        units = self.store.units()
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
        last_rebalance = self.store.last_rebalance()

        if last_date is None:
            anchor = date.today()
        else:
            anchor = last_date
        year, month = (anchor.year + 1, 1) if anchor.month == 12 else (anchor.year, anchor.month + 1)
        next_rebalance = _first_business_day(year, month).isoformat()

        created_at = account["created_at"]
        created_date = pd.Timestamp(created_at).date()
        start_date = pd.Timestamp(account["start_date"]).date()
        # Prefer the explicit mode stored at initialization; keep the old
        # heuristic for databases created before the meta field existed.
        mode = self.store.get_meta("mode")
        if mode not in {"backfill", "forward"}:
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


def run_once(
    config,
    as_of=None,
    portfolio_factory=PaperPortfolio.from_config,
    price_loader=fetch_prices,
):
    """Fetch new closes, process them and write the heartbeat."""

    portfolio = portfolio_factory(config)
    try:
        if not portfolio.initialized():
            portfolio.init(start_date=config.get("start_date"))
        end = (as_of or date.today()) - timedelta(days=1)
        last = portfolio.last_processed()
        fetch_start = config.get("start_date", "2018-01-01")
        if last is not None:
            fetch_start = max(pd.Timestamp(fetch_start), pd.Timestamp(last) - pd.Timedelta(days=7))
        prices = price_loader(pd.Timestamp(fetch_start).date(), end)
        processed = portfolio.process(prices)
        status = portfolio.status()
        portfolio.write_heartbeat(status, config.get("max_stale_days", 5))
        return processed, status
    finally:
        portfolio.close()

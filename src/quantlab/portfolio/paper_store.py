"""SQLite persistence for the paper portfolio.

Keeps the schema, account/position state, history, trades and metadata in one
place. The accounting engine is in ``paper_engine.py``; the orchestration and
reporting are in ``paper.py``.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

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


class PaperStore:
    """Thin SQLite adapter used by :class:`PaperPortfolio`."""

    def __init__(self, db_path, assets, read_only=False):
        self.db_path = Path(db_path)
        self.read_only = bool(read_only)
        self.assets = list(assets)
        if not self.read_only:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        if self.read_only:
            uri = f"{self.db_path.resolve().as_uri()}?mode=ro"
            self._conn = sqlite3.connect(uri, uri=True, timeout=30)
        else:
            self._conn = sqlite3.connect(str(db_path), timeout=30)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA busy_timeout = 30000")
        if not self.read_only:
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    def _require_writable(self):
        if self.read_only:
            raise RuntimeError("paper store is read-only")

    def close(self):
        self._conn.close()

    def commit(self):
        self._require_writable()
        self._conn.commit()

    def initialized(self):
        return self._conn.execute("SELECT 1 FROM account WHERE id = 1").fetchone() is not None

    def delete_all(self):
        self._require_writable()
        with self._conn:
            for table in ("account", "positions", "history", "trades", "meta"):
                self._conn.execute(f"DELETE FROM {table}")

    def initialize(self, start, cash, created_at, last_processed, last_month="", mode=None):
        """Create the account, zero positions and the initial meta values."""

        self._require_writable()
        with self._conn:
            self._conn.execute(
                "INSERT INTO account (id, cash, initial_cash, start_date, created_at, updated_at) "
                "VALUES (1, ?, ?, ?, ?, ?)",
                (cash, cash, start, created_at, created_at),
            )
            for asset in self.assets:
                self._conn.execute(
                    "INSERT INTO positions (asset, units) VALUES (?, 0)", (asset,)
                )
            self.set_meta("last_processed", last_processed)
            self.set_meta("last_month", last_month)
            if mode is not None:
                self.set_meta("mode", mode)

    def set_meta(self, key, value):
        self._require_writable()
        self._conn.execute(
            "INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)", (key, value)
        )

    def get_meta(self, key):
        row = self._conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None

    def last_processed(self):
        value = self.get_meta("last_processed")
        return pd.Timestamp(value).date() if value else None

    def cash(self):
        row = self._conn.execute("SELECT cash FROM account WHERE id = 1").fetchone()
        return float(row["cash"])

    def set_cash(self, cash):
        self._require_writable()
        self._conn.execute(
            "UPDATE account SET cash = ?, updated_at = ? WHERE id = 1",
            (cash, datetime.now(UTC).isoformat(timespec="seconds")),
        )

    def units(self):
        rows = self._conn.execute("SELECT asset, units FROM positions").fetchall()
        return {row["asset"]: float(row["units"]) for row in rows}

    def set_units(self, units):
        self._require_writable()
        for asset in self.assets:
            self._conn.execute(
                "UPDATE positions SET units = ? WHERE asset = ?", (units[asset], asset)
            )

    def insert_trade(self, date, trade):
        self._require_writable()
        self._conn.execute(
            "INSERT INTO trades (date, asset, side, units, price, notional, cost) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                date,
                trade.asset,
                trade.side,
                trade.units,
                trade.price,
                trade.notional,
                trade.cost,
            ),
        )

    def insert_history(self, date, equity, cash, units, weights, turnover, cost, rebalance):
        self._require_writable()
        self._conn.execute(
            "INSERT OR REPLACE INTO history "
            "(date, equity, cash, units_json, weights_json, turnover, cost, rebalance) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                date,
                equity,
                cash,
                json.dumps(units, sort_keys=True),
                json.dumps(weights, sort_keys=True),
                turnover,
                cost,
                1 if rebalance else 0,
            ),
        )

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

    def account(self):
        row = self._conn.execute("SELECT * FROM account WHERE id = 1").fetchone()
        return dict(row) if row else None

    def last_rebalance(self):
        row = self._conn.execute(
            "SELECT date FROM history WHERE rebalance = 1 ORDER BY date DESC LIMIT 1"
        ).fetchone()
        return row["date"] if row else None

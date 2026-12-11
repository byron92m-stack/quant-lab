"""State and freshness checks for the local paper account.

The paper bot intentionally uses its own direct provider route; these checks
validate the SQLite state, heartbeat and (optionally) the last rebalance prices
against a fresh provider fetch. They are separate from the Parquet manifests.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from quantlab.portfolio.paper import PaperPortfolio, fetch_prices


@dataclass
class Check:
    name: str
    ok: bool
    detail: str = ""


def _add(checks: list[Check], name: str, ok: bool, detail: str = "") -> None:
    checks.append(Check(name, bool(ok), detail))


def _finite(value) -> bool:
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def _price_check(checks: list[Check], status: dict, trades: pd.DataFrame, fetch_fn) -> None:
    last_rebalance = status.get("last_rebalance")
    if not last_rebalance:
        _add(checks, "fetch.prices", True, "no rebalance to compare")
        return
    if trades.empty:
        _add(checks, "fetch.prices", True, "no trades to compare")
        return
    trade_dates = pd.to_datetime(trades["date"]).dt.date
    rows = trades[trade_dates == pd.Timestamp(last_rebalance).date()]
    if rows.empty:
        _add(checks, "fetch.prices", True, "no trades on last rebalance")
        return
    start = (pd.Timestamp(last_rebalance) - pd.Timedelta(days=7)).date()
    try:
        prices = fetch_fn(start, last_rebalance)
    except Exception as exc:  # noqa: BLE001 - network boundary
        _add(checks, "fetch.prices", False, f"fetch failed: {exc}")
        return
    if prices is None or prices.empty:
        _add(checks, "fetch.prices", False, "fetch returned no prices")
        return
    bad = []
    for _, row in rows.iterrows():
        asset = row["asset"]
        day = pd.Timestamp(row["date"]).normalize()
        if asset not in prices.columns or day not in prices.index:
            bad.append(f"{asset} missing on {day.date()}")
            continue
        reference = float(prices.loc[day, asset])
        actual = float(row["price"])
        if reference <= 0 or abs(actual / reference - 1) > 1e-4:
            bad.append(f"{asset} {actual:.6f} vs {reference:.6f}")
    _add(
        checks,
        "fetch.prices",
        not bad,
        "; ".join(bad) if bad else f"{len(rows)} trade prices match",
    )


def check_paper(config: dict, fetch: bool = False, fetch_fn=None) -> list[Check]:
    """Return a list of checks for the paper account described by ``config``."""

    checks: list[Check] = []
    db = Path(config["db_path"])
    _add(checks, "db.exists", db.exists(), str(db))
    if not db.exists():
        return checks

    try:
        portfolio = PaperPortfolio.from_config(config, read_only=True)
    except Exception as exc:  # noqa: BLE001 - corrupt state is a check
        _add(checks, "db.open", False, str(exc))
        return checks

    try:
        initialized = portfolio.initialized()
        _add(checks, "account.initialized", initialized)
        if not initialized:
            return checks

        history = portfolio.history()
        trades = portfolio.trades()
        status = portfolio.status()
        last = portfolio.last_processed()

        _add(checks, "history.present", not history.empty, f"{len(history)} rows")
        if history.empty:
            return checks

        _add(checks, "history.unique", history.index.is_unique)
        _add(checks, "history.sorted", history.index.is_monotonic_increasing)
        last_price_date = history.index.max().date()
        _add(
            checks,
            "history.last_processed",
            last == last_price_date,
            f"{last} vs {last_price_date}",
        )
        _add(
            checks,
            "status.last_date",
            status.get("last_date") == last_price_date.isoformat(),
            str(status.get("last_date")),
        )

        equity = float(status["equity"])
        cash = float(status["cash"])
        initial = float(status["initial_cash"])
        _add(checks, "equity.positive", _finite(equity) and equity > 0, f"{equity:.2f}")
        _add(checks, "cash.nonnegative", _finite(cash) and cash >= -1e-6, f"{cash:.6f}")
        _add(checks, "initial.positive", _finite(initial) and initial > 0, f"{initial:.2f}")

        target = status["target"]
        weights = status["weights"]
        _add(checks, "target.sum", abs(sum(target.values()) - 1.0) <= 1e-6)
        _add(checks, "weights.sum", abs(sum(weights.values()) - 1.0) <= 1e-6)
        _add(
            checks,
            "weights.valid",
            all(_finite(v) and v >= -1e-9 for v in weights.values()),
        )
        config_weights = {k: float(v) for k, v in config["weights"].items()}
        _add(
            checks,
            "target.matches_config",
            all(abs(target.get(k, 0.0) - v) <= 1e-9 for k, v in config_weights.items()),
        )

        _add(
            checks,
            "history.equity.positive",
            history["equity"].astype(float).map(lambda v: _finite(v) and v > 0).all(),
        )
        _add(
            checks,
            "history.cash.finite",
            history["cash"].astype(float).map(_finite).all(),
        )

        if not trades.empty:
            trade_dates = pd.to_datetime(trades["date"]).dt.date
            _add(checks, "trades.dates", bool((trade_dates <= last_price_date).all()))
            _add(
                checks,
                "trades.sides",
                bool(trades["side"].isin(["buy", "sell"]).all()),
            )
            for column in ("units", "price", "notional", "cost"):
                _add(
                    checks,
                    f"trades.{column}",
                    bool(
                        trades[column]
                        .astype(float)
                        .map(lambda v: _finite(v) and v >= 0)
                        .all()
                    ),
                )

        max_stale = config.get("max_stale_days", 5)
        stale = status.get("stale_days")
        _add(
            checks,
            "status.stale",
            stale is not None and stale <= max_stale,
            f"{stale} <= {max_stale}",
        )

        heartbeat_path = portfolio.db_path.with_suffix(".heartbeat.json")
        _add(checks, "heartbeat.exists", heartbeat_path.exists(), str(heartbeat_path))
        if heartbeat_path.exists():
            try:
                heartbeat = json.loads(heartbeat_path.read_text())
            except Exception as exc:  # noqa: BLE001 - corrupt state is a check
                _add(checks, "heartbeat.json", False, str(exc))
                heartbeat = None
            if heartbeat is not None:
                _add(checks, "heartbeat.ok", heartbeat.get("ok") is True, str(heartbeat.get("ok")))
                heartbeat_stale = heartbeat.get("stale_days")
                _add(
                    checks,
                    "heartbeat.stale",
                    heartbeat_stale is not None and heartbeat_stale <= max_stale,
                    f"{heartbeat_stale} <= {max_stale}",
                )
                _add(
                    checks,
                    "heartbeat.last_date",
                    heartbeat.get("last_date") == status.get("last_date"),
                    str(heartbeat.get("last_date")),
                )
                _add(
                    checks,
                    "heartbeat.equity",
                    _finite(heartbeat.get("equity"))
                    and abs(float(heartbeat["equity"]) - equity) <= max(0.01, abs(equity) * 1e-6),
                )

        if fetch:
            _price_check(checks, status, trades, fetch_fn or fetch_prices)
    except Exception as exc:  # noqa: BLE001 - corrupt state is a check
        _add(checks, "state.read", False, str(exc))
        return checks
    finally:
        portfolio.close()

    return checks

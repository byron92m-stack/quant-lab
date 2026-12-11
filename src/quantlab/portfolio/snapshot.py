"""Read-only dashboard data for the paper portfolio.

This module is the data seam between the paper account and the HTML renderer.
It reads the paper/backfill SQLite state, computes the same dashboard metrics,
and loads the curated research cards. It contains no HTML, CSS or JavaScript.

The renderer lives in ``research/make_dashboard.py``; the fallback builder is
injected by that script so ``quantlab`` does not import the research directory.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from quantlab.portfolio.paper import PaperPortfolio, load_config

DEFAULT_ROOT = Path(__file__).resolve().parents[3]
FallbackLoader = Callable[[dict, Path], "DashboardSnapshot | None"]


@dataclass
class DashboardSnapshot:
    """Normalized source for the dashboard renderer."""

    source: str
    config: dict
    status: dict
    equity: pd.Series
    trades: pd.DataFrame
    initial: float


def _config(root: Path) -> dict:
    config = load_config(root / "config/portfolio-paper.json")
    for key, default in (
        ("db_path", "state/portfolio-paper.sqlite"),
        ("backfill_db_path", "state/portfolio-paper-backfill-2018-2026.sqlite"),
    ):
        path = Path(config.get(key, default))
        config[key] = str(path if path.is_absolute() else root / path)
    return config


def _load_portfolio(
    config: dict, db_path: str, source: str = "paper"
) -> DashboardSnapshot | None:
    db = Path(db_path)
    if not db.exists():
        return None
    local = dict(config)
    local["db_path"] = str(db)
    try:
        portfolio = PaperPortfolio.from_config(local, read_only=True)
    except Exception:  # noqa: BLE001 - corrupt/unreadable state is not a snapshot
        return None
    try:
        if not portfolio.initialized():
            return None
        history = portfolio.history()
        if history.empty:
            return None
        status = portfolio.status()
        return DashboardSnapshot(
            source=source,
            config=local,
            status=status,
            equity=history["equity"].astype(float),
            trades=portfolio.trades(),
            initial=float(status["initial_cash"]),
        )
    except Exception:  # noqa: BLE001 - corrupt state is not a snapshot
        return None
    finally:
        portfolio.close()


def load_snapshot(
    source: str = "auto",
    root: Path | str = DEFAULT_ROOT,
    fallback_loader: FallbackLoader | None = None,
) -> DashboardSnapshot | None:
    """Load a dashboard snapshot.

    ``source`` is ``auto`` (backfill, then paper, then fallback), ``backfill``,
    ``paper`` or ``fallback``. Missing databases return ``None``; ``auto`` then
    tries the next source. The fallback is a callable so this module stays
    independent of the research scripts.
    """

    if source not in {"auto", "paper", "backfill", "fallback"}:
        raise ValueError(f"unknown dashboard source: {source}")

    root = Path(root)
    config = _config(root)
    if source in {"auto", "backfill"}:
        backfill = _load_portfolio(config, config["backfill_db_path"], source="backfill")
        if backfill is not None:
            return backfill
    if source in {"auto", "paper"}:
        paper = _load_portfolio(config, config["db_path"], source="paper")
        if paper is not None:
            return paper
    if source in {"auto", "fallback"} and fallback_loader is not None:
        return fallback_loader(config, root)
    return None


def snapshot_metrics(snapshot: DashboardSnapshot) -> dict:
    """Dashboard metrics from a snapshot's equity curve."""

    equity = snapshot.equity
    initial = snapshot.initial
    if len(equity) < 2:
        return {
            "cagr": None,
            "vol": None,
            "sharpe": None,
            "max_dd": 0.0,
            "calmar": None,
            "total_return": float(equity.iloc[-1] / initial - 1) if len(equity) else 0.0,
            "days": 0,
            "drawdown": pd.Series(
                [0.0],
                index=equity.index if len(equity) else [pd.Timestamp.today().normalize()],
            ),
        }
    returns = equity.pct_change().dropna()
    days = max((equity.index[-1] - equity.index[0]).days, 1)
    cagr = (equity.iloc[-1] / equity.iloc[0]) ** (365.25 / days) - 1
    vol = float(returns.std() * np.sqrt(252))
    sharpe = float(returns.mean() / returns.std() * np.sqrt(252)) if returns.std() > 0 else 0.0
    drawdown = equity / equity.cummax() - 1
    max_dd = float(drawdown.min())
    return {
        "cagr": float(cagr),
        "vol": vol,
        "sharpe": sharpe,
        "max_dd": max_dd,
        "calmar": float(cagr / abs(max_dd)) if max_dd else None,
        "total_return": float(equity.iloc[-1] / initial - 1),
        "days": days,
        "drawdown": drawdown,
    }


def monthly_returns(equity: pd.Series) -> pd.Series:
    if len(equity) < 2:
        return pd.Series(dtype=float)
    month_end = equity.groupby([equity.index.year, equity.index.month]).last()
    previous = month_end.shift(1)
    returns = month_end / previous - 1
    returns.iloc[0] = month_end.iloc[0] / equity.iloc[0] - 1
    return returns


def _research_json(root: Path, name: str):
    for base in (root / "research/out", root / "docs/data"):
        path = base / name
        if path.exists():
            try:
                return json.loads(path.read_text())
            except (OSError, json.JSONDecodeError):
                return None
    return None


def attribution_stats(root: Path):
    data = _research_json(root, "attribution.json")
    if data is None:
        return None
    return {
        "premium_cagr": data["rebalancing_premium"]["cagr"],
        "oos": data["oos_2025_2026"],
    }


def policy_stats(root: Path):
    data = _research_json(root, "policy_optimum.json")
    if data is None:
        return None
    best = data["rebalanced"]["max_sharpe"]
    no_btc = data["finalists"]["0.00/0.55/0.45"]["rebalanced"]
    return {
        "best_name": best["name"],
        "best_full": best["full"],
        "best_holdout": best["holdout"],
        "no_btc_holdout": no_btc["holdout"],
    }


def pbo_stats(root: Path):
    data = _research_json(root, "pbo_trio.json")
    if data is None:
        return None
    values = [
        item["pbo"]
        for item in data.get("pbo", {}).values()
        if isinstance(item, dict) and "pbo" in item
    ]
    return {
        "pbo8": data.get("pbo", {}).get("8", {}).get("pbo"),
        "pbo_min": min(values) if values else None,
        "pbo_max": max(values) if values else None,
        "rank": data.get("selected_holdout_rank"),
        "n": data.get("n"),
    }


def validation_stats(root: Path):
    data = _research_json(root, "trio_validation.json")
    if data is None:
        return None
    full = data.get("full", {})
    bootstrap = data.get("bootstrap_21", {})
    walk = data.get("walk_forward", {})
    return {
        "cagr": full.get("cagr"),
        "sharpe": full.get("sharpe"),
        "max_dd": full.get("max_dd"),
        "p_cagr_10": bootstrap.get("prob", {}).get("cagr_gt_10"),
        "p_dd_30": bootstrap.get("prob", {}).get("dd_worse_30"),
        "p_dd_40": bootstrap.get("prob", {}).get("dd_worse_40"),
        "fixed_oos": walk.get("comparison", {}).get("fixed_20_50_30", {}).get("cagr"),
        "wf_oos": walk.get("comparison", {}).get("wf_selected", {}).get("cagr"),
    }


def research_cards(root: Path | str = DEFAULT_ROOT) -> dict:
    """Load the four curated research cards and list missing files."""

    root = Path(root)
    names = ("attribution.json", "pbo_trio.json", "policy_optimum.json", "trio_validation.json")
    return {
        "attribution": attribution_stats(root),
        "pbo": pbo_stats(root),
        "policy": policy_stats(root),
        "validation": validation_stats(root),
        "missing": [name for name in names if _research_json(root, name) is None],
    }

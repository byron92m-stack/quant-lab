"""Robustness review of the paper base and nearby allocations.

Compares 20/50/30 with the lower-BTC candidates on full sample, holdout,
rolling windows, subperiods, turnover, bootstrap tails and OOS rank.

Reproduce with:

    python research/base_robustness.py
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from quantlab.config import TRAIN_END, research_window
from quantlab.portfolio.backtest import load_prices, metrics
from quantlab.portfolio.simulate import simulate_fixed_weights

CANDIDATES = {
    "20/50/30": {"BTCUSDT": 0.20, "GLD": 0.50, "SPY": 0.30},
    "15/45/40": {"BTCUSDT": 0.15, "GLD": 0.45, "SPY": 0.40},
    "10/50/40": {"BTCUSDT": 0.10, "GLD": 0.50, "SPY": 0.40},
    "5/50/45": {"BTCUSDT": 0.05, "GLD": 0.50, "SPY": 0.45},
    "0/55/45": {"BTCUSDT": 0.00, "GLD": 0.55, "SPY": 0.45},
}
PERIODS = {
    "2018-2020": ("2018-01-02", "2020-12-31"),
    "2021-2022": ("2021-01-01", "2022-12-31"),
    "2023-2024": ("2023-01-01", "2024-12-31"),
    "2025-2026": ("2025-01-01", "2026-12-07"),
}


def pct(values, q):
    return float(np.percentile(values, q))


def block_bootstrap(returns, block=21, n=1500, seed=42):
    values = returns.values
    total = len(values)
    rng = np.random.default_rng(seed)
    blocks = int(np.ceil(total / block))
    cagr, sharpe, dd = [], [], []
    for _ in range(n):
        starts = rng.integers(0, total, blocks)
        idx = np.concatenate([(np.arange(s, s + block) % total) for s in starts])[:total]
        dates = pd.date_range("2000-01-03", periods=total, freq="B")
        m = metrics(pd.Series(values[idx], index=dates))
        cagr.append(m["cagr"])
        sharpe.append(m["sharpe"])
        dd.append(m["max_dd"])
    return {
        "block": block,
        "n": n,
        "cagr": {"p5": pct(cagr, 5), "p50": pct(cagr, 50), "p95": pct(cagr, 95)},
        "sharpe": {"p5": pct(sharpe, 5), "p50": pct(sharpe, 50), "p95": pct(sharpe, 95)},
        "dd": {"p5": pct(dd, 5), "p50": pct(dd, 50), "p95": pct(dd, 95)},
        "prob": {
            "cagr_gt_0": float(np.mean(np.array(cagr) > 0)),
            "cagr_gt_10": float(np.mean(np.array(cagr) > 0.10)),
            "sharpe_gt_0.5": float(np.mean(np.array(sharpe) > 0.5)),
            "sharpe_gt_0.75": float(np.mean(np.array(sharpe) > 0.75)),
            "dd_worse_30": float(np.mean(np.array(dd) < -0.30)),
            "dd_worse_40": float(np.mean(np.array(dd) < -0.40)),
        },
    }


def rolling_metrics(returns):
    rows = []
    start = returns.index[0]
    while start + pd.Timedelta(days=365 * 3) <= returns.index[-1]:
        end = start + pd.Timedelta(days=365 * 3)
        m = metrics(returns.loc[start:end])
        rows.append(m)
        start = start + pd.Timedelta(days=182)
    if not rows:
        return {}
    cagr = np.array([row["cagr"] for row in rows], dtype=float)
    sharpe = np.array([row["sharpe"] for row in rows], dtype=float)
    dd = np.array([row["max_dd"] for row in rows], dtype=float)
    return {
        "windows": len(rows),
        "cagr_median": float(np.median(cagr)),
        "cagr_min": float(np.min(cagr)),
        "cagr_max": float(np.max(cagr)),
        "sharpe_median": float(np.median(sharpe)),
        "sharpe_min": float(np.min(sharpe)),
        "sharpe_max": float(np.max(sharpe)),
        "dd_worst": float(np.min(dd)),
        "positive": float(np.mean(cagr > 0)),
        "dd_worse_30": float(np.mean(dd < -0.30)),
    }


def subperiod_metrics(returns):
    out = {}
    for name, (start, end) in PERIODS.items():
        piece = returns.loc[start:end]
        if len(piece) > 1:
            out[name] = metrics(piece)
    return out


def oos_rank(candidate, rows):
    ordered = sorted(rows, key=lambda row: row["holdout_sharpe"], reverse=True)
    for position, row in enumerate(ordered, 1):
        weights = row["w"]
        if all(abs(weights[asset] - value) < 1e-9 for asset, value in candidate.items()):
            return position
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="research/out/base_robustness.json")
    parser.add_argument("--cost-bps", type=float, default=10.0)
    args = parser.parse_args()

    prices = research_window(load_prices(args.prices, ["BTCUSDT", "GLD", "SPY"]))
    trio = json.loads(Path("research/out/btc_trio.json").read_text())["rows"]
    pbo = json.loads(Path("research/out/pbo_trio.json").read_text())

    report = {
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "cost_bps": args.cost_bps,
        "pbo": {
            "min": min(item["pbo"] for item in pbo["pbo"].values() if "pbo" in item),
            "max": max(item["pbo"] for item in pbo["pbo"].values() if "pbo" in item),
            "rank_20_50_30": pbo["selected_holdout_rank"],
            "n": pbo["n"],
        },
        "candidates": {},
    }

    for name, weights in CANDIDATES.items():
        result = simulate_fixed_weights(prices, weights, args.cost_bps)
        returns = result.returns
        full = metrics(returns)
        holdout = metrics(returns[returns.index > pd.Timestamp(TRAIN_END)])
        years = max((returns.index[-1] - returns.index[0]).days / 365.25, 1.0)
        report["candidates"][name] = {
            "weights": weights,
            "full": full,
            "holdout": holdout,
            "rolling_3y": rolling_metrics(returns),
            "subperiods": subperiod_metrics(returns),
            "turnover_total": float(result.turnover.sum()),
            "turnover_per_year": float(result.turnover.sum() / years),
            "cost_drag_per_year": float(result.turnover.sum() * args.cost_bps / 1e4 / years),
            "bootstrap_21": block_bootstrap(returns, block=21),
            "bootstrap_63": block_bootstrap(returns, block=63),
            "oos_rank": oos_rank(weights, trio),
        }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")

    print("candidate   full CAGR/Sharpe/DD      holdout CAGR/Sharpe/DD    rank  turnover/y  cost/y")
    for name, item in report["candidates"].items():
        f, h = item["full"], item["holdout"]
        print(
            f"{name:<11} {f['cagr']*100:6.2f}% {f['sharpe']:5.2f} {f['max_dd']*100:6.2f}%   "
            f"{h['cagr']*100:6.2f}% {h['sharpe']:5.2f} {h['max_dd']*100:6.2f}%   "
            f"{item['oos_rank']:>4}  {item['turnover_per_year']:9.2f}  {item['cost_drag_per_year']*100:6.3f}%"
        )
    print(f"\nPBO {report['pbo']['min']:.2f}-{report['pbo']['max']:.2f} | rank 20/50/30 "
          f"{report['pbo']['rank_20_50_30']}/{report['pbo']['n']}")
    print(f"-> {out}")


if __name__ == "__main__":
    main()

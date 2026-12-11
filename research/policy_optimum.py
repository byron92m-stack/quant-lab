"""Optimum by policy: buy & hold vs monthly rebalanced.

The 17% headline is the rebalanced 20/50/30; the 12.9% is the same weights without
rebalancing. They are different policies, and the optimal mix is not the same.
This script computes, for both policies:

- best CAGR subject to max DD >= -30%;
- best Sharpe;
- a few finalists with full and 2025-26 OOS metrics.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from btc_pairs import simulate
from quantlab.config import TRAIN_END, research_window
from quantlab.portfolio.backtest import load_prices, metrics
from quantlab.portfolio.target import TARGET_KEY

ASSETS = ["BTCUSDT", "GLD", "SPY"]


def grid(step=0.05):
    n = int(round(1 / step))
    for i in range(n + 1):
        for j in range(n + 1 - i):
            k = n - i - j
            yield {"BTCUSDT": i / n, "GLD": j / n, "SPY": k / n}


def name_of(combo):
    return "/".join(f"{combo[a]:.2f}" for a in ASSETS)


def returns_stats(ret):
    equity = (1 + ret).cumprod()
    days = (ret.index[-1] - ret.index[0]).days
    cagr = equity.iloc[-1] ** (365.25 / days) - 1
    vol = ret.std() * np.sqrt(252)
    sharpe = ret.mean() / ret.std() * np.sqrt(252)
    dd = (equity / equity.cummax() - 1).min()
    return {"cagr": float(cagr), "sharpe": float(sharpe), "max_dd": float(dd), "vol": float(vol)}


def buy_hold_equity(prices, weights, initial=1000.0):
    units = pd.Series(weights).reindex(prices.columns).fillna(0.0) * initial / prices.iloc[0]
    return (units * prices).sum(axis=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="research/out/policy_optimum.json")
    parser.add_argument("--cost-bps", type=float, default=10.0)
    args = parser.parse_args()

    prices = research_window(load_prices(args.prices, ASSETS))
    cut = pd.Timestamp(TRAIN_END)
    combos = list(grid())
    names = [name_of(c) for c in combos]

    bh = {}
    reb = {}
    for combo, name in zip(combos, names):
        eq = buy_hold_equity(prices, combo)
        bh_ret = eq.pct_change().dropna()
        bh[name] = {
            "full": returns_stats(bh_ret),
            "holdout": returns_stats(bh_ret[bh_ret.index > cut]),
        }
        ret = simulate(prices, combo, args.cost_bps)
        reb[name] = {
            "full": metrics(ret),
            "holdout": metrics(ret[ret.index > cut]),
        }

    def best(policy, key, constraint=None):
        rows = [
            {"name": name, "full": value["full"], "holdout": value["holdout"]}
            for name, value in policy.items()
            if constraint is None or value["full"]["max_dd"] >= constraint
        ]
        return max(rows, key=lambda row: row["full"][key])

    report = {
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "cost_bps": args.cost_bps,
        "n": len(combos),
        "buy_hold": {
            "max_cagr_dd30": best(bh, "cagr", -0.30),
            "max_sharpe": best(bh, "sharpe"),
        },
        "rebalanced": {
            "max_cagr_dd30": best(reb, "cagr", -0.30),
            "max_sharpe": best(reb, "sharpe"),
        },
        "finalists": {
            name: {"buy_hold": bh[name], "rebalanced": reb[name]}
            for name in [TARGET_KEY, "0.10/0.50/0.40", "0.15/0.45/0.40", "0.05/0.50/0.45", "0.00/0.55/0.45"]
        },
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")

    def line(label, item):
        f, h = item["full"], item["holdout"]
        return (
            f"{label:<24} {f['cagr']*100:6.1f}% {f['sharpe']:5.2f} {f['max_dd']*100:7.1f}% "
            f"| hold {h['cagr']*100:6.1f}% {h['sharpe']:5.2f} {h['max_dd']*100:7.1f}%"
        )

    print("                         CAGR  Sharpe      DD  | hold CAGR Sharpe      DD")
    for policy in ("buy_hold", "rebalanced"):
        print(f"\n{policy}")
        for key in ("max_cagr_dd30", "max_sharpe"):
            row = report[policy][key]
            print(line(f"{key}: {row['name']}", row))
    print("\nfinalists")
    for name, item in report["finalists"].items():
        print(line(f"BH {name}", item["buy_hold"]))
        print(line(f"REB {name}", item["rebalanced"]))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

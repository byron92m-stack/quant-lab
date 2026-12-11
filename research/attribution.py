"""Attribution: rebalanced 20/50/30 vs buy-and-hold, plus the 2025-26 OOS check.

This is the missing decomposition the audit asked for: how much of the 17% is
the asset mix, how much is monthly rebalancing, and what happened out of sample.
"""

import argparse
import json
from pathlib import Path

import pandas as pd

from btc_pairs import simulate
from quantlab.config import TRAIN_END, research_window
from quantlab.portfolio.backtest import load_prices, metrics
from quantlab.portfolio.target import TARGET_NAME, TARGET_WEIGHTS

ASSETS = ["BTCUSDT", "GLD", "SPY", "TLT"]
WEIGHTS = TARGET_WEIGHTS


def buy_and_hold(prices, weights, initial=1000.0):
    units = pd.Series(weights).reindex(prices.columns).fillna(0.0) * initial / prices.iloc[0]
    equity = (units * prices).sum(axis=1)
    return equity.pct_change().dropna()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="research/out/attribution.json")
    parser.add_argument("--cost-bps", type=float, default=10.0)
    args = parser.parse_args()

    prices = research_window(load_prices(args.prices, ASSETS))
    cut = pd.Timestamp(TRAIN_END)

    rebalanced = simulate(prices, WEIGHTS, args.cost_bps)
    rebalanced_free = simulate(prices, WEIGHTS, 0.0)
    buy_hold = buy_and_hold(prices, WEIGHTS)

    def full(ret):
        return metrics(ret)

    oos = {}
    for name, ret in {
        f"{TARGET_NAME} rebalanced": rebalanced,
        f"{TARGET_NAME} buy & hold": buy_hold,
        "100% BTC": simulate(prices, {"BTCUSDT": 1.0}, args.cost_bps),
        "100% GLD": simulate(prices, {"GLD": 1.0}, args.cost_bps),
        "100% SPY": simulate(prices, {"SPY": 1.0}, args.cost_bps),
        "60/40 SPY-TLT": simulate(prices, {"SPY": 0.60, "TLT": 0.40}, args.cost_bps),
    }.items():
        oos[name] = metrics(ret[ret.index > cut])

    report = {
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "weights": WEIGHTS,
        "cost_bps": args.cost_bps,
        "full": {
            "rebalanced": full(rebalanced),
            "rebalanced_no_cost": full(rebalanced_free),
            "buy_hold": full(buy_hold),
        },
        "rebalancing_premium": {
            "cagr": full(rebalanced)["cagr"] - full(buy_hold)["cagr"],
            "sharpe": full(rebalanced)["sharpe"] - full(buy_hold)["sharpe"],
            "max_dd": full(rebalanced)["max_dd"] - full(buy_hold)["max_dd"],
            "cost_drag_cagr": full(rebalanced_free)["cagr"] - full(rebalanced)["cagr"],
        },
        "oos_2025_2026": oos,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")

    def line(label, m):
        return f"{label:<24} {m['cagr']*100:6.1f}% {m['sharpe']:5.2f} {m['max_dd']*100:7.1f}%"

    print("full 2018-2026")
    print("                         CAGR  Sharpe      DD")
    print(line(f"{TARGET_NAME} rebalanced", report["full"]["rebalanced"]))
    print(line(f"{TARGET_NAME} no cost", report["full"]["rebalanced_no_cost"]))
    print(line(f"{TARGET_NAME} buy & hold", report["full"]["buy_hold"]))
    p = report["rebalancing_premium"]
    print(
        f"premium: CAGR {p['cagr']*100:+.1f} pp | Sharpe {p['sharpe']:+.2f} | "
        f"DD {p['max_dd']*100:+.1f} pp | cost drag {p['cost_drag_cagr']*100:+.2f} pp"
    )

    print("\nOOS 2025-2026")
    print("                         CAGR  Sharpe      DD")
    for name, m in report["oos_2025_2026"].items():
        print(line(name, m))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

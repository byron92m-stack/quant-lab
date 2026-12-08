import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from quantlab.config import RESEARCH_START, TRAIN_END, research_window
from quantlab.portfolio.backtest import load_prices, metrics
from btc_pairs import simulate

ASSETS = ["BTCUSDT", "GLD", "SPY"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="research/out/btc_trio.json")
    parser.add_argument("--step", type=float, default=0.05)
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--start", default=RESEARCH_START)
    args = parser.parse_args()

    prices = research_window(load_prices(args.prices, ASSETS), args.start)
    corr = prices.pct_change().corr()
    steps = int(round(1 / args.step))
    rows = []
    for i in range(steps + 1):
        for j in range(steps + 1 - i):
            k = steps - i - j
            w = {"BTCUSDT": i / steps, "GLD": j / steps, "SPY": k / steps}
            ret = simulate(prices, w, args.cost_bps)
            full = metrics(ret)
            train = metrics(ret[ret.index <= pd.Timestamp(TRAIN_END)])
            hold = metrics(ret[ret.index > pd.Timestamp(TRAIN_END)])
            rows.append(
                {
                    "w": w,
                    "btc": w["BTCUSDT"],
                    "cagr": full["cagr"],
                    "vol": full["vol"],
                    "sharpe": full["sharpe"],
                    "max_dd": full["max_dd"],
                    "calmar": full["calmar"],
                    "train_sharpe": train["sharpe"],
                    "train_cagr": train["cagr"],
                    "holdout_sharpe": hold["sharpe"],
                    "holdout_cagr": hold["cagr"],
                    "holdout_dd": hold["max_dd"],
                }
            )

    report = {
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "step": args.step,
        "cost_bps": args.cost_bps,
        "correlation": {a: {b: float(corr.loc[a, b]) for b in ASSETS} for a in ASSETS},
        "rows": rows,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")

    def fmt(r):
        w = r["w"]
        return (
            f"BTC {w['BTCUSDT']*100:3.0f}% GLD {w['GLD']*100:3.0f}% SPY {w['SPY']*100:3.0f}% | "
            f"CAGR {r['cagr']*100:5.1f}% vol {r['vol']*100:4.1f}% "
            f"Sharpe {r['sharpe']:5.2f} DD {r['max_dd']*100:6.1f}% Calmar {r['calmar']:5.2f} | "
            f"hold Sharpe {r['holdout_sharpe']:5.2f}"
        )

    print(f"\nCorrelations:\n{corr.round(3)}")

    print("\n== Top 10 Sharpe full ==")
    for r in sorted(rows, key=lambda r: r["sharpe"], reverse=True)[:10]:
        print(fmt(r))

    print("\n== Top 10 CAGR with DD >= -30% ==")
    for r in sorted([x for x in rows if x["max_dd"] >= -0.30], key=lambda r: r["cagr"], reverse=True)[:10]:
        print(fmt(r))

    print("\n== Top 10 CAGR with DD >= -35% ==")
    for r in sorted([x for x in rows if x["max_dd"] >= -0.35], key=lambda r: r["cagr"], reverse=True)[:10]:
        print(fmt(r))

    print("\n== Top 10 CAGR with DD >= -40% ==")
    for r in sorted([x for x in rows if x["max_dd"] >= -0.40], key=lambda r: r["cagr"], reverse=True)[:10]:
        print(fmt(r))

    print("\n== Top 10 Calmar ==")
    for r in sorted(rows, key=lambda r: r["calmar"], reverse=True)[:10]:
        print(fmt(r))

    print("\n== Best holdout Sharpe among those with full Sharpe >= 0.75 ==")
    pool = [x for x in rows if x["sharpe"] >= 0.75]
    for r in sorted(pool, key=lambda r: r["holdout_sharpe"], reverse=True)[:10]:
        print(fmt(r))

    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

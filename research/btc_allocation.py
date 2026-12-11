import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from quantlab.portfolio.backtest import load_prices, metrics, run
from quantlab.config import RESEARCH_START, TRAIN_END, research_window

ASSETS = ["BTCUSDT", "GLD", "SHY", "SPY", "TLT", "AAPL"]


def overlay(btc_ret, sleeve_ret, btc_weight, cost_bps=10.0, rebalance=None):
    dates = btc_ret.index.intersection(sleeve_ret.index)
    btc_ret = btc_ret.loc[dates]
    sleeve_ret = sleeve_ret.loc[dates]
    if rebalance is None:
        months = dates.to_period("M")
        rebalance = set(dates[months != np.roll(months, 1)])
        rebalance.add(dates[0])
    current = 0.0
    out = []
    weights = []
    for date in dates:
        if date in rebalance:
            turnover = abs(btc_weight - current)
            current = btc_weight
        else:
            turnover = 0.0
        gross = current * btc_ret.loc[date] + (1 - current) * sleeve_ret.loc[date]
        net = gross - turnover * cost_bps / 1e4
        out.append(net)
        weights.append(current)
        if gross > -1:
            current = current * (1 + btc_ret.loc[date]) / (1 + gross)
    return pd.Series(out, index=dates), pd.Series(weights, index=dates)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="/freqtrade/data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="/freqtrade/research/out/btc_allocation.json")
    parser.add_argument("--step", type=float, default=0.05)
    parser.add_argument("--cost-bps", type=float, default=10.0)
    args = parser.parse_args()

    prices = research_window(load_prices(args.prices, ASSETS))
    btc_ret = prices["BTCUSDT"].pct_change().dropna()
    first_of_month = {}
    for day in prices.index:
        first_of_month.setdefault(day.to_period("M"), day)
    rebalance = {
        date
        for date, start in zip(prices.index[1:], prices.index[:-1])
        if first_of_month[start.to_period("M")] == start
    }
    sleeves = {
        "60_40": run(prices, "60_40", cost_bps=args.cost_bps).returns,
        "risk_budget_nobtc": run(prices, "risk_budget_nobtc", cost_bps=args.cost_bps).returns,
    }
    rows = []
    weights = [round(i * args.step, 2) for i in range(int(1 / args.step) + 1)]
    for sleeve_name, sleeve_ret in sleeves.items():
        for weight in weights:
            ret, w = overlay(btc_ret, sleeve_ret, weight, args.cost_bps, rebalance)
            train = ret[ret.index <= pd.Timestamp(TRAIN_END)]
            holdout = ret[ret.index > pd.Timestamp(TRAIN_END)]
            rows.append(
                {
                    "sleeve": sleeve_name,
                    "btc_weight": weight,
                    "full": metrics(ret, f"{sleeve_name}_{weight}"),
                    "train": metrics(train, f"{sleeve_name}_{weight}"),
                    "holdout": metrics(holdout, f"{sleeve_name}_{weight}"),
                }
            )

    report = {
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "step": args.step,
        "cost_bps": args.cost_bps,
        "rows": rows,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")

    for sleeve_name in sleeves:
        subset = [r for r in rows if r["sleeve"] == sleeve_name]
        print(f"\n{sleeve_name}")
        print("BTC wt  CAGR  vol  Sharpe  DD  holdout Sharpe  holdout DD")
        for r in subset:
            f, h = r["full"], r["holdout"]
            print(
                f"{r['btc_weight']:.2f} {f['cagr']*100:6.1f}% {f['vol']*100:5.1f}% "
                f"{f['sharpe']:6.2f} {f['max_dd']*100:6.1f}% {h['sharpe']:14.2f} "
                f"{h['max_dd']*100:10.1f}%"
            )
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

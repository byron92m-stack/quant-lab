import argparse
import json
from datetime import UTC
from pathlib import Path

import numpy as np
import pandas as pd

from dca_monthly import fetch_yahoo, xirr
from quantlab.portfolio.target import TARGET_NAME, TARGET_WEIGHTS

TICKERS = {"BTCUSDT": "BTC-USD", "GLD": "GLD", "SPY": "SPY"}
SCENARIOS = {
    "100% BTC": {"BTCUSDT": 1.0, "GLD": 0.0, "SPY": 0.0},
    "100% GLD": {"BTCUSDT": 0.0, "GLD": 1.0, "SPY": 0.0},
    "100% SPY": {"BTCUSDT": 0.0, "GLD": 0.0, "SPY": 1.0},
    TARGET_NAME: TARGET_WEIGHTS,
    "15/45/40": {"BTCUSDT": 0.15, "GLD": 0.45, "SPY": 0.40},
    "10/50/40": {"BTCUSDT": 0.10, "GLD": 0.50, "SPY": 0.40},
}


def load_prices(start, end):
    series = {asset: fetch_yahoo(ticker, start, end) for asset, ticker in TICKERS.items()}
    frame = pd.DataFrame(series).dropna().sort_index()
    return frame


def simulate(prices, weights, amount=100.0, cost_bps=10.0):
    dates = prices.index
    months = dates.to_period("M")
    first = set(dates[months != np.roll(months, 1)])
    first.add(dates[0])
    target = pd.Series(weights).reindex(prices.columns).fillna(0.0)
    units = pd.Series(0.0, index=prices.columns)
    cash = 0.0
    invested = 0.0
    flows = []
    values = []
    twr = []
    prev_value = None
    for date in dates:
        price = prices.loc[date]
        contribution = 0.0
        if date in first:
            cash += amount
            invested += amount
            contribution = amount
            flows.append((date, -amount))
        total = float((units * price).sum() + cash)
        if date in first and total > 0:
            current = (units * price) / total
            turnover = float((target - current).abs().sum())
            cost = total * turnover * cost_bps / 1e4
            total_after = total - cost
            units = total_after * target / price
            cash = total_after - float((units * price).sum())
        value = float((units * price).sum() + cash)
        if prev_value is not None and prev_value > 0:
            twr.append((value - contribution) / prev_value - 1)
        prev_value = value
        values.append(value)

    final_value = values[-1]
    flows.append((dates[-1], final_value))
    dates_x = [d.to_pydatetime().replace(tzinfo=UTC) for d, _ in flows]
    amounts = [a for _, a in flows]
    account = pd.Series(values, index=dates)
    max_dd_account = float((account / account.cummax() - 1).min())
    twr = pd.Series(twr, index=dates[1:])
    equity = (1 + twr).cumprod()
    twr_cagr = float(equity.iloc[-1] ** (365.25 / max((dates[-1] - dates[1]).days, 1)) - 1)
    twr_dd = float((equity / equity.cummax() - 1).min())
    return {
        "weights": weights,
        "invested": invested,
        "final_value": final_value,
        "profit": final_value - invested,
        "roi": final_value / invested - 1,
        "xirr": xirr(dates_x, amounts),
        "max_dd_account": max_dd_account,
        "twr_cagr": twr_cagr,
        "twr_max_dd": twr_dd,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="2016-12-01")
    parser.add_argument("--end", default="2026-12-08")
    parser.add_argument("--amount", type=float, default=100.0)
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--out", default="research/out/dca_trio.json")
    args = parser.parse_args()

    prices = load_prices(args.start, args.end)
    results = []
    for name, weights in SCENARIOS.items():
        r = simulate(prices, weights, args.amount, args.cost_bps)
        r["name"] = name
        results.append(r)

    report = {
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "months": int(prices.index.to_period("M").nunique()),
        "amount_per_month": args.amount,
        "cost_bps": args.cost_bps,
        "results": results,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")

    print(f"{'Portfolio':<10} {'Invested':>10} {'Final':>10} {'ROI':>8} {'XIRR':>7} "
          f"{'Account DD':>10} {'TWR CAGR':>9} {'TWR DD':>8}")
    for r in results:
        print(
            f"{r['name']:<10} {r['invested']:10.0f} {r['final_value']:10.0f} "
            f"{r['roi']*100:7.0f}% {r['xirr']*100:6.1f}% "
            f"{r['max_dd_account']*100:9.1f}% {r['twr_cagr']*100:8.1f}% {r['twr_max_dd']*100:7.1f}%"
        )
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

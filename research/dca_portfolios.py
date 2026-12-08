import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, "/freqtrade/src")
sys.path.insert(0, "/freqtrade/research")

from dca_monthly import xirr
from quantlab.portfolio.backtest import target_weights
from dca_monthly import fetch_yahoo

ASSETS = ["BTCUSDT", "GLD", "SHY", "SPY", "TLT", "AAPL"]
YAHOO = {"BTCUSDT": "BTC-USD", "GLD": "GLD", "SHY": "SHY", "SPY": "SPY", "TLT": "TLT", "AAPL": "AAPL"}


def load_prices(start, end):
    series = {asset: fetch_yahoo(ticker, start, end) for asset, ticker in YAHOO.items()}
    frame = pd.DataFrame(series).dropna().sort_index()
    return frame.rename(columns={v: k for k, v in YAHOO.items()})


def target_for(method, history, columns, sat):
    if method == "btc":
        return target_weights(history, columns, "btc")
    if method == "60_40":
        return target_weights(history, columns, "60_40")
    return target_weights(history, columns, "risk_budget", satellite="AAPL", sat_weight=sat)


def simulate(prices, method, amount=100.0, cost_bps=10.0, sat=0.0):
    returns = prices.pct_change().dropna()
    dates = prices.index
    months = dates.to_period("M")
    rebalance = set(dates[months != __import__("numpy").roll(months, 1)])
    rebalance.add(dates[0])
    units = pd.Series(0.0, index=prices.columns)
    cash = 0.0
    invested = 0.0
    flows = []
    values = []
    for date in dates:
        total = float((units * prices.loc[date]).sum() + cash)
        if date in rebalance:
            cash += amount
            invested += amount
            flows.append((date, -amount))
            total = float((units * prices.loc[date]).sum() + cash)
            if total > 0:
                current = (units * prices.loc[date]) / total
            else:
                current = pd.Series(0.0, index=prices.columns)
            target = target_for(method, returns.loc[:date].iloc[:-1], prices.columns, sat)
            turnover = float((target - current).abs().sum())
            cost = total * turnover * cost_bps / 1e4
            total_after = total - cost
            units = total_after * target / prices.loc[date]
            cash = total_after - float((units * prices.loc[date]).sum())
        values.append(float((units * prices.loc[date]).sum() + cash))
    final_value = values[-1]
    flows.append((dates[-1], final_value))
    dates_x = [d.to_pydatetime().replace(tzinfo=__import__("datetime").UTC) for d, _ in flows]
    amounts = [a for _, a in flows]
    return {
        "method": method,
        "satellite": sat,
        "invested": invested,
        "final_value": final_value,
        "profit": final_value - invested,
        "roi": final_value / invested - 1,
        "xirr": xirr(dates_x, amounts),
        "max_dd_total_value": float((pd.Series(values) / pd.Series(values).cummax() - 1).min()),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="2016-12-01")
    parser.add_argument("--end", default="2026-12-08")
    parser.add_argument("--amount", type=float, default=100.0)
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--out", default="research/out/dca_portfolios_10y.json")
    args = parser.parse_args()
    prices = load_prices(args.start, args.end)
    results = [
        simulate(prices, "btc", args.amount, args.cost_bps),
        simulate(prices, "60_40", args.amount, args.cost_bps),
        simulate(prices, "risk_budget", args.amount, args.cost_bps, sat=0.10),
    ]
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
    print(json.dumps(report, indent=2))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

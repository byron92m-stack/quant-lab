import argparse
import json
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq


def fetch_yahoo(symbol, start, end):
    query = urllib.parse.urlencode(
        {
            "period1": int(pd.Timestamp(start, tz="UTC").timestamp()),
            "period2": int(pd.Timestamp(end, tz="UTC").timestamp()),
            "interval": "1d",
        }
    )
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?{query}"
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode())
    result = payload["chart"]["result"][0]
    quote = result["indicators"]["quote"][0]
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(result["timestamp"], unit="s", utc=True).tz_convert(None).normalize(),
            "close": quote["close"],
        }
    )
    frame = frame.dropna().drop_duplicates("date").sort_values("date").set_index("date")
    return frame["close"]


def xirr(dates, amounts):
    d0 = dates[0]
    def npv(rate):
        return sum(a / (1 + rate) ** ((d - d0).days / 365.25) for d, a in zip(dates, amounts))
    try:
        return float(brentq(npv, -0.9999, 10.0, maxiter=200))
    except Exception:
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbol", default="BTC-USD")
    parser.add_argument("--start", default="2016-12-01")
    parser.add_argument("--end", default="2026-12-08")
    parser.add_argument("--amount", type=float, default=100.0)
    parser.add_argument("--fee", type=float, default=0.001)
    parser.add_argument("--out", default="research/out/dca_monthly_10y.json")
    args = parser.parse_args()

    prices = fetch_yahoo(args.symbol, args.start, args.end)
    months = prices.groupby(prices.index.to_period("M")).head(1)
    units = 0.0
    invested = 0.0
    flows = []
    buy_rows = []
    for date, price in months.items():
        spend = args.amount
        bought = spend * (1 - args.fee) / price
        units += bought
        invested += spend
        flows.append((date, -spend))
        buy_rows.append({"date": str(date.date()), "price": float(price), "units": bought})
    final_price = float(prices.iloc[-1])
    final_value = units * final_price
    flows.append((prices.index[-1], final_value))
    dates = [d.to_pydatetime().replace(tzinfo=UTC) for d, _ in flows]
    amounts = [a for _, a in flows]
    irr = xirr(dates, amounts)

    lump_units = invested * (1 - args.fee) / float(prices.iloc[0])
    lump_value = lump_units * final_price

    peak = prices.cummax()
    btc_dd = float((prices / peak - 1).min())

    report = {
        "symbol": args.symbol,
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "months": int(len(months)),
        "amount_per_month": args.amount,
        "fee": args.fee,
        "invested": invested,
        "btc_units": units,
        "average_cost": invested / units,
        "final_price": final_price,
        "final_value": final_value,
        "profit": final_value - invested,
        "roi": final_value / invested - 1,
        "xirr": irr,
        "btc_max_dd": btc_dd,
        "lump_sum": {
            "invested": invested,
            "final_value": lump_value,
            "roi": lump_value / invested - 1,
        },
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

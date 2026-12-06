import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv


def load_data(data_dir, pair, timeframe, fng_file):
    path = find_ohlcv(data_dir, pair, timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date").sort_index()
    fng = pd.read_csv(fng_file)
    fng["date"] = pd.to_datetime(fng["date"])
    frame["fng"] = fng.set_index("date")["fng"].reindex(frame.index).ffill()
    return frame, path


def simulate(frame, buy_max, sell_min, budget=10000.0, fee=0.001, step=7):
    close = frame["close"].to_numpy(dtype=float)
    fng = frame["fng"].to_numpy(dtype=float)
    dates = frame.index
    count = len(close)
    schedule = list(range(0, count, step))
    if schedule[-1] != count - 1:
        schedule.append(count - 1)
    amount = budget / len(schedule)
    cash = budget
    units = 0.0
    buys = 0
    sells = 0
    invested = 0.0
    proceeds = 0.0
    btc_bought = 0.0
    btc_sold = 0.0
    values = []
    in_market = 0

    for index in range(count):
        if index in schedule:
            if units > 0 and fng[index] >= sell_min:
                proceeds += units * close[index] * (1.0 - fee)
                cash += units * close[index] * (1.0 - fee)
                btc_sold += units
                units = 0.0
                sells += 1
            elif fng[index] <= buy_max and cash > 0:
                spend = min(amount, cash)
                if spend > 0:
                    bought = spend * (1.0 - fee) / close[index]
                    units += bought
                    btc_bought += bought
                    cash -= spend
                    invested += spend
                    buys += 1
        values.append(cash + units * close[index])
        if units > 0:
            in_market += 1

    values = np.asarray(values, dtype=float)
    peak = np.maximum.accumulate(values)
    max_dd = float(np.min(values / peak - 1.0))
    final = float(values[-1])
    days = max((dates[-1] - dates[0]).days, 1)
    return {
        "final_value": final,
        "profit": final - budget,
        "roi": final / budget - 1.0,
        "cagr": (final / budget) ** (365.25 / days) - 1.0 if final > 0 else -1.0,
        "max_dd": max_dd,
        "buys": buys,
        "sells": sells,
        "invested": invested,
        "proceeds": proceeds,
        "cash_left": cash,
        "btc_left": units,
        "btc_bought": btc_bought,
        "btc_sold": btc_sold,
        "time_in_market": in_market / count,
        "avg_buy": invested / btc_bought if btc_bought > 0 else None,
    }


def dca(frame, budget=10000.0, fee=0.001, step=7):
    close = frame["close"].to_numpy(dtype=float)
    count = len(close)
    schedule = list(range(0, count, step))
    if schedule[-1] != count - 1:
        schedule.append(count - 1)
    amount = budget / len(schedule)
    cash = budget
    units = 0.0
    values = []
    for index in range(count):
        if index in schedule:
            spend = min(amount, cash)
            if spend > 0:
                units += spend * (1.0 - fee) / close[index]
                cash -= spend
        values.append(cash + units * close[index])
    values = np.asarray(values, dtype=float)
    peak = np.maximum.accumulate(values)
    final = float(values[-1])
    days = max((frame.index[-1] - frame.index[0]).days, 1)
    return {
        "final_value": final,
        "profit": final - budget,
        "roi": final / budget - 1.0,
        "cagr": (final / budget) ** (365.25 / days) - 1.0,
        "max_dd": float(np.min(values / peak - 1.0)),
        "cash_left": cash,
        "btc_left": units,
    }


def lump(frame, budget=10000.0, fee=0.001):
    price = float(frame["close"].iloc[0])
    units = budget * (1.0 - fee) / price
    final = units * float(frame["close"].iloc[-1])
    days = max((frame.index[-1] - frame.index[0]).days, 1)
    return {
        "final_value": final,
        "profit": final - budget,
        "roi": final / budget - 1.0,
        "cagr": (final / budget) ** (365.25 / days) - 1.0,
        "max_dd": float(np.min(frame["close"] / frame["close"].cummax() - 1.0)),
        "cash_left": 0.0,
        "btc_left": units,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--fng-file", default="/freqtrade/data/external/fear_greed.csv")
    parser.add_argument("--budget", type=float, default=10000.0)
    parser.add_argument("--fee", type=float, default=0.001)
    parser.add_argument("--start", default="2018-02-01")
    parser.add_argument("--out", default="research/out/fng_dca_summary.csv")
    args = parser.parse_args()

    frame, path = load_data(args.data_dir, args.pair, args.timeframe, args.fng_file)
    frame = frame[frame.index >= pd.Timestamp(args.start)].dropna(subset=["fng"])

    rows = []
    for name, buy_max, sell_min in (
        ("FNG DCA 20/80", 20, 80),
        ("FNG DCA 15/85", 15, 85),
        ("FNG DCA 25/75", 25, 75),
    ):
        result = simulate(frame, buy_max, sell_min, budget=args.budget, fee=args.fee)
        rows.append({"strategy": name, "buy_max": buy_max, "sell_min": sell_min, **result})
    weekly = dca(frame, budget=args.budget, fee=args.fee)
    rows.append({"strategy": "DCA weekly", "buy_max": None, "sell_min": None, **weekly})
    buy_hold = lump(frame, budget=args.budget, fee=args.fee)
    rows.append({"strategy": "Buy & hold", "buy_max": None, "sell_min": None, **buy_hold})

    summary = pd.DataFrame(rows)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out, index=False)
    print(f"data: {path}")
    print(f"period: {frame.index[0].date()} -> {frame.index[-1].date()} | budget: {args.budget:.0f} | fee: {args.fee:.3%}")
    print(summary.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

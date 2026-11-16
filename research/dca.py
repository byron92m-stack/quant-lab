import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv


def simulate(df, step, condition=None, budget=10000.0, fee=0.001):
    close = df["close"].to_numpy(dtype=float)
    dates = df["date"]
    count = len(close)
    if step >= count:
        schedule = [0]
    else:
        schedule = list(range(0, count, step))
        if schedule[-1] != count - 1:
            schedule.append(count - 1)

    amount = budget / len(schedule)
    cash = budget
    units = 0.0
    values = []
    scheduled = set(schedule)
    buys = 0

    for index in range(count):
        if index in scheduled:
            take = True
            if condition is not None:
                take = bool(condition[index]) if not pd.isna(condition[index]) else False
            if take:
                spend = min(amount, cash)
                units += spend * (1.0 - fee) / close[index]
                cash -= spend
                buys += 1
        values.append(cash + units * close[index])

    final = values[-1]
    days = max((dates.iloc[-1] - dates.iloc[0]).days, 1)
    equity = np.asarray(values, dtype=float)
    peak = np.maximum.accumulate(equity)
    max_dd = float(np.min(equity / peak - 1.0))
    return {
        "final_value": final,
        "profit": final - budget,
        "roi": final / budget - 1.0,
        "cagr_simple": (final / budget) ** (365.25 / days) - 1.0 if final > 0 else -1.0,
        "max_dd": max_dd,
        "buys": buys,
        "cash_left": cash,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--budget", type=float, default=10000.0)
    parser.add_argument("--fee", type=float, default=0.001)
    parser.add_argument("--out", default="research/out/dca_summary.csv")
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    df = load_ohlcv(path)
    close = df["close"]
    sma200 = close.rolling(200).mean()

    rows = []
    for name, step, condition in (
        ("Lump sum", len(df), None),
        ("DCA weekly", 7, None),
        ("DCA monthly", 30, None),
        ("DCA monthly below SMA200", 30, (close < sma200).to_numpy()),
        ("DCA monthly above SMA200", 30, (close > sma200).to_numpy()),
    ):
        result = simulate(df, step, condition, budget=args.budget, fee=args.fee)
        rows.append({"strategy": name, **result})

    summary = pd.DataFrame(rows)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out, index=False)

    print(f"data: {path}")
    print(f"days: {len(df)} {df['date'].iloc[0].date()} -> {df['date'].iloc[-1].date()}")
    print(f"budget: {args.budget:.0f} | fee: {args.fee:.4%} per buy")
    print(summary.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print(f"-> {out}")


if __name__ == "__main__":
    main()

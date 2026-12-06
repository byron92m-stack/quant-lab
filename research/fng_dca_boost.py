import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from fng_dca import dca, load_data, lump


def simulate_boost(
    frame,
    fear_max,
    boost_extra,
    sell_fraction,
    sell_min,
    budget=10000.0,
    fee=0.001,
    step=7,
    reserve_pct=0.0,
):
    close = frame["close"].to_numpy(dtype=float)
    fng = frame["fng"].to_numpy(dtype=float)
    count = len(close)
    schedule = list(range(0, count, step))
    if schedule[-1] != count - 1:
        schedule.append(count - 1)
    reserve = budget * reserve_pct
    base = (budget - reserve) / len(schedule)
    cash = budget
    units = 0.0
    buys = 0
    boosts = 0
    sells = 0
    invested = 0.0
    proceeds = 0.0
    btc_bought = 0.0
    btc_sold = 0.0
    values = []
    in_market = 0

    for index in range(count):
        if index in schedule:
            if sell_fraction > 0 and units > 0 and fng[index] >= sell_min:
                sold = units * sell_fraction
                proceeds += sold * close[index] * (1.0 - fee)
                cash += sold * close[index] * (1.0 - fee)
                btc_sold += sold
                units -= sold
                sells += 1
            else:
                spend = base
                if fear_max is not None and fng[index] <= fear_max:
                    spend += base * boost_extra
                    boosts += 1
                spend = min(spend, max(0.0, cash - reserve))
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
    final = float(values[-1])
    days = max((frame.index[-1] - frame.index[0]).days, 1)
    return {
        "final_value": final,
        "profit": final - budget,
        "roi": final / budget - 1.0,
        "cagr": (final / budget) ** (365.25 / days) - 1.0 if final > 0 else -1.0,
        "max_dd": float(np.min(values / peak - 1.0)),
        "buys": buys,
        "boosts": boosts,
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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--fng-file", default="/freqtrade/data/external/fear_greed.csv")
    parser.add_argument("--budget", type=float, default=10000.0)
    parser.add_argument("--fee", type=float, default=0.001)
    parser.add_argument("--start", default="2018-02-01")
    parser.add_argument("--out", default="research/out/fng_dca_boost_summary.csv")
    args = parser.parse_args()

    frame, path = load_data(args.data_dir, args.pair, args.timeframe, args.fng_file)
    frame = frame[frame.index >= pd.Timestamp(args.start)].dropna(subset=["fng"])

    rows = []
    for name, fear_max, boost_extra, sell_fraction, sell_min, reserve_pct in (
        ("DCA base", None, 0.0, 0.0, 100, 0.0),
        ("DCA base + 2x fear20 reserve0", 20, 1.0, 0.0, 100, 0.0),
        ("DCA base + 3x fear20 reserve0", 20, 2.0, 0.0, 100, 0.0),
        ("DCA base + 2x fear20 reserve20", 20, 1.0, 0.0, 100, 0.20),
        ("DCA base + 2x fear20 reserve30", 20, 1.0, 0.0, 100, 0.30),
        ("DCA base reserve20", None, 0.0, 0.0, 100, 0.20),
    ):
        result = simulate_boost(
            frame,
            fear_max,
            boost_extra,
            sell_fraction,
            sell_min,
            budget=args.budget,
            fee=args.fee,
            reserve_pct=reserve_pct,
        )
        rows.append(
            {
                "strategy": name,
                "fear_max": fear_max,
                "boost_extra": boost_extra,
                "sell_fraction": sell_fraction,
                "sell_min": sell_min,
                "reserve_pct": reserve_pct,
                **result,
            }
        )

    weekly = dca(frame, budget=args.budget, fee=args.fee)
    rows.append({"strategy": "DCA weekly", "fear_max": None, "boost_extra": 0, "sell_fraction": 0, "sell_min": None, **weekly})
    buy_hold = lump(frame, budget=args.budget, fee=args.fee)
    rows.append({"strategy": "Buy & hold", "fear_max": None, "boost_extra": 0, "sell_fraction": 0, "sell_min": None, **buy_hold})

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

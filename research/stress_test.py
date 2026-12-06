import argparse
import json
from pathlib import Path

import pandas as pd

from common import find_ohlcv, load_ohlcv, log_returns, metrics
from validate_entry import build_signals, simulate


WINDOWS = [
    ("2018 bear", "2018-01-01", "2018-12-31"),
    ("2020 COVID", "2020-02-01", "2020-04-30"),
    ("2021 May crash", "2021-04-10", "2021-07-31"),
    ("2022 bear", "2022-01-01", "2022-12-31"),
    ("2025-26 crash", "2025-10-06", "2026-12-06"),
    ("Full sample", "2017-10-16", "2026-12-06"),
]


def summarize(returns, weights, start, end):
    mask = (returns.index >= pd.Timestamp(start)) & (returns.index <= pd.Timestamp(end))
    ret = returns[mask]
    weight = weights[mask]
    if len(ret) < 2:
        return None
    m = metrics(ret, weight, pd.Series(ret.index, index=ret.index))
    return {
        "days": m["days"],
        "return": float((ret.sum() * 365) if False else m["cagr"]),
        "max_dd": m["max_dd"],
        "sharpe": m["sharpe"],
        "trades": m["trades"],
        "exposure": m["exposure_avg"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--out", default="research/out/stress_test.json")
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date").sort_index()
    close = frame["close"]
    entry, exit_signal, vol = build_signals(frame)
    strategy_returns, weights = simulate(
        close, entry, exit_signal, vol, target=0.075, cost_bps=10.0
    )
    btc_returns = log_returns(close)
    btc_weights = pd.Series(1.0, index=close.index)

    rows = []
    for name, start, end in WINDOWS:
        strat = summarize(strategy_returns, weights, start, end)
        btc = summarize(btc_returns, btc_weights, start, end)
        rows.append({"window": name, "start": start, "end": end, "strategy": strat, "btc": btc})

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=2) + "\n")
    print(f"data: {path}")
    for row in rows:
        s, b = row["strategy"], row["btc"]
        print(
            f"{row['window']:<15} "
            f"strat {s['return']*100:8.1f}% DD {s['max_dd']*100:7.1f}% "
            f"btc {b['return']*100:8.1f}% DD {b['max_dd']*100:7.1f}% "
            f"trades {s['trades']:3d} exp {s['exposure']*100:5.1f}%"
        )
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

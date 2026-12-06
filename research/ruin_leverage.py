import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv
from montecarlo import sample_paths
from validate_entry import build_signals, simulate


def summarize(terminal, equity_paths, ruin_mask):
    dd = np.min(equity_paths / np.maximum.accumulate(equity_paths, axis=1) - 1.0, axis=1)
    dd = np.where(ruin_mask, -1.0, dd)
    terminal = np.where(ruin_mask, -1.0, terminal)
    return {
        "p_ruin": float(np.mean(ruin_mask)),
        "p_dd_20": float(np.mean(dd <= -0.20)),
        "p_dd_50": float(np.mean(dd <= -0.50)),
        "p_dd_80": float(np.mean(dd <= -0.80)),
        "terminal_p5": float(np.quantile(terminal, 0.05)),
        "terminal_median": float(np.quantile(terminal, 0.50)),
        "terminal_p95": float(np.quantile(terminal, 0.95)),
        "dd_median": float(np.median(dd)),
        "dd_p5": float(np.quantile(dd, 0.05)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--paths", type=int, default=5000)
    parser.add_argument("--horizons", default="90,365")
    parser.add_argument("--block", type=int, default=20)
    parser.add_argument("--seed", type=int, default=31)
    parser.add_argument("--mmr", type=float, default=0.005)
    parser.add_argument("--leverages", default="1,2,3,5,10")
    parser.add_argument("--out", default="research/out/ruin_leverage.json")
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, "1d")
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date").sort_index()
    close = frame["close"]
    btc_log = np.diff(np.log(close.to_numpy(dtype=float)))

    entry, exit_signal, vol = build_signals(frame)
    strategy_log, _ = simulate(
        close, entry, exit_signal, vol, target=0.075, cost_bps=10.0
    )
    strategy_simple = np.expm1(strategy_log.to_numpy(dtype=float))
    strategy_simple = np.clip(strategy_simple, -0.999999, None)

    leverages = [float(x) for x in args.leverages.split(",")]
    horizons = [int(x) for x in args.horizons.split(",")]
    rng = np.random.default_rng(args.seed)
    report = {
        "pair": args.pair,
        "as_of": str(frame.index[-1].date()),
        "start_price": float(close.iloc[-1]),
        "paths": args.paths,
        "block": args.block,
        "mmr": args.mmr,
        "method": "unconditional moving-block bootstrap; daily close approximation; liquidation threshold for buy&hold, margin call for VT7.5",
        "horizons": {},
    }

    for horizon in horizons:
        btc_paths = sample_paths(btc_log, args.paths, horizon, args.block, rng)
        strat_paths = sample_paths(strategy_simple, args.paths, horizon, args.block, rng)
        price = np.exp(np.cumsum(btc_paths, axis=1))
        rows = {}
        for lev in leverages:
            btc_equity = 1.0 + lev * (price - 1.0)
            btc_liq_price = 1.0 - 1.0 / lev + args.mmr
            btc_ruin = np.any(price <= btc_liq_price, axis=1)
            btc_terminal = btc_equity[:, -1] - 1.0
            btc_summary = summarize(btc_terminal, btc_equity, btc_ruin)

            strat_equity = np.cumprod(1.0 + lev * strat_paths, axis=1)
            strat_ruin = np.any(strat_equity <= args.mmr * lev, axis=1)
            strat_terminal = strat_equity[:, -1] - 1.0
            strat_summary = summarize(strat_terminal, strat_equity, strat_ruin)

            rows[str(lev)] = {
                "btc": btc_summary,
                "strategy_vt7_5": strat_summary,
            }
        report["horizons"][str(horizon)] = rows

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

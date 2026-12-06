import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv, log_returns
from validate_entry import build_signals, simulate


def sample_paths(returns, paths, horizon, block, rng):
    returns = np.asarray(returns, dtype=float)
    n = len(returns)
    block = max(1, min(block, n))
    out = np.empty((paths, horizon), dtype=float)
    for i in range(paths):
        chunks = []
        while sum(len(c) for c in chunks) < horizon:
            start = int(rng.integers(0, n - block + 1))
            chunks.append(returns[start : start + block])
        out[i] = np.concatenate(chunks)[:horizon]
    return out


def drawdowns(equity):
    peak = np.maximum.accumulate(equity, axis=1)
    return np.min(equity / peak - 1.0, axis=1)


def stats_from_returns(paths, start=1.0):
    equity = start * np.exp(np.cumsum(paths, axis=1))
    terminal = equity[:, -1] / start - 1.0
    dd = drawdowns(equity)
    return {
        "terminal_p5": float(np.quantile(terminal, 0.05)),
        "terminal_p25": float(np.quantile(terminal, 0.25)),
        "terminal_median": float(np.quantile(terminal, 0.50)),
        "terminal_p75": float(np.quantile(terminal, 0.75)),
        "terminal_p95": float(np.quantile(terminal, 0.95)),
        "max_dd_p5": float(np.quantile(dd, 0.05)),
        "max_dd_median": float(np.quantile(dd, 0.50)),
        "max_dd_p95": float(np.quantile(dd, 0.95)),
        "prob_loss": float(np.mean(terminal < 0)),
        "prob_dd_20": float(np.mean(dd <= -0.20)),
        "var95": float(np.quantile(terminal, 0.05)),
        "cvar95": float(np.mean(terminal[terminal <= np.quantile(terminal, 0.05)])),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--paths", type=int, default=5000)
    parser.add_argument("--horizon", type=int, default=90)
    parser.add_argument("--block", type=int, default=20)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--levels", default="30000,35000,40000,45000,50000,55000,60000,65000,70000,72000,80000,100000")
    parser.add_argument("--out", default="research/out/montecarlo.json")
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date").sort_index()
    close = frame["close"]
    start_price = float(close.iloc[-1])

    btc_returns = np.diff(np.log(close.to_numpy(dtype=float)))
    entry, exit_signal, vol = build_signals(frame)
    strategy_returns, _ = simulate(
        close, entry, exit_signal, vol, target=0.075, cost_bps=10.0
    )
    strategy_returns = strategy_returns.to_numpy(dtype=float)

    rng = np.random.default_rng(args.seed)
    btc_paths = sample_paths(btc_returns, args.paths, args.horizon, args.block, rng)
    strat_paths = sample_paths(strategy_returns, args.paths, args.horizon, args.block, rng)

    price_equity = start_price * np.exp(np.cumsum(btc_paths, axis=1))
    levels = [float(x) for x in args.levels.split(",")]
    touch = {}
    for level in levels:
        if level < start_price:
            touch[str(int(level))] = float(np.mean(np.min(price_equity, axis=1) <= level))
        elif level > start_price:
            touch[str(int(level))] = float(np.mean(np.max(price_equity, axis=1) >= level))
        else:
            touch[str(int(level))] = 1.0

    report = {
        "pair": args.pair,
        "as_of": str(close.index[-1].date()),
        "start_price": start_price,
        "horizon_days": args.horizon,
        "paths": args.paths,
        "block": args.block,
        "method": "moving-block bootstrap of daily log returns; BTC and VT7.5 strategy",
        "btc_price": {
            "terminal_p5": float(np.quantile(price_equity[:, -1], 0.05)),
            "terminal_p25": float(np.quantile(price_equity[:, -1], 0.25)),
            "terminal_median": float(np.quantile(price_equity[:, -1], 0.50)),
            "terminal_p75": float(np.quantile(price_equity[:, -1], 0.75)),
            "terminal_p95": float(np.quantile(price_equity[:, -1], 0.95)),
            "max_dd_p5": float(np.quantile(drawdowns(price_equity), 0.05)),
            "max_dd_median": float(np.quantile(drawdowns(price_equity), 0.50)),
            "max_dd_p95": float(np.quantile(drawdowns(price_equity), 0.95)),
            "touch": touch,
        },
        "strategy_vt7_5": stats_from_returns(strat_paths),
        "btc_buy_hold": stats_from_returns(btc_paths),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

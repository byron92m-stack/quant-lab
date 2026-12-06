import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv
from montecarlo_soft import daily_features, weights_for
from validate_entry import build_signals, simulate as simulate_strategy


def simulate_daily(data, weights, start_price, paths, horizon, block, seed, levels):
    rng = np.random.default_rng(seed)
    n = len(data)
    returns = data["ret"].to_numpy(dtype=float)
    strategy = data["strategy"].to_numpy(dtype=float)
    terminal = np.empty(paths)
    max_dd = np.empty(paths)
    min_price = np.empty(paths)
    max_price = np.empty(paths)
    strat_terminal = np.empty(paths)
    strat_dd = np.empty(paths)

    for p in range(paths):
        picked = []
        while len(picked) < horizon:
            start = int(rng.choice(n, p=weights))
            picked.extend(range(start, min(start + block, n)))
        picked = picked[:horizon]
        btc = np.exp(np.cumsum(returns[picked]))
        terminal[p] = btc[-1] - 1.0
        max_dd[p] = float(np.min(btc / np.maximum.accumulate(btc) - 1.0))
        min_price[p] = start_price * float(btc.min())
        max_price[p] = start_price * float(btc.max())
        strat = np.exp(np.cumsum(strategy[picked]))
        strat_terminal[p] = strat[-1] - 1.0
        strat_dd[p] = float(np.min(strat / np.maximum.accumulate(strat) - 1.0))

    touch = {}
    for level in levels:
        if level < start_price:
            touch[str(int(level))] = float(np.mean(min_price <= level))
        elif level > start_price:
            touch[str(int(level))] = float(np.mean(max_price >= level))
        else:
            touch[str(int(level))] = 1.0
    return {
        "terminal_median": float(np.median(terminal)),
        "max_dd_median": float(np.median(max_dd)),
        "touch": touch,
        "strategy_terminal_median": float(np.median(strat_terminal)),
        "strategy_dd_median": float(np.median(strat_dd)),
    }


def ci(values):
    return float(np.quantile(values, 0.025)), float(np.quantile(values, 0.975))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--paths-point", type=int, default=1000)
    parser.add_argument("--outer", type=int, default=200)
    parser.add_argument("--inner", type=int, default=200)
    parser.add_argument("--horizon", type=int, default=90)
    parser.add_argument("--block", type=int, default=20)
    parser.add_argument("--seed", type=int, default=23)
    parser.add_argument("--bandwidth", type=float, default=0.35)
    parser.add_argument("--levels", default="40000,50000,60000,72000,100000")
    parser.add_argument("--out", default="research/out/montecarlo_nested.json")
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, "1d")
    daily = load_ohlcv(path)
    daily["date"] = pd.to_datetime(daily["date"]).dt.tz_localize(None).dt.normalize()
    daily = daily.set_index("date").sort_index()
    features = daily_features(daily)
    entry, exit_signal, vol = build_signals(daily)
    strat_returns, _ = simulate_strategy(
        daily["close"], entry, exit_signal, vol, target=0.075, cost_bps=10.0
    )
    features["strategy"] = strat_returns
    data = features.dropna().copy()
    current = features.iloc[-1]
    start_price = float(daily["close"].iloc[-1])
    levels = [float(x) for x in args.levels.split(",")]
    rng = np.random.default_rng(args.seed)

    report = {
        "pair": args.pair,
        "as_of": str(daily.index[-1].date()),
        "start_price": start_price,
        "current_regime": current["regime"],
        "current_trend": current["trend"],
        "horizon": args.horizon,
        "outer": args.outer,
        "inner": args.inner,
        "block": args.block,
        "method": "nested bootstrap: multinomial resample of historical days, inner block bootstrap; daily paths",
        "methods": {},
    }

    for method in ("soft", "pooled", "hard"):
        weights, effective = weights_for(data, current, method, args.bandwidth)
        point = simulate_daily(
            data, weights, start_price, args.paths_point, args.horizon, args.block,
            args.seed, levels
        )
        outer_stats = {
            "terminal_median": [],
            "max_dd_median": [],
            "strategy_terminal_median": [],
            "strategy_dd_median": [],
            **{f"touch_{int(level)}": [] for level in levels},
        }
        n = len(data)
        for _ in range(args.outer):
            counts = rng.multinomial(n, weights)
            boot_weights = counts / counts.sum()
            result = simulate_daily(
                data, boot_weights, start_price, args.inner, args.horizon, args.block,
                int(rng.integers(0, 2**31 - 1)), levels
            )
            outer_stats["terminal_median"].append(result["terminal_median"])
            outer_stats["max_dd_median"].append(result["max_dd_median"])
            outer_stats["strategy_terminal_median"].append(result["strategy_terminal_median"])
            outer_stats["strategy_dd_median"].append(result["strategy_dd_median"])
            for level in levels:
                outer_stats[f"touch_{int(level)}"].append(result["touch"][str(int(level))])

        report["methods"][method] = {
            "effective_n": effective,
            "point": point,
            "ci": {key: ci(values) for key, values in outer_stats.items()},
        }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

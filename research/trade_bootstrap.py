import argparse
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd


def find_latest_result(results_dir, strategy_name):
    metas = sorted(Path(results_dir).glob("*.meta.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    for meta in metas:
        try:
            data = json.loads(meta.read_text())
        except Exception:
            continue
        if strategy_name in data:
            return meta.with_suffix("").with_suffix(".zip")
    raise FileNotFoundError(f"no backtest result for {strategy_name}")


def load_trades(result_path, strategy_name):
    result_path = Path(result_path)
    with zipfile.ZipFile(result_path) as archive:
        names = [name for name in archive.namelist() if name.endswith(".json")]
        data = json.loads(archive.read(names[0]))
    strategies = data["strategy"]
    if strategy_name in strategies:
        strategy = strategies[strategy_name]
    else:
        match = next((name for name in strategies if strategy_name in name), None)
        if match is None:
            raise KeyError(f"strategy {strategy_name} not in result")
        strategy = strategies[match]
    trades = strategy["trades"]
    frame = pd.DataFrame(trades)
    frame["close_date"] = pd.to_datetime(frame["close_date"], utc=True)
    frame = frame.sort_values("close_date")
    return frame, result_path


def path_metrics(profits, initial, ruin_fraction):
    profits = np.asarray(profits, dtype=float)
    equity = initial + np.cumsum(profits)
    peak = np.maximum.accumulate(np.concatenate([[initial], equity]))
    dd = np.min(np.concatenate([[initial], equity]) / peak - 1.0)
    losses = profits < 0
    streak = current = 0
    for loss in losses:
        current = current + 1 if loss else 0
        streak = max(streak, current)
    return {
        "final_equity": float(equity[-1]),
        "terminal_return": float(equity[-1] / initial - 1.0),
        "max_dd": float(dd),
        "max_losing_streak": int(streak),
        "ruin": bool(np.min(np.concatenate([[initial], equity])) <= initial * ruin_fraction),
    }


def summarize(paths, initial, ruin_fraction):
    finals = np.array([p["terminal_return"] for p in paths])
    dds = np.array([p["max_dd"] for p in paths])
    streaks = np.array([p["max_losing_streak"] for p in paths])
    ruins = np.array([p["ruin"] for p in paths])
    return {
        "p_ruin_50": float(np.mean(ruins)),
        "p_terminal_negative": float(np.mean(finals < 0)),
        "p_dd_20": float(np.mean(dds <= -0.20)),
        "p_dd_50": float(np.mean(dds <= -0.50)),
        "terminal_p5": float(np.quantile(finals, 0.05)),
        "terminal_median": float(np.quantile(finals, 0.50)),
        "terminal_p95": float(np.quantile(finals, 0.95)),
        "dd_p5": float(np.quantile(dds, 0.05)),
        "dd_median": float(np.quantile(dds, 0.50)),
        "streak_median": float(np.median(streaks)),
        "streak_p95": float(np.quantile(streaks, 0.95)),
        "p_streak_10": float(np.mean(streaks >= 10)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", default="user_data/backtest_results")
    parser.add_argument("--result", default=None)
    parser.add_argument("--strategy", default="SmaVolTargetStrategy")
    parser.add_argument("--paths", type=int, default=5000)
    parser.add_argument("--block", type=int, default=5)
    parser.add_argument("--seed", type=int, default=37)
    parser.add_argument("--initial", type=float, default=10000.0)
    parser.add_argument("--ruin-fraction", type=float, default=0.50)
    parser.add_argument("--out", default="research/out/trade_bootstrap.json")
    args = parser.parse_args()

    result_path = Path(args.result) if args.result else find_latest_result(args.results_dir, args.strategy)
    trades, result_path = load_trades(result_path, args.strategy)
    profits = trades["profit_abs"].to_numpy(dtype=float)
    n = len(profits)
    rng = np.random.default_rng(args.seed)

    historical = path_metrics(profits, args.initial, args.ruin_fraction)
    bootstrap_paths = []
    block_paths = []
    shuffle_paths = []
    for _ in range(args.paths):
        idx = rng.integers(0, n, size=n)
        bootstrap_paths.append(path_metrics(profits[idx], args.initial, args.ruin_fraction))

        blocks = []
        while sum(len(b) for b in blocks) < n:
            start = int(rng.integers(0, n))
            blocks.append(np.arange(start, min(start + args.block, n)))
        block_idx = np.concatenate(blocks)[:n]
        block_paths.append(path_metrics(profits[block_idx], args.initial, args.ruin_fraction))

        shuffle_paths.append(path_metrics(profits[rng.permutation(n)], args.initial, args.ruin_fraction))

    report = {
        "result": str(result_path),
        "strategy": args.strategy,
        "trades": n,
        "initial": args.initial,
        "ruin_fraction": args.ruin_fraction,
        "total_profit_abs": float(profits.sum()),
        "historical": historical,
        "bootstrap": summarize(bootstrap_paths, args.initial, args.ruin_fraction),
        "block_bootstrap": summarize(block_paths, args.initial, args.ruin_fraction),
        "shuffle": summarize(shuffle_paths, args.initial, args.ruin_fraction),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

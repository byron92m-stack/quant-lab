"""Selection-bias check for the 20/50/30 trio.

The audit's main criticism: 20/50/30 was the argmax of a 231-portfolio grid at the
DD <= -30% boundary, so its Sharpe is inflated by selection. This script reports:

- the OOS rank of 20/50/30 among the 231 candidates;
- a CSCV / PBO estimate (probability of backtest overfitting) for the grid;
- the in-sample best and how it did out of sample.
"""

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

from btc_pairs import simulate
from quantlab.config import TRAIN_END, research_window
from quantlab.portfolio.backtest import load_prices, metrics
from quantlab.portfolio.target import TARGET_WEIGHTS

ASSETS = ["BTCUSDT", "GLD", "SPY"]


def grid(step=0.05):
    n = int(round(1 / step))
    for i in range(n + 1):
        for j in range(n + 1 - i):
            k = n - i - j
            yield {"BTCUSDT": i / n, "GLD": j / n, "SPY": k / n}


def sharpe_columns(frame):
    return frame.mean() / frame.std(ddof=1) * np.sqrt(252)


def cscv_pbo(returns, splits=8):
    n = returns.shape[1]
    blocks = np.array_split(np.arange(len(returns)), splits)
    logits = []
    for combo in itertools.combinations(range(splits), splits // 2):
        is_idx = np.concatenate([blocks[i] for i in combo])
        oos_idx = np.concatenate([blocks[i] for i in range(splits) if i not in combo])
        is_sharpe = sharpe_columns(returns.iloc[is_idx])
        oos_sharpe = sharpe_columns(returns.iloc[oos_idx])
        best = is_sharpe.idxmax()
        rank = oos_sharpe.rank().loc[best]
        omega = rank / (n + 1)
        logits.append(np.log(omega / (1 - omega)))
    logits = np.array(logits)
    return float(np.mean(logits <= 0)), len(logits)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="research/out/pbo_trio.json")
    parser.add_argument("--cost-bps", type=float, default=10.0)
    args = parser.parse_args()

    prices = research_window(load_prices(args.prices, ASSETS))
    combos = list(grid())
    returns = {}
    weights = {}
    for combo in combos:
        name = "/".join(f"{combo[a]:.2f}" for a in ASSETS)
        returns[name] = simulate(prices, combo, args.cost_bps)
        weights[name] = combo
    frame = pd.DataFrame(returns)

    holdout = frame[frame.index > pd.Timestamp(TRAIN_END)]
    train = frame[frame.index <= pd.Timestamp(TRAIN_END)]

    # Find the exact target row by weights.
    selected_name = next(
        name
        for name, combo in weights.items()
        if all(abs(combo[a] - w) < 1e-9 for a, w in TARGET_WEIGHTS.items())
    )

    holdout_sharpe = sharpe_columns(holdout).sort_values(ascending=False)
    selected_rank = int(holdout_sharpe.index.get_loc(selected_name) + 1)
    is_best = sharpe_columns(train).idxmax()

    report = {
        "n": len(combos),
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "selected": selected_name,
        "selected_full": metrics(frame[selected_name]),
        "selected_holdout": metrics(holdout[selected_name]),
        "selected_holdout_rank": selected_rank,
        "is_best": is_best,
        "is_best_holdout": metrics(holdout[is_best]),
        "is_best_holdout_rank": int(holdout_sharpe.index.get_loc(is_best) + 1),
        "pbo": {},
    }
    for splits in (6, 8, 10):
        pbo, n_splits = cscv_pbo(train, splits)
        report["pbo"][str(splits)] = {"pbo": pbo, "splits": splits, "combinations": n_splits}

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")

    def line(label, m):
        return f"{label:<22} {m['cagr']*100:6.1f}% {m['sharpe']:5.2f} {m['max_dd']*100:7.1f}%"

    print(f"grid: {len(combos)} portfolios | {report['start']} -> {report['end']}")
    print("selected:", selected_name)
    print(line("full", report["selected_full"]))
    print(line("holdout", report["selected_holdout"]))
    print(f"holdout Sharpe rank: {selected_rank}/{len(combos)}")
    print(f"train-best: {is_best} | holdout rank {report['is_best_holdout_rank']}/{len(combos)}")
    print(line("train-best holdout", report["is_best_holdout"]))
    for splits, item in report["pbo"].items():
        print(f"PBO (CSCV S={splits}, {item['combinations']} splits): {item['pbo']:.2f}")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

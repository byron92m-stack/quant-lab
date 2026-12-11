import argparse
import itertools
import json
from pathlib import Path

import pandas as pd

from quantlab.portfolio.backtest import load_prices, metrics
from quantlab.config import RESEARCH_START, TRAIN_END, research_window

ASSETS = ["BTCUSDT", "GLD", "TLT", "SHY", "SPY"]


def compositions(total, parts):
    if parts == 1:
        yield (total,)
        return
    for i in range(total + 1):
        for rest in compositions(total - i, parts - 1):
            yield (i, *rest)


def simulate(prices, weights, cost_bps=10.0):
    returns = prices.pct_change().dropna()
    dates = returns.index
    price_dates = prices.index
    positions = price_dates.get_indexer(dates)
    if (positions <= 0).any():
        raise ValueError("returns must align to prices after the first close")
    start_dates = price_dates[positions - 1]
    first_of_month = {}
    for day in price_dates:
        first_of_month.setdefault(day.to_period("M"), day)
    target = pd.Series(weights, index=prices.columns).fillna(0.0)
    current = pd.Series(0.0, index=prices.columns)
    out = []
    for date, start_date in zip(dates, start_dates):
        if first_of_month[start_date.to_period("M")] == start_date:
            turnover = float((target - current).abs().sum())
            current = target.copy()
        else:
            turnover = 0.0
        gross = float((current * returns.loc[date]).sum())
        net = gross - turnover * cost_bps / 1e4
        out.append(net)
        if gross > -1:
            current = current * (1 + returns.loc[date]) / (1 + gross)
    return pd.Series(out, index=dates)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="/freqtrade/data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="/freqtrade/research/out/btc_pairs.json")
    parser.add_argument("--step", type=int, default=20)
    parser.add_argument("--cost-bps", type=float, default=10.0)
    args = parser.parse_args()

    prices = research_window(load_prices(args.prices, ASSETS))
    rows = []
    for size in (2, 3, 4):
        for assets in itertools.combinations(ASSETS, size):
            if "BTCUSDT" not in assets:
                continue
            for parts in compositions(args.step, size):
                weights = {asset: 0.0 for asset in ASSETS}
                for asset, part in zip(assets, parts):
                    weights[asset] = part / args.step
                if abs(sum(weights.values()) - 1.0) > 1e-9:
                    continue
                ret = simulate(prices, weights, args.cost_bps)
                train = ret[ret.index <= pd.Timestamp(TRAIN_END)]
                holdout = ret[ret.index > pd.Timestamp(TRAIN_END)]
                rows.append(
                    {
                        "assets": "+".join(assets),
                        "weights": {k: round(v, 2) for k, v in weights.items() if v > 0},
                        "full": metrics(ret),
                        "train": metrics(train),
                        "holdout": metrics(holdout),
                    }
                )

    report = {
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "step": 1 / args.step,
        "cost_bps": args.cost_bps,
        "rows": rows,
        "correlation": {
            a: {b: float(prices.pct_change().corr().loc[a, b]) for b in ASSETS}
            for a in ASSETS
        },
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")

    def show(label, key, reverse=True, n=8):
        print(f"\n{label}")
        for row in sorted(rows, key=lambda r: r["full"][key], reverse=reverse)[:n]:
            f, h = row["full"], row["holdout"]
            print(
                f"{row['assets']:<24} {row['weights']} "
                f"CAGR {f['cagr']*100:6.1f}% Sharpe {f['sharpe']:5.2f} "
                f"DD {f['max_dd']*100:6.1f}% | holdout Sharpe {h['sharpe']:5.2f} "
                f"DD {h['max_dd']*100:6.1f}%"
            )

    show("Top Sharpe full", "sharpe")
    show("Top Calmar full", "calmar")
    show("Min DD with CAGR >=10%", "max_dd", reverse=False)
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

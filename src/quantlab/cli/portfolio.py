import argparse
import json
from pathlib import Path

import pandas as pd

from quantlab.portfolio.backtest import load_prices, metrics, run

ROOT = Path("/freqtrade")
ASSETS = ["BTCUSDT", "GLD", "SHY"]
TRAIN_END = pd.Timestamp("2024-12-31")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default=str(ROOT / "data/processed/prices_daily.parquet"))
    parser.add_argument("--out", default=str(ROOT / "research/out/portfolio_backtest.json"))
    parser.add_argument("--cost-bps", type=float, default=10.0)
    args = parser.parse_args()

    prices = load_prices(args.prices, ASSETS)
    results = []
    for method, name in (
        ("btc", "100% BTC"),
        ("equal", "Equal weight"),
        ("btc_gld_cash", "BTC 50 / GLD 25 / SHY 25"),
        ("inv_vol", "Inverse vol"),
    ):
        result = run(prices, method, cost_bps=args.cost_bps)
        train = result.returns[result.returns.index <= TRAIN_END]
        holdout = result.returns[result.returns.index > TRAIN_END]
        results.append(
            {
                "name": name,
                "method": method,
                "full": metrics(result.returns, name, result.weights),
                "train": metrics(train, name),
                "holdout": metrics(holdout, name),
                "correlation": {
                    asset: {
                        other: float(prices.pct_change().corr().loc[asset, other])
                        for other in ASSETS
                    }
                    for asset in ASSETS
                },
            }
        )

    report = {
        "assets": ASSETS,
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "cost_bps": args.cost_bps,
        "results": results,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"prices: {prices.index.min().date()} -> {prices.index.max().date()} | rows {len(prices)}")
    print("name                    full CAGR  full vol  full Sharpe  full DD  holdout Sharpe  holdout DD")
    for item in results:
        full, hold = item["full"], item["holdout"]
        print(
            f"{item['name']:<22} {full['cagr']*100:8.1f}% {full['vol']*100:8.1f}% "
            f"{full['sharpe']:9.2f} {full['max_dd']*100:8.1f}% {hold['sharpe']:12.2f} "
            f"{hold['max_dd']*100:9.1f}%"
        )
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

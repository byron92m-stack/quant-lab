import argparse
import json
from pathlib import Path

import pandas as pd

from quantlab.config import RESEARCH_START, TRAIN_END, research_window
from quantlab.portfolio.backtest import load_macro, load_prices, macro_risk_off, metrics, run

ROOT = Path("/freqtrade")
ASSETS = ["BTCUSDT", "GLD", "SHY", "SPY", "TLT", "AAPL"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default=str(ROOT / "data/processed/prices_daily.parquet"))
    parser.add_argument("--macro", default=str(ROOT / "data/processed/macro_daily.parquet"))
    parser.add_argument("--out", default=str(ROOT / "research/out/portfolio_backtest.json"))
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--start", default=RESEARCH_START, help="first date of the research window")
    args = parser.parse_args()

    prices = research_window(load_prices(args.prices, ASSETS), args.start)
    if prices.empty:
        raise SystemExit(
            f"no prices from {args.start}; run `make ingest-data` first "
            f"(or pass a --start covered by {args.prices})"
        )
    macro = load_macro(args.macro)
    macro = macro[macro.index >= pd.Timestamp(args.start)]
    risk = macro_risk_off(macro)
    specs = [
        ("btc", "100% BTC", 0.0, False),
        ("60_40", "60/40 SPY-TLT", 0.0, False),
        ("equal", "Equal weight", 0.0, False),
        ("risk_budget", "Risk budget", 0.0, False),
        ("risk_budget", "Risk budget + AAPL 5%", 0.05, False),
        ("risk_budget", "Risk budget + AAPL 10%", 0.10, False),
        ("risk_budget", "Risk budget + macro + AAPL 5%", 0.05, True),
        ("risk_budget", "Risk budget + macro", 0.0, True),
    ]
    results = []
    for method, name, sat, use_macro in specs:
        result = run(
            prices,
            method,
            macro_risk=risk if use_macro else None,
            cost_bps=args.cost_bps,
            sat_weight=sat,
        )
        train = result.returns[result.returns.index <= pd.Timestamp(TRAIN_END)]
        holdout = result.returns[result.returns.index > pd.Timestamp(TRAIN_END)]
        results.append(
            {
                "name": name,
                "method": method,
                "satellite_weight": sat,
                "macro": use_macro,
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
        "risk_off_days": int(risk.sum()),
        "results": results,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"prices: {prices.index.min().date()} -> {prices.index.max().date()} | rows {len(prices)} | risk_off_days {int(risk.sum())}")
    print("name                              full CAGR  vol   Sharpe  DD     holdout Sharpe  holdout DD")
    for item in results:
        full, hold = item["full"], item["holdout"]
        print(
            f"{item['name']:<33} {full['cagr']*100:8.1f}% {full['vol']*100:5.1f}% "
            f"{full['sharpe']:6.2f} {full['max_dd']*100:6.1f}% {hold['sharpe']:13.2f} "
            f"{hold['max_dd']*100:10.1f}%"
        )
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

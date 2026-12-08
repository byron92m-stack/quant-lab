import json
from pathlib import Path

import pandas as pd

from quantlab.portfolio.backtest import load_prices, metrics
from quantlab.config import RESEARCH_START, TRAIN_END, research_window
from btc_pairs import simulate

ASSETS = ["BTCUSDT", "GLD", "TLT", "SHY", "SPY"]
PAIRS = ["GLD", "TLT", "SHY", "SPY"]
WEIGHTS = [round(i / 10, 1) for i in range(11)]


def main():
    prices = research_window(load_prices("data/processed/prices_daily.parquet", ASSETS))
    corr = prices.pct_change().corr()
    rets = prices.pct_change()
    rolling = {
        window: {
            asset: float(rets["BTCUSDT"].rolling(window).corr(rets[asset]).mean())
            for asset in PAIRS
        }
        for window in (60, 252)
    }
    rows = []
    for asset in PAIRS:
        for btc_weight in WEIGHTS:
            weights = {name: 0.0 for name in ASSETS}
            weights["BTCUSDT"] = btc_weight
            weights[asset] = 1.0 - btc_weight
            ret = simulate(prices, weights, 10.0)
            full = metrics(ret)
            hold = metrics(ret[ret.index > pd.Timestamp(TRAIN_END)])
            rows.append(
                {
                    "pair": f"BTC+{asset}",
                    "btc": btc_weight,
                    "asset": 1 - btc_weight,
                    "cagr": full["cagr"],
                    "vol": full["vol"],
                    "sharpe": full["sharpe"],
                    "max_dd": full["max_dd"],
                    "calmar": full["calmar"],
                    "holdout_sharpe": hold["sharpe"],
                    "holdout_dd": hold["max_dd"],
                }
            )
    out = Path("research/out/btc_pairs_report.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "correlation": {
            "full": {a: {b: float(corr.loc[a, b]) for b in ASSETS} for a in ASSETS},
            "rolling_60_mean_btc": rolling[60],
            "rolling_252_mean_btc": rolling[252],
        },
        "rows": rows,
    }
    out.write_text(json.dumps(report, indent=2) + "\n")
    for pair in sorted(set(row["pair"] for row in rows)):
        print(f"\n{pair}")
        print("BTC  CAGR   vol  Sharpe  DD     Calmar holdSharpe holdDD")
        for row in [r for r in rows if r["pair"] == pair]:
            print(
                f"{row['btc']:.2f} {row['cagr']*100:6.1f}% {row['vol']*100:5.1f}% "
                f"{row['sharpe']:6.2f} {row['max_dd']*100:6.1f}% {row['calmar']:6.2f} "
                f"{row['holdout_sharpe']:9.2f} {row['holdout_dd']*100:7.1f}%"
            )
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

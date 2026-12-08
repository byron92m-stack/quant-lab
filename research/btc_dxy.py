import argparse
import io
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from quantlab.portfolio.backtest import load_prices, metrics
from quantlab.config import RESEARCH_START, TRAIN_END, research_window
from btc_pairs import simulate
from dca_monthly import fetch_yahoo

ASSETS = ["BTCUSDT", "GLD", "SPY", "TLT", "SHY"]
WEIGHTS = [round(i / 10, 1) for i in range(11)]


def fetch_cpi(start, end):
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode()
    df = pd.read_csv(io.StringIO(raw))
    df.columns = ["date", "cpi"]
    df["date"] = pd.to_datetime(df["date"])
    df["cpi"] = pd.to_numeric(df["cpi"], errors="coerce")
    df = df.dropna().set_index("date").sort_index()
    return df["cpi"].loc[start:end]


def real_cagr(series, cpi):
    frame = pd.concat([series.rename("p"), cpi.rename("c")], axis=1).dropna()
    if len(frame) < 2:
        return None
    s = frame["p"]
    c = frame["c"]
    idx = frame.index
    days = (idx[-1] - idx[0]).days
    nominal = (s.iloc[-1] / s.iloc[0]) ** (365.25 / days) - 1
    real = ((s.iloc[-1] / c.iloc[-1]) / (s.iloc[0] / c.iloc[0])) ** (365.25 / days) - 1
    return float(nominal), float(real)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", default="data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="research/out/btc_dxy.json")
    parser.add_argument("--cost-bps", type=float, default=10.0)
    args = parser.parse_args()

    prices = research_window(load_prices(args.prices, ASSETS))
    uup = fetch_yahoo("UUP", "2017-06-01", "2026-12-08")
    prices = prices.join(uup.rename("UUP"), how="inner").dropna()
    cpi = fetch_cpi(str(prices.index.min().date()), str(prices.index.max().date()))
    cpi = cpi.reindex(prices.index, method="ffill").bfill()

    stats = {}
    for asset in prices.columns:
        r = prices[asset].pct_change().dropna()
        stat = metrics(r, asset)
        nm = real_cagr(prices[asset], cpi)
        stats[asset] = {
            "cagr": stat["cagr"],
            "vol": stat["vol"],
            "sharpe": stat["sharpe"],
            "max_dd": stat["max_dd"],
            "cagr_nominal": nm[0] if nm else None,
            "cagr_real": nm[1] if nm else None,
        }

    corr = prices.pct_change().corr()
    rows = []
    for btc_weight in WEIGHTS:
        weights = {a: 0.0 for a in prices.columns}
        weights["BTCUSDT"] = btc_weight
        weights["UUP"] = 1 - btc_weight
        ret = simulate(prices, weights, args.cost_bps)
        full = metrics(ret)
        hold = metrics(ret[ret.index > pd.Timestamp(TRAIN_END)])
        rows.append(
            {
                "btc": btc_weight,
                "uup": 1 - btc_weight,
                "cagr": full["cagr"],
                "vol": full["vol"],
                "sharpe": full["sharpe"],
                "max_dd": full["max_dd"],
                "calmar": full["calmar"],
                "holdout_sharpe": hold["sharpe"],
                "holdout_dd": hold["max_dd"],
            }
        )

    report = {
        "start": str(prices.index.min().date()),
        "end": str(prices.index.max().date()),
        "stats": stats,
        "corr_btc": {a: float(corr.loc["BTCUSDT", a]) for a in prices.columns},
        "pair_btc_uup": rows,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")

    print("\nAsset    CAGR   real CAGR   vol   Sharpe    DD")
    for a, s in stats.items():
        print(
            f"{a:<8} {s['cagr']*100:6.1f}% {s['cagr_real']*100:9.1f}% "
            f"{s['vol']*100:5.1f}% {s['sharpe']:6.2f} {s['max_dd']*100:6.1f}%"
        )
    print("\nCorrelation with BTC:", {a: round(v, 3) for a, v in report["corr_btc"].items()})
    print("\nBTC+UUP")
    print("BTC  CAGR   vol  Sharpe  DD     Calmar holdSharpe holdDD")
    for r in rows:
        print(
            f"{r['btc']:.1f} {r['cagr']*100:6.1f}% {r['vol']*100:5.1f}% "
            f"{r['sharpe']:6.2f} {r['max_dd']*100:6.1f}% {r['calmar']:6.2f} "
            f"{r['holdout_sharpe']:9.2f} {r['holdout_dd']*100:7.1f}%"
        )
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

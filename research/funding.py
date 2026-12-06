import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def load_funding(path):
    df = pd.read_csv(path)
    df["time"] = pd.to_datetime(df["fundingTime"], unit="ms", utc=True)
    df = df.drop_duplicates("time").set_index("time").sort_index()
    df["rate"] = df["fundingRate"].astype(float)
    return df


def load_basis(spot_path, perp_path, funding):
    spot = pd.read_csv(spot_path)
    perp = pd.read_csv(perp_path)
    spot["close_time"] = pd.to_datetime(spot["open_time"], unit="ms", utc=True) + pd.Timedelta(hours=8)
    perp["close_time"] = pd.to_datetime(perp["open_time"], unit="ms", utc=True) + pd.Timedelta(hours=8)
    spot = spot.set_index("close_time")["close"]
    perp = perp.set_index("close_time")["close"]
    frame = pd.DataFrame({"spot": spot, "perp": perp}).dropna()
    frame["basis"] = frame["perp"] / frame["spot"] - 1
    frame["funding"] = funding["rate"].reindex(frame.index).ffill()
    now = pd.Timestamp.now(tz="UTC")
    return frame[frame.index <= now]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--funding", default="data/external/funding_btcusdt.csv")
    parser.add_argument("--spot", default="data/external/spot_8h_btcusdt.csv")
    parser.add_argument("--perp", default="data/external/perp_8h_btcusdt.csv")
    parser.add_argument("--out", default="research/out/funding.json")
    args = parser.parse_args()

    funding = load_funding(args.funding)
    rate = funding["rate"]
    basis = load_basis(args.spot, args.perp, funding)

    yearly = []
    for year, group in funding.groupby(funding.index.year):
        yearly.append(
            {
                "year": int(year),
                "n": int(len(group)),
                "sum_pct": float(group["rate"].sum() * 100),
                "annualized_pct": float(group["rate"].mean() * 3 * 365 * 100),
                "positive_pct": float((group["rate"] > 0).mean() * 100),
                "median_bp": float(group["rate"].median() * 1e4),
            }
        )

    rolling_30d = rate.rolling(90).sum() * 365 / 30
    rolling_90d = rate.rolling(270).sum() * 365 / 90
    equity = 1 + rate.cumsum()
    peak = equity.cummax()
    drawdown = equity / peak - 1
    annualized = float(rate.mean() * 3 * 365)
    capital_3x = 1 + 1 / 3

    report = {
        "coverage": {
            "start": str(funding.index.min()),
            "end": str(funding.index.max()),
            "n": int(len(funding)),
        },
        "funding": {
            "mean_bp": float(rate.mean() * 1e4),
            "median_bp": float(rate.median() * 1e4),
            "annualized_mean_pct": annualized * 100,
            "annualized_median_pct": float(rate.median() * 3 * 365 * 100),
            "positive_pct": float((rate > 0).mean() * 100),
            "negative_pct": float((rate < 0).mean() * 100),
            "cumulative_pct": float((equity.iloc[-1] - 1) * 100),
            "funding_only_max_dd_pct": float(drawdown.min() * 100),
            "last_30d_annualized_pct": float(rolling_30d.iloc[-1] * 100),
            "last_90d_annualized_pct": float(rolling_90d.iloc[-1] * 100),
            "rolling_30d_min_pct": float(rolling_30d.min() * 100),
            "rolling_30d_median_pct": float(rolling_30d.median() * 100),
            "rolling_30d_max_pct": float(rolling_30d.max() * 100),
            "capital_3x_annualized_pct": annualized / capital_3x * 100,
        },
        "basis": {
            "n": int(len(basis)),
            "mean_bp": float(basis["basis"].mean() * 1e4),
            "median_bp": float(basis["basis"].median() * 1e4),
            "p5_bp": float(basis["basis"].quantile(0.05) * 1e4),
            "p95_bp": float(basis["basis"].quantile(0.95) * 1e4),
            "positive_pct": float((basis["basis"] > 0).mean() * 100),
            "last_bp": float(basis["basis"].iloc[-1] * 1e4),
            "corr_funding": float(basis[["basis", "funding"]].corr().iloc[0, 1]),
        },
        "yearly": yearly,
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

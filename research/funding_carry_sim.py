import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


def load_prices(path):
    frame = pd.read_csv(path)
    frame["date"] = pd.to_datetime(frame["open_time"], unit="ms", utc=True) + pd.Timedelta(hours=8)
    return frame.set_index("date")["close"].astype(float)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--funding", default="data/external/funding_btcusdt.csv")
    parser.add_argument("--spot", default="data/external/spot_8h_btcusdt.csv")
    parser.add_argument("--perp", default="data/external/perp_8h_btcusdt.csv")
    parser.add_argument("--leverage", type=float, default=3.0)
    parser.add_argument("--fee-spot", type=float, default=0.001)
    parser.add_argument("--fee-perp", type=float, default=0.0005)
    parser.add_argument("--out", default="research/out/funding_carry_sim.json")
    args = parser.parse_args()

    funding = pd.read_csv(args.funding)
    funding["date"] = pd.to_datetime(funding["fundingTime"], unit="ms", utc=True).dt.floor("8h")
    funding = funding.drop_duplicates("date").set_index("date")["fundingRate"].astype(float)
    spot = load_prices(args.spot)
    perp = load_prices(args.perp)
    frame = pd.DataFrame({"spot": spot, "perp": perp}).dropna()
    frame["basis"] = frame["perp"] / frame["spot"] - 1
    frame["funding"] = funding.reindex(frame.index).ffill()
    frame = frame.dropna()
    now = pd.Timestamp.now(tz="UTC")
    frame = frame[frame.index <= now]

    capital = 1.0 + 1.0 / args.leverage
    fees = args.fee_spot * 2 + args.fee_perp * 2
    funding_cum = frame["funding"].cumsum()
    basis_change = frame["basis"] - frame["basis"].iloc[0]
    equity = capital + funding_cum - basis_change
    equity_net = equity - fees
    returns = equity_net.pct_change().dropna()
    peak = equity_net.cummax()
    drawdown = equity_net / peak - 1
    days = max((frame.index[-1] - frame.index[0]).days, 1)
    annualized = (equity_net.iloc[-1] / equity_net.iloc[0]) ** (365.25 / days) - 1
    sharpe = returns.mean() / returns.std() * math.sqrt(3 * 365) if returns.std() > 0 else 0.0
    report = {
        "start": str(frame.index[0]),
        "end": str(frame.index[-1]),
        "periods_8h": int(len(frame)),
        "leverage": args.leverage,
        "capital_spot_plus_margin": capital,
        "fees": fees,
        "funding_cum": float(funding_cum.iloc[-1]),
        "basis_start": float(frame["basis"].iloc[0]),
        "basis_end": float(frame["basis"].iloc[-1]),
        "basis_change": float(basis_change.iloc[-1]),
        "equity_start": float(equity_net.iloc[0]),
        "equity_end": float(equity_net.iloc[-1]),
        "return_on_capital": float(equity_net.iloc[-1] / equity_net.iloc[0] - 1),
        "annualized": float(annualized),
        "max_dd": float(drawdown.min()),
        "sharpe_8h_ann": float(sharpe),
        "funding_positive_pct": float((frame["funding"] > 0).mean()),
        "current_30d_ann": float(frame["funding"].tail(90).sum() * 365 / 30),
        "current_90d_ann": float(frame["funding"].tail(270).sum() * 365 / 90),
        "funding_only_equity": float(capital + funding_cum.iloc[-1] - fees),
        "basis_effect": float(-basis_change.iloc[-1]),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

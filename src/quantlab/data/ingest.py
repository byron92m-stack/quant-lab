import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd

from quantlab.data.providers.binance import fetch_klines
from quantlab.data.providers.fred import fetch_series
from quantlab.data.providers.yahoo import fetch_chart
from quantlab.data.store import write_manifest

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed"

CRYPTO = ["BTCUSDT", "ETHUSDT"]
ETFS = ["GLD", "SPY", "TLT", "SHY", "AAPL"]
MACRO = ["DFII10", "BAMLH0A0HYM2", "DTWEXBGS", "WALCL"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=["all", "binance", "yahoo", "fred"], default="all")
    parser.add_argument("--start", default="2018-01-01")
    parser.add_argument("--end", default=datetime.now().date().isoformat())
    args = parser.parse_args()

    RAW.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    prices = []
    macro = []

    if args.source in ("all", "binance"):
        for asset in CRYPTO:
            frame = fetch_klines(asset, "1d", start=args.start, end=args.end)
            path = RAW / "binance" / f"{asset}_1d.parquet"
            path.parent.mkdir(parents=True, exist_ok=True)
            frame.to_parquet(path, index=False)
            write_manifest(ROOT, "binance", asset, path, frame, f"https://api.binance.com/api/v3/klines?symbol={asset}")
            prices.append(frame.assign(asset=asset, source="binance", adj_close=frame["close"]))
            print(f"binance {asset}: {len(frame)} rows")

    if args.source in ("all", "yahoo"):
        for asset in ETFS:
            frame = fetch_chart(asset, start=args.start, end=args.end)
            path = RAW / "yahoo" / f"{asset}_1d.parquet"
            path.parent.mkdir(parents=True, exist_ok=True)
            frame.to_parquet(path, index=False)
            write_manifest(ROOT, "yahoo", asset, path, frame, f"https://query1.finance.yahoo.com/v8/finance/chart/{asset}")
            prices.append(frame.assign(asset=asset, source="yahoo"))
            print(f"yahoo {asset}: {len(frame)} rows")

    if args.source in ("all", "fred"):
        for series in MACRO:
            frame = fetch_series(series)
            path = RAW / "fred" / f"{series}.parquet"
            path.parent.mkdir(parents=True, exist_ok=True)
            frame.to_parquet(path, index=False)
            write_manifest(ROOT, "fred", series, path, frame, f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}")
            macro.append(frame)
            print(f"fred {series}: {len(frame)} rows")

    if prices:
        panel = pd.concat(prices, ignore_index=True)
        panel = panel[panel["date"] >= pd.Timestamp(args.start)]
        panel.sort_values(["date", "asset"]).to_parquet(PROCESSED / "prices_daily.parquet", index=False)
        print(f"prices_daily: {len(panel)} rows")
    if macro:
        panel = pd.concat(macro, ignore_index=True)
        panel.to_parquet(PROCESSED / "macro_daily.parquet", index=False)
        print(f"macro_daily: {len(panel)} rows")


if __name__ == "__main__":
    main()

import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd

from quantlab.config import RESEARCH_START
from quantlab.data.providers.binance import KLINE_URL, fetch_klines
from quantlab.data.providers.fred import fetch_series
from quantlab.data.providers.yahoo import fetch_chart
from quantlab.data.store import verify_manifests, write_manifest

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed"

CRYPTO = ["BTCUSDT", "ETHUSDT"]
ETFS = ["GLD", "SPY", "TLT", "SHY", "AAPL"]
MACRO = [
    "DFII10",
    "BAMLH0A0HYM2",
    "DTWEXBGS",
    "WALCL",
    "CPIAUCSL",
    "CPILFESL",
    "DFF",
    "DGS2",
    "DGS10",
    "T10YIE",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--source",
        default="all",
        help="all, binance, yahoo, fred, or comma-separated sources (e.g. binance,yahoo)",
    )
    parser.add_argument("--start", default="2018-01-01")
    parser.add_argument("--end", default=datetime.now().date().isoformat())
    parser.add_argument("--verify", action="store_true", help="verify manifests and exit")
    args = parser.parse_args()

    known_sources = {"binance", "yahoo", "fred"}
    if args.source == "all":
        sources = set(known_sources)
    else:
        sources = {part.strip() for part in args.source.split(",") if part.strip()}
        unknown = sources - known_sources
        if not sources or unknown:
            parser.error(
                f"unknown source(s): {', '.join(sorted(unknown)) or '(none)'}; "
                "use all, binance, yahoo, fred, or a comma-separated list"
            )

    if args.verify:
        results = verify_manifests(ROOT)
        bad = [item for item in results if not item["ok"]]
        print(f"manifests: {len(results) - len(bad)}/{len(results)} verified")
        for item in bad:
            print(f"  FAIL {item['manifest']}: {item['reason']} ({item['path']})")
        raise SystemExit(1 if bad else 0)

    RAW.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    prices = []
    macro = []

    if "binance" in sources:
        for asset in CRYPTO:
            frame = fetch_klines(asset, "1d", start=args.start, end=args.end)
            path = RAW / "binance" / f"{asset}_1d.parquet"
            path.parent.mkdir(parents=True, exist_ok=True)
            frame.to_parquet(path, index=False)
            write_manifest(ROOT, "binance", asset, path, frame, f"{KLINE_URL}?symbol={asset}")
            prices.append(frame.assign(asset=asset, source="binance", adj_close=frame["close"]))
            print(f"binance {asset}: {len(frame)} rows")

    if "yahoo" in sources:
        for asset in ETFS:
            frame = fetch_chart(asset, start=args.start, end=args.end)
            path = RAW / "yahoo" / f"{asset}_1d.parquet"
            path.parent.mkdir(parents=True, exist_ok=True)
            frame.to_parquet(path, index=False)
            write_manifest(ROOT, "yahoo", asset, path, frame, f"https://query1.finance.yahoo.com/v8/finance/chart/{asset}")
            prices.append(frame.assign(asset=asset, source="yahoo"))
            print(f"yahoo {asset}: {len(frame)} rows")

    if "fred" in sources:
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

    threshold = pd.Timestamp(RESEARCH_START) + pd.Timedelta(days=7)
    for frame in prices:
        start = frame["date"].min()
        if start > threshold:
            print(f"WARN price {frame['asset'].iloc[0]} starts {start.date()} after {RESEARCH_START}")
    for frame in macro:
        start = frame["date"].min()
        if start > threshold:
            print(f"WARN macro {frame['series'].iloc[0]} starts {start.date()} after {RESEARCH_START}")

    results = verify_manifests(ROOT)
    if results:
        bad = [item for item in results if not item["ok"]]
        print(f"manifests: {len(results) - len(bad)}/{len(results)} verified")
        for item in bad:
            print(f"  FAIL {item['manifest']}: {item['reason']} ({item['path']})")
        if bad:
            raise SystemExit(1)
    else:
        print("manifests: none written")


if __name__ == "__main__":
    main()

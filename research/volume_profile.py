import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv


def build_profile(frame, bins=100, value_area=0.70):
    low = float(frame["low"].min())
    high = float(frame["high"].max())
    if not np.isfinite(low) or not np.isfinite(high) or high <= low:
        raise ValueError("invalid price range")

    edges = np.linspace(low, high, bins + 1)
    centers = (edges[:-1] + edges[1:]) / 2
    volume = np.zeros(bins, dtype=float)

    lows = frame["low"].to_numpy(dtype=float)
    highs = frame["high"].to_numpy(dtype=float)
    vols = frame["volume"].to_numpy(dtype=float)

    for bar_low, bar_high, bar_vol in zip(lows, highs, vols):
        if not np.isfinite(bar_low) or not np.isfinite(bar_high) or not np.isfinite(bar_vol):
            continue
        left = int(np.clip(np.searchsorted(edges, bar_low, side="right") - 1, 0, bins - 1))
        right = int(np.clip(np.searchsorted(edges, bar_high, side="right") - 1, 0, bins - 1))
        if right < left:
            left, right = right, left
        count = right - left + 1
        volume[left : right + 1] += bar_vol / count

    total = float(volume.sum())
    if total <= 0:
        raise ValueError("no volume")

    poc_index = int(np.argmax(volume))
    included = {poc_index}
    target = total * value_area
    running = float(volume[poc_index])
    left = right = poc_index
    while running < target and (left > 0 or right < bins - 1):
        left_volume = volume[left - 1] if left > 0 else -1.0
        right_volume = volume[right + 1] if right < bins - 1 else -1.0
        if left_volume >= right_volume:
            left -= 1
            running += float(volume[left])
            included.add(left)
        else:
            right += 1
            running += float(volume[right])
            included.add(right)

    rows = []
    for index in range(bins):
        rows.append(
            {
                "bin": index,
                "price_low": float(edges[index]),
                "price_high": float(edges[index + 1]),
                "price_mid": float(centers[index]),
                "volume": float(volume[index]),
                "pct": float(volume[index] / total),
                "in_value_area": index in included,
            }
        )

    ranked = np.argsort(volume)[::-1]
    hvn = [
        {
            "price_mid": float(centers[index]),
            "volume": float(volume[index]),
            "pct": float(volume[index] / total),
        }
        for index in ranked[:5]
        if volume[index] > 0
    ]
    positive = [index for index in range(bins) if volume[index] > 0]
    lvn = [
        {
            "price_mid": float(centers[index]),
            "volume": float(volume[index]),
            "pct": float(volume[index] / total),
        }
        for index in sorted(positive, key=lambda i: volume[i])[:5]
    ]

    return {
        "bins": bins,
        "low": low,
        "high": high,
        "total_volume": total,
        "poc": float(centers[poc_index]),
        "val": float(edges[left]),
        "vah": float(edges[right + 1]),
        "value_area_pct": float(running / total),
        "rows": rows,
        "hvn": hvn,
        "lvn": lvn,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", choices=["1h", "5m"], default="1h")
    parser.add_argument("--window-days", type=int, default=30)
    parser.add_argument("--end", default=None)
    parser.add_argument("--bins", type=int, default=100)
    parser.add_argument("--value-area", type=float, default=0.70)
    parser.add_argument("--out-dir", default="research/out")
    parser.add_argument("--tag", default=None)
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"], utc=True)
    frame = frame.sort_values("date")

    end = pd.Timestamp(args.end, tz="UTC") if args.end else frame["date"].max()
    start = end - pd.Timedelta(days=args.window_days)
    window = frame[(frame["date"] > start) & (frame["date"] <= end)].copy()
    if window.empty:
        raise SystemExit("empty window")

    profile = build_profile(window, bins=args.bins, value_area=args.value_area)
    last_price = float(window["close"].iloc[-1])
    position = (
        "above_vah"
        if last_price > profile["vah"]
        else "below_val"
        if last_price < profile["val"]
        else "inside_value_area"
    )
    report = {
        "pair": args.pair,
        "timeframe": args.timeframe,
        "start": str(window["date"].iloc[0]),
        "end": str(window["date"].iloc[-1]),
        "window_days": args.window_days,
        "bars": int(len(window)),
        "last_price": last_price,
        "position": position,
        "poc": profile["poc"],
        "val": profile["val"],
        "vah": profile["vah"],
        "value_area_pct": profile["value_area_pct"],
        "hvn": profile["hvn"],
        "lvn": profile["lvn"],
        "method": (
            "OHLCV approximation: each bar's volume is distributed uniformly "
            "between its low and high; not true tick volume-at-price."
        ),
    }

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tag = args.tag or f"{args.pair.lower()}_{args.timeframe}_{args.window_days}d"
    json_path = out_dir / f"volume_profile_{tag}.json"
    csv_path = out_dir / f"volume_profile_{tag}.csv"
    json_path.write_text(json.dumps(report, indent=2) + "\n")
    pd.DataFrame(profile["rows"]).to_csv(csv_path, index=False)

    print(json.dumps(report, indent=2))
    print(f"\n-> {json_path}")
    print(f"-> {csv_path}")


if __name__ == "__main__":
    main()

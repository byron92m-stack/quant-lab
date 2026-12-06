import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import talib.abstract as ta

from common import find_ohlcv, load_ohlcv

ZONES = [
    ("15-16k", 15_000, 16_000),
    ("19-20k", 19_000, 20_000),
    ("21-22k", 21_000, 22_000),
    ("26.5-27k", 26_500, 27_000),
    ("28-29k", 28_000, 29_000),
    ("29-30k", 29_000, 30_000),
    ("32.5-33k", 32_500, 33_000),
    ("34-34.5k", 34_000, 34_500),
    ("35.5-36k", 35_500, 36_000),
    ("36.5-37.5k", 36_500, 37_500),
    ("38-39k", 38_000, 39_000),
    ("39-40k", 39_000, 40_000),
    ("40-42k", 40_000, 42_000),
    ("42-45k", 42_000, 45_000),
    ("45-47k", 45_000, 47_200),
    ("47-50k", 47_200, 50_000),
    ("50-53k", 50_000, 53_000),
    ("53-56k", 53_000, 56_000),
    ("56-59k", 56_000, 59_000),
    ("59-62k", 59_000, 62_000),
    ("62-65k", 62_000, 65_000),
    ("65-68k", 65_000, 68_000),
    ("68-72k", 68_000, 72_000),
    ("72-75k", 72_000, 75_000),
    ("75-80k", 75_000, 80_000),
    ("80-85k", 80_000, 85_000),
    ("85-90k", 85_000, 90_000),
    ("90-95k", 90_000, 95_000),
    ("95-100k", 95_000, 100_000),
]


def profile_share(csv_path, low, high):
    frame = pd.read_csv(csv_path)
    overlap = frame[(frame["price_high"] >= low) & (frame["price_low"] <= high)]
    return float(overlap["pct"].sum()), len(overlap)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--atr-period", type=int, default=14)
    parser.add_argument("--swing-window", type=int, default=41)
    parser.add_argument("--profile-3y", default="research/out/volume_profile_3y.csv")
    parser.add_argument("--profile-5y", default="research/out/volume_profile_5y.csv")
    parser.add_argument("--out", default="research/out/support_confluence.csv")
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date").sort_index()
    frame["atr"] = ta.ATR(frame, timeperiod=args.atr_period)
    current = float(frame["close"].iloc[-1])
    atr = float(frame["atr"].iloc[-1])

    swing_lows = frame["low"].rolling(args.swing_window, center=True, min_periods=10).min()
    swing_highs = frame["high"].rolling(args.swing_window, center=True, min_periods=10).max()
    lows = frame[frame["low"] == swing_lows]
    highs = frame[frame["high"] == swing_highs]

    rows = []
    for name, low, high in ZONES:
        mid = (low + high) / 2
        if low <= current <= high:
            kind = "pivot"
        elif mid < current:
            kind = "support"
        else:
            kind = "resistance"
        in_lows = lows[(lows["low"] >= low) & (lows["low"] <= high)]
        in_highs = highs[(highs["high"] >= low) & (highs["high"] <= high)]
        if kind == "support":
            swings = in_lows
        elif kind == "resistance":
            swings = in_highs
        else:
            swings = pd.concat([in_lows, in_highs]).sort_index()
        profile_path = args.profile_3y if mid >= 35_000 else args.profile_5y
        share, bins = profile_share(profile_path, low, high)
        nearest_round = round(mid / 1000) * 1000
        round_dist = abs(mid - nearest_round) / mid
        atr_dist = abs(current - mid) / atr if atr > 0 else np.nan
        zone_atr = (high - low) / atr if atr > 0 else np.nan
        score = 0
        score += 1 if share >= 0.01 else 0
        score += 1 if len(swings) > 0 else 0
        score += 1 if round_dist <= 0.005 else 0
        score += 1 if atr_dist <= 4 else 0
        rows.append(
            {
                "zone": name,
                "type": kind,
                "low": low,
                "high": high,
                "mid": mid,
                "distance_pct": (mid / current - 1) * 100,
                "atr_distance": atr_dist,
                "zone_width_atr": zone_atr,
                "swings": len(swings),
                "last_swing": str(swings.index[-1].date()) if len(swings) else "",
                "volume_share_pct": share * 100,
                "profile_bins": bins,
                "volume_window": "3y" if profile_path.endswith("3y.csv") else "5y",
                "round_level": nearest_round,
                "confluence": score,
            }
        )

    result = pd.DataFrame(rows).sort_values("mid", ascending=False)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(out, index=False)
    print(f"price {current:.2f} | ATR14 {atr:.2f} | swing window {args.swing_window}d")
    print(result.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

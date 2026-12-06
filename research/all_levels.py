import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import talib.abstract as ta

from common import find_ohlcv, load_ohlcv
from support_confluence import profile_share


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--atr-period", type=int, default=14)
    parser.add_argument("--swing-window", type=int, default=41)
    parser.add_argument("--step", type=float, default=5_000)
    parser.add_argument("--out", default="research/out/all_levels.csv")
    args = parser.parse_args()

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date").sort_index()
    frame["atr"] = ta.ATR(frame, timeperiod=args.atr_period)
    current = float(frame["close"].iloc[-1])
    atr = float(frame["atr"].iloc[-1])
    maximum = float(frame["high"].max())

    swing_low = frame["low"].rolling(args.swing_window, center=True, min_periods=10).min()
    swing_high = frame["high"].rolling(args.swing_window, center=True, min_periods=10).max()
    lows = frame[frame["low"] == swing_low]
    highs = frame[frame["high"] == swing_high]

    edges = list(np.arange(0, maximum, args.step)) + [maximum]
    rows = []
    for low, high in zip(edges, edges[1:]):
        if high <= low:
            continue
        mid = (low + high) / 2
        name = f"{low/1000:g}-{high/1000:g}k" if high < 100_000 else f"{low/1000:g}-{high/1000:g}k"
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

        if mid < 15_000:
            profile = "research/out/volume_profile_all.csv"
            window = "all"
        elif mid < 35_000:
            profile = "research/out/volume_profile_5y.csv"
            window = "5y"
        else:
            profile = "research/out/volume_profile_3y.csv"
            window = "3y"
        share, bins = profile_share(profile, low, high)
        nearest_round = round(mid / 1000) * 1000
        round_dist = abs(mid - nearest_round) / mid
        atr_dist = abs(current - mid) / atr if atr > 0 else np.nan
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
                "zone_width_atr": (high - low) / atr if atr > 0 else np.nan,
                "swings": len(swings),
                "last_swing": str(swings.index[-1].date()) if len(swings) else "",
                "volume_share_pct": share * 100,
                "profile_bins": bins,
                "volume_window": window,
                "round_level": nearest_round,
                "confluence": score,
            }
        )

    result = pd.DataFrame(rows).sort_values("mid", ascending=False)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(out, index=False)
    print(f"price {current:.2f} | ATR14 {atr:.2f} | max {maximum:.2f}")
    print(result.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

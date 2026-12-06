import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd
import talib.abstract as ta

from common import find_ohlcv, load_ohlcv


def wilson(wins, n, z=1.96):
    if n <= 0:
        return 0.0, 0.0
    p = wins / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return max(0.0, center - half), min(1.0, center + half)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--levels", default="research/out/all_levels.csv")
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--atr-period", type=int, default=14)
    parser.add_argument("--horizon", type=int, default=60)
    parser.add_argument("--stop-atr", type=float, default=0.5)
    parser.add_argument("--target-r", type=float, default=2.0)
    parser.add_argument("--cooldown", type=int, default=60)
    parser.add_argument("--cost-r", type=float, default=0.05)
    parser.add_argument("--out", default="research/out/level_probabilities.csv")
    args = parser.parse_args()

    levels = pd.read_csv(args.levels)
    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date").sort_index()
    frame["atr"] = ta.ATR(frame, timeperiod=args.atr_period)

    rows = []
    for _, level in levels.iterrows():
        low, high = float(level["low"]), float(level["high"])
        wins = losses = unresolved = 0
        last_entry = None
        for i in range(1, len(frame) - 1):
            today = frame.iloc[i]
            previous = frame.iloc[i - 1]
            atr = float(today["atr"])
            if not np.isfinite(atr) or atr <= 0:
                continue
            if not (previous["low"] > high and today["low"] <= high):
                continue
            start_date = frame.index[i]
            if last_entry is not None and (start_date - last_entry).days < args.cooldown:
                continue
            entry = min(float(today["open"]), high)
            stop = low - args.stop_atr * atr
            if entry <= stop:
                continue
            target = entry + args.target_r * (entry - stop)
            outcome = "unresolved"
            for j in range(i + 1, min(i + 1 + args.horizon, len(frame))):
                bar = frame.iloc[j]
                if bar["low"] <= stop:
                    outcome = "loss"
                    break
                if bar["high"] >= target:
                    outcome = "win"
                    break
            if outcome == "win":
                wins += 1
            elif outcome == "loss":
                losses += 1
            else:
                unresolved += 1
            last_entry = start_date

        resolved = wins + losses
        p = wins / resolved if resolved else np.nan
        wl, wh = wilson(wins, resolved)
        expected = p * args.target_r - (1 - p) * 1.0 - args.cost_r if resolved else np.nan
        rows.append(
            {
                "zone": level["zone"],
                "type": level["type"],
                "low": low,
                "high": high,
                "mid": level["mid"],
                "confluence": level["confluence"],
                "trades": resolved,
                "wins": wins,
                "losses": losses,
                "unresolved": unresolved,
                "p_win": p,
                "ci_low": wl,
                "ci_high": wh,
                "expected_r": expected,
            }
        )

    result = pd.DataFrame(rows).sort_values("mid", ascending=False)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(out, index=False)
    print(result.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

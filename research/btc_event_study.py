"""Descriptive event study: what happened after BTC sell-offs and low sweeps.

Fixed, ex-ante definitions (no threshold search):

- ``drop_15``: daily close-to-close return <= -15%.
- ``sweep_20``: the low breaks the prior 20-day low but the close reclaims it.
- ``breakdown_20``: the close breaks the prior 20-day low (control group).

Forward returns are measured at 1, 3, 5, 10 and 20 trading days. The output is
descriptive: sample sizes are small, windows overlap, and no significance test is
claimed. The point is to separate "buy the dip" folklore from what the sample did.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from quantlab.config import OOS_START, RESEARCH_START, TRAIN_END

DROP_THRESHOLD = -0.15
LOOKBACK = 20
HORIZONS = (1, 3, 5, 10, 20)


def load_btc(path: str, start: str = RESEARCH_START) -> pd.DataFrame:
    frame = pd.read_parquet(path)
    btc = frame[frame["asset"] == "BTCUSDT"].copy()
    if btc.empty:
        raise SystemExit("BTCUSDT not found in the price file")
    btc["date"] = pd.to_datetime(btc["date"]).dt.tz_localize(None).dt.normalize()
    btc = btc.drop_duplicates("date").sort_values("date").set_index("date")
    btc = btc[btc.index >= pd.Timestamp(start)]
    return btc[["open", "high", "low", "close", "volume"]]


def add_events(
    frame: pd.DataFrame,
    drop_threshold: float = DROP_THRESHOLD,
    lookback: int = LOOKBACK,
) -> pd.DataFrame:
    out = frame.copy()
    out["ret"] = out["close"].pct_change()
    prior_low = out["low"].rolling(lookback).min().shift(1)
    out["prior_low"] = prior_low
    out["drop_15"] = out["ret"] <= drop_threshold
    out["sweep_20"] = (out["low"] < prior_low) & (out["close"] > prior_low)
    out["breakdown_20"] = out["close"] < prior_low
    return out


def _summary(values: pd.Series, baseline: pd.Series) -> dict:
    values = values.dropna()
    baseline = baseline.dropna()
    if values.empty:
        return {"n": 0}
    result = {
        "n": int(values.size),
        "mean": float(values.mean()),
        "median": float(values.median()),
        "std": float(values.std()) if values.size > 1 else None,
        "hit_rate": float((values > 0).mean()),
        "p10": float(values.quantile(0.10)),
        "p90": float(values.quantile(0.90)),
        "min": float(values.min()),
        "max": float(values.max()),
    }
    if not baseline.empty:
        result.update(
            {
                "baseline_n": int(baseline.size),
                "baseline_mean": float(baseline.mean()),
                "baseline_median": float(baseline.median()),
                "baseline_hit_rate": float((baseline > 0).mean()),
                "excess_mean": float(values.mean() - baseline.mean()),
                "excess_median": float(values.median() - baseline.median()),
            }
        )
    return result


def _block(
    frame: pd.DataFrame,
    mask: pd.Series,
    horizons: tuple[int, ...],
    start: pd.Timestamp | None = None,
    end: pd.Timestamp | None = None,
) -> dict:
    scoped = frame
    scoped_mask = mask
    if start is not None:
        scoped = scoped[scoped.index >= start]
        scoped_mask = mask[mask.index >= start]
    if end is not None:
        scoped = scoped[scoped.index <= end]
        scoped_mask = mask[mask.index <= end]

    horizons_out = {}
    for horizon in horizons:
        forward = scoped["close"].shift(-horizon) / scoped["close"] - 1.0
        horizons_out[str(horizon)] = _summary(forward[scoped_mask], forward)

    return {
        "n": int(scoped_mask.sum()),
        "dates": [d.strftime("%Y-%m-%d") for d in scoped.index[scoped_mask]],
        "horizons": horizons_out,
    }


def study(frame: pd.DataFrame) -> dict:
    events = {
        "drop_15": frame["drop_15"],
        "sweep_20": frame["sweep_20"],
        "breakdown_20": frame["breakdown_20"],
    }
    train_end = pd.Timestamp(TRAIN_END)
    oos_start = pd.Timestamp(OOS_START)
    result = {
        "definitions": {
            "drop_15": f"close-to-close return <= {DROP_THRESHOLD:.0%}",
            "sweep_20": "low < prior 20-day low and close > prior 20-day low",
            "breakdown_20": "close < prior 20-day low",
            "horizons_days": list(HORIZONS),
        },
        "start": str(frame.index.min().date()),
        "end": str(frame.index.max().date()),
        "events": {},
    }
    for name, mask in events.items():
        result["events"][name] = {
            "full": _block(frame, mask, HORIZONS),
            "train": _block(frame, mask, HORIZONS, end=train_end),
            "holdout": _block(frame, mask, HORIZONS, start=oos_start),
        }
    return result


def print_table(report: dict) -> None:
    print(f"BTC event study: {report['start']} -> {report['end']}")
    for name, block in report["events"].items():
        full = block["full"]
        print(f"\n{name}: n={full['n']}")
        print("| Horizon | n | mean | median | hit | baseline mean | excess |")
        print("|---:|---:|---:|---:|---:|---:|---:|")
        for horizon, stats in full["horizons"].items():
            if stats.get("n", 0) == 0:
                print(f"| {horizon}d | 0 | - | - | - | - | - |")
                continue
            print(
                f"| {horizon}d | {stats['n']} | {stats['mean']:.4f} | "
                f"{stats['median']:.4f} | {stats['hit_rate']:.2%} | "
                f"{stats.get('baseline_mean', float('nan')):.4f} | "
                f"{stats.get('excess_mean', float('nan')):+.4f} |"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prices", default="data/processed/prices_daily.parquet")
    parser.add_argument("--out", default="research/out/btc_event_study.json")
    parser.add_argument("--start", default=RESEARCH_START)
    args = parser.parse_args()

    frame = add_events(load_btc(args.prices, args.start))
    report = study(frame)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2))
    print_table(report)
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()

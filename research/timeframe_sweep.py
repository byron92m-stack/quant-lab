import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv
from validate_entry import simulate


BARS_PER_DAY = {"1d": 1, "4h": 6, "1h": 24}
START = pd.Timestamp("2018-03-05")
TRAIN_END = pd.Timestamp("2024-12-31")
HOLDOUT_START = pd.Timestamp("2025-01-01")


def metrics_bars(returns, weights, bars_per_day):
    dates = returns.index
    returns = np.asarray(returns, dtype=float)
    weights = np.asarray(weights, dtype=float)
    n = len(returns)
    if n < 2:
        return None
    mean = float(np.mean(returns))
    sd = float(np.std(returns, ddof=1))
    sharpe = mean / sd * math.sqrt(365 * bars_per_day) if sd > 0 else 0.0
    equity = np.exp(np.cumsum(returns))
    peak = np.maximum.accumulate(equity)
    max_dd = float(np.min(equity / peak - 1.0))
    days = max((dates[-1] - dates[0]).days, 1)
    cagr = float(equity[-1] ** (365.25 / days) - 1.0)
    trades = int(np.sum((weights[1:] > 0) & (weights[:-1] <= 0)))
    return {
        "days": days,
        "cagr": cagr,
        "sharpe": sharpe,
        "max_dd": max_dd,
        "trades": trades,
        "exposure": float(np.mean(weights > 0)),
    }


def run_timeframe(timeframe):
    bars_per_day = BARS_PER_DAY[timeframe]
    path = find_ohlcv("user_data/data/binance", "BTC_USDT", timeframe)
    frame = load_ohlcv(path)
    frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None)
    frame = frame.set_index("date").sort_index()
    close = frame["close"]
    log_ret = np.log(close).diff()
    sma = close.rolling(50 * bars_per_day).mean()
    vol = log_ret.rolling(30 * bars_per_day).std() * math.sqrt(365 * bars_per_day)
    entry = (close > sma).shift(1).fillna(False)
    exit_signal = (close < sma).shift(1).fillna(False)
    vol = vol.shift(1)
    returns, weights = simulate(
        close, entry, exit_signal, vol, target=0.075, cost_bps=10.0
    )
    keep = returns.index >= START
    returns = returns[keep]
    weights = weights[keep]
    train_mask = returns.index <= TRAIN_END
    holdout_mask = returns.index >= HOLDOUT_START
    train = metrics_bars(returns[train_mask], weights[train_mask], bars_per_day)
    holdout = metrics_bars(returns[holdout_mask], weights[holdout_mask], bars_per_day)
    return {
        "timeframe": timeframe,
        "bars": len(returns),
        "bars_per_day": bars_per_day,
        "sma_days": 50,
        "vol_days": 30,
        "train": train,
        "holdout": holdout,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="research/out/timeframe_sweep.json")
    args = parser.parse_args()
    rows = [run_timeframe(tf) for tf in ("1d", "4h", "1h")]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=2) + "\n")
    for row in rows:
        t, h = row["train"], row["holdout"]
        print(
            f"{row['timeframe']:>2} bars {row['bars']:7d} | "
            f"train Sharpe {t['sharpe']:5.2f} DD {t['max_dd']*100:7.1f}% "
            f"trades {t['trades']:5d} | holdout Sharpe {h['sharpe']:5.2f} "
            f"DD {h['max_dd']*100:7.1f}% trades {h['trades']:5d}"
        )
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()

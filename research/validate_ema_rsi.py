import argparse
import math
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv, log_returns, metrics, rsi
from validate import cscv_pbo, deflated_sharpe, sharpe_pd, walk_forward
from validate_entry import date_series, simulate

ANN = math.sqrt(365)
ND = NormalDist()
START = pd.Timestamp("2018-03-05")
TRAIN_END = pd.Timestamp("2024-12-31")
HOLDOUT_START = pd.Timestamp("2025-01-01")
TRIALS = 39

CONFIGS = [
    ("SMA50_VT7.5", "control", "sma50", None, None, None, None),
    ("EMA20_50_RSI50", "ema_rsi", "ema20>ema50", 20, 50, 50, 50),
    ("EMA50_200_RSI50", "ema_rsi", "ema50>ema200", 50, 200, 50, 50),
    ("EMA20_50_RSI55", "ema_rsi", "ema20>ema50", 20, 50, 55, 50),
    ("EMA20_50_RSI45", "ema_rsi", "ema20>ema50", 20, 50, 45, 45),
]


def build_control(frame):
    close = frame["close"]
    sma = close.rolling(50).mean()
    entry = (close > sma).shift(1).fillna(False)
    exit_signal = (close < sma).shift(1).fillna(False)
    vol = (log_returns(close).rolling(30).std() * ANN).shift(1)
    return entry, exit_signal, vol


def build_ema_rsi(frame, fast, slow, rsi_entry, rsi_exit):
    close = frame["close"]
    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    direction = ema_fast > ema_slow
    momentum = rsi(close, 14)
    entry = (direction & (momentum > rsi_entry)).shift(1).fillna(False)
    exit_signal = ((~direction) | (momentum < rsi_exit)).shift(1).fillna(False)
    vol = (log_returns(close).rolling(30).std() * ANN).shift(1)
    return entry, exit_signal, vol


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--splits", type=int, default=8)
    parser.add_argument("--out-dir", default="research/out")
    parser.add_argument("--train-end", default=str(TRAIN_END.date()))
    parser.add_argument("--holdout-start", default=str(HOLDOUT_START.date()))
    args = parser.parse_args()
    if args.splits % 2:
        parser.error("--splits must be even")

    train_end = pd.Timestamp(args.train_end)
    holdout_start = pd.Timestamp(args.holdout_start)
    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    frame = load_ohlcv(path)
    frame["date_only"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    frame = frame.set_index("date_only").sort_index()

    close = frame["close"]
    rows = []
    train_returns = []
    names = []
    train_dates = None

    for name, family, parameter, fast, slow, rsi_entry, rsi_exit in CONFIGS:
        if family == "control":
            entry, exit_signal, vol = build_control(frame)
        else:
            entry, exit_signal, vol = build_ema_rsi(
                frame, fast, slow, rsi_entry, rsi_exit
            )

        returns, weights = simulate(
            close, entry, exit_signal, vol, target=0.075, cost_bps=args.cost_bps
        )
        keep = returns.index >= START
        returns = returns[keep]
        weights = weights[keep]
        train_mask = returns.index <= train_end
        holdout_mask = returns.index >= holdout_start

        train_ret = returns[train_mask]
        holdout_ret = returns[holdout_mask]
        train_metrics = metrics(train_ret, weights[train_mask], date_series(train_ret))
        holdout_metrics = metrics(holdout_ret, weights[holdout_mask], date_series(holdout_ret))
        train_returns.append(train_ret)
        names.append(name)
        if train_dates is None:
            train_dates = date_series(train_ret)

        rows.append(
            {
                "strategy": name,
                "family": family,
                "param": parameter,
                "train_sharpe": train_metrics["sharpe"],
                "train_ann_log": float(np.mean(train_ret.to_numpy(dtype=float)) * 365),
                "train_max_dd": train_metrics["max_dd"],
                "train_trades": train_metrics["trades"],
                "holdout_sharpe": holdout_metrics["sharpe"],
                "holdout_ann_log": float(np.mean(holdout_ret.to_numpy(dtype=float)) * 365),
                "holdout_max_dd": holdout_metrics["max_dd"],
                "holdout_trades": holdout_metrics["trades"],
                "holdout_cagr": holdout_metrics["cagr"],
            }
        )

    matrix = np.vstack([series.to_numpy(dtype=float) for series in train_returns])
    sharpe_variance = float(np.var([sharpe_pd(row) for row in matrix], ddof=1))
    pbo, combinations_count = cscv_pbo(matrix, args.splits)
    hurdle = ND.inv_cdf(1 - 0.05 / (2 * TRIALS))

    summary_rows = []
    for index, row in enumerate(rows):
        train_ret = train_returns[index]
        dsr, _, _ = deflated_sharpe(
            train_ret.to_numpy(dtype=float), sharpe_variance, TRIALS
        )
        sd = float(np.std(train_ret.to_numpy(dtype=float), ddof=1))
        t_stat = (
            float(np.mean(train_ret.to_numpy(dtype=float)) / (sd / math.sqrt(len(train_ret))))
            if sd > 0
            else 0.0
        )
        verdict = (
            "ok"
            if dsr >= 0.95 and t_stat > hurdle
            else ("weak" if dsr >= 0.5 else "reject")
        )
        summary_rows.append(
            {
                **row,
                "train_t": t_stat,
                "t_hurdle": hurdle,
                "train_dsr": dsr,
                "pbo": pbo,
                "verdict": verdict,
            }
        )

    summary = pd.DataFrame(summary_rows)
    train_walk = pd.DataFrame(walk_forward(matrix, names, train_dates, args.folds))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out_dir / "validation_ema_rsi_summary.csv", index=False)
    train_walk.to_csv(out_dir / "validation_ema_rsi_walkforward.csv", index=False)

    print(f"data: {path}")
    print(f"coverage: {frame.index.min().date()} -> {frame.index.max().date()}")
    print(f"metrics from: {START.date()} | train <= {train_end.date()} | holdout >= {holdout_start.date()}")
    print(f"configs: {len(CONFIGS)} | trials for DSR: {TRIALS} | cost: {args.cost_bps} bps/side")
    print(f"PBO family: {pbo:.3f} ({combinations_count} combos) | t-hurdle: {hurdle:.2f}")
    print(summary.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print()
    print(train_walk.to_string(index=False, float_format=lambda value: f"{value:.3f}"))

    eligible = summary[summary["verdict"] == "ok"]
    if eligible.empty:
        print("\nNo config passed the train gates. Holdout is not used for selection.")
    else:
        selected = eligible.sort_values("train_dsr", ascending=False).iloc[0]
        print(
            f"\nSelected on train only: {selected['strategy']} "
            f"(train DSR {selected['train_dsr']:.3f}, train t {selected['train_t']:.2f})"
        )
        print(
            f"Holdout: Sharpe {selected['holdout_sharpe']:.3f}, "
            f"ann_log {selected['holdout_ann_log']:.3f}, "
            f"max_dd {selected['holdout_max_dd']:.3f}, "
            f"trades {selected['holdout_trades']}"
        )
    print(f"\n-> {out_dir / 'validation_ema_rsi_summary.csv'}")
    print(f"-> {out_dir / 'validation_ema_rsi_walkforward.csv'}")


if __name__ == "__main__":
    main()

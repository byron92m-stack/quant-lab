import argparse
import math
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

from common import find_ohlcv, load_ohlcv, log_returns, metrics
from onchain import load_onchain_features
from validate import (
    cscv_pbo,
    deflated_sharpe,
    sharpe_ann,
    sharpe_pd,
    walk_forward,
)

ANN = math.sqrt(365)
ND = NormalDist()
TRAIN_END = pd.Timestamp("2024-12-31")
HOLDOUT_START = pd.Timestamp("2025-01-01")
CONFIGS = [
    ("SMA50_VT10", "baseline", "none", None, 0.10),
    ("SMA50_VT10_CDD_FILTER", "filter", "cdd_z30<2", "cdd_z30", 0.10),
    ("SMA50_VT10_FEES_FILTER", "filter", "fees_z30<2", "fees_z30", 0.10),
    ("SMA50_VT10_CDD_SIZE", "size", "cdd_z30", "cdd_z30", 0.10),
    ("SMA50_VT10_HASH_FILTER", "filter", "hashrate_z30>-1", "hashrate_z30", 0.10),
]

VOL_CONFIGS = [
    ("SMA50_VT10", "voltarget", "10%", None, 0.10),
    ("SMA50_VT7.5", "voltarget", "7.5%", None, 0.075),
    ("SMA50_VT5", "voltarget", "5%", None, 0.05),
]


def build_signals(frame):
    close = frame["close"]
    sma = close.rolling(50).mean()
    entry = (close > sma).shift(1).fillna(False)
    exit_signal = (close < sma).shift(1).fillna(False)
    vol = (log_returns(close).rolling(30).std() * ANN).shift(1)
    return entry, exit_signal, vol


def simulate(close, entry, exit_signal, vol, size_factor=None, target=0.10, cost_bps=10):
    prices = close.to_numpy(dtype=float)
    entries = entry.to_numpy(dtype=bool)
    exits = exit_signal.to_numpy(dtype=bool)
    vols = vol.to_numpy(dtype=float)
    factors = size_factor.to_numpy(dtype=float) if size_factor is not None else None
    fee = cost_bps / 1e4

    cash = 1.0
    units = 0.0
    holding = False
    equity = np.empty(len(prices), dtype=float)
    weights = np.zeros(len(prices), dtype=float)

    for index, price in enumerate(prices):
        if holding:
            equity[index] = cash + units * price
            weights[index] = (units * price) / equity[index] if equity[index] > 0 else 0.0
        else:
            equity[index] = cash
            weights[index] = 0.0

        if holding and exits[index]:
            cash += units * price * (1 - fee)
            units = 0.0
            holding = False
            weights[index] = 0.0
            equity[index] = cash
        elif not holding and entries[index]:
            value = vols[index]
            weight = min(1.0, target / value) if np.isfinite(value) and value > 0 else 1.0
            if factors is not None:
                factor = factors[index]
                if np.isfinite(factor):
                    weight *= max(0.0, min(1.0, factor))
            weight = max(0.0, min(1.0, weight))
            stake = cash * weight
            if stake > 0 and price > 0:
                units = stake / price
                cash -= stake
                cash -= stake * fee
                holding = True
                equity[index] = cash + units * price
                weights[index] = (units * price) / equity[index] if equity[index] > 0 else 0.0

    equity_series = pd.Series(equity, index=close.index)
    returns = np.log(equity_series / equity_series.shift(1)).fillna(0.0)
    weight_series = pd.Series(weights, index=close.index)
    return returns, weight_series


def date_series(returns):
    return pd.Series(returns.index, index=returns.index)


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
    parser.add_argument("--family", choices=["onchain", "voltarget"], default="onchain")
    args = parser.parse_args()

    configs = CONFIGS if args.family == "onchain" else VOL_CONFIGS
    trials = 27 if args.family == "onchain" else 30
    prefix = "validation_entry" if args.family == "onchain" else "validation_entry_vol"

    train_end = pd.Timestamp(args.train_end)
    holdout_start = pd.Timestamp(args.holdout_start)
    if args.splits % 2:
        parser.error("--splits must be even")

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    frame = load_ohlcv(path)
    frame["date_only"] = pd.to_datetime(frame["date"]).dt.tz_localize(None).dt.normalize()
    features = load_onchain_features()
    last_feature_date = features.index.max()
    frame = frame[frame["date_only"] <= last_feature_date].copy()
    frame = frame.merge(
        features.reset_index().rename(columns={"date": "date_only"}),
        on="date_only",
        how="left",
    )
    frame = frame.set_index("date_only").sort_index()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    features.to_csv(out_dir / "onchain_features.csv")

    entry, exit_signal, vol = build_signals(frame)
    close = frame["close"]

    rows = []
    train_returns = []
    names = []
    train_dates = None

    for name, family_name, parameter, feature, target in configs:
        entry_config = entry.copy()
        size_factor = None

        if family_name == "filter":
            if feature == "hashrate_z30":
                entry_config &= frame[feature] > -1.0
            else:
                entry_config &= frame[feature] < 2.0
        elif family_name == "size":
            size_factor = (1.0 - 0.2 * frame["cdd_z30"]).clip(lower=0.5, upper=1.0)
            size_factor = size_factor.fillna(1.0)

        returns, weights = simulate(
            close,
            entry_config,
            exit_signal,
            vol,
            size_factor=size_factor,
            target=target,
            cost_bps=args.cost_bps,
        )

        train_mask = returns.index <= train_end
        holdout_mask = returns.index >= holdout_start
        train_ret = returns[train_mask]
        holdout_ret = returns[holdout_mask]
        train_weight = weights[train_mask]
        holdout_weight = weights[holdout_mask]

        train_metrics = metrics(train_ret, train_weight, date_series(train_ret))
        holdout_metrics = metrics(holdout_ret, holdout_weight, date_series(holdout_ret))
        train_returns.append(train_ret)
        names.append(name)
        if train_dates is None:
            train_dates = date_series(train_ret)

        rows.append(
            {
                "strategy": name,
                "family": family_name,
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
    hurdle = ND.inv_cdf(1 - 0.05 / (2 * trials))

    summary_rows = []
    for index, row in enumerate(rows):
        train_ret = train_returns[index]
        dsr, _, _ = deflated_sharpe(train_ret.to_numpy(dtype=float), sharpe_variance, trials)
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
        summary_rows.append({**row, "train_t": t_stat, "t_hurdle": hurdle, "train_dsr": dsr, "pbo": pbo, "verdict": verdict})

    summary = pd.DataFrame(summary_rows)
    train_walk = pd.DataFrame(walk_forward(matrix, names, train_dates, args.folds))

    summary.to_csv(out_dir / f"{prefix}_summary.csv", index=False)
    train_walk.to_csv(out_dir / f"{prefix}_walkforward.csv", index=False)

    print(f"data: {path}")
    print(f"coverage: {frame.index.min().date()} -> {frame.index.max().date()}")
    print(f"train: <= {train_end.date()} | holdout: >= {holdout_start.date()}")
    print(f"configs: {len(configs)} | trials for DSR: {trials} | cost: {args.cost_bps} bps/side")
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
    print(f"\n-> {out_dir / f'{prefix}_summary.csv'}")
    print(f"-> {out_dir / f'{prefix}_walkforward.csv'}")
    print(f"-> {out_dir / 'onchain_features.csv'}")


if __name__ == "__main__":
    main()

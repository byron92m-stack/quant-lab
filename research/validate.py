import argparse
import math
from itertools import combinations
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

from common import (
    apply_costs_log,
    find_ohlcv,
    load_ohlcv,
    log_returns,
    rsi,
    stateful_exposure,
)

ANN = math.sqrt(365)
EULER = 0.5772156649015329
ND = NormalDist()


def sma_exposure(close, window):
    return (
        (close > close.rolling(window).mean()).astype(float).shift(1).fillna(0.0)
    )


def momentum_exposure(close, window):
    return (
        (close.pct_change(window) > 0).astype(float).shift(1).fillna(0.0)
    )


def donchian_exposure(close, high, low, window):
    upper = high.rolling(window).max().shift(1)
    lower = low.rolling(window).min().shift(1)
    return stateful_exposure(close > upper, close < lower).shift(1).fillna(0.0)


def rsi_exposure(close, lower, upper):
    values = rsi(close, 14)
    return stateful_exposure(values < lower, values > upper).shift(1).fillna(0.0)


def voltarget_exposure(ret, window, target):
    vol = ret.rolling(window).std() * ANN
    return (target / vol.replace(0, np.nan)).clip(upper=1.0).shift(1).fillna(0.0)


def family(df):
    close = df["close"]
    high = df["high"]
    low = df["low"]
    ret = log_returns(close)
    configs = []

    for window in (50, 100, 150, 200):
        configs.append((f"SMA{window}", "sma", window, sma_exposure(close, window)))

    for window in (30, 60, 90, 180):
        configs.append(
            (f"MOM{window}", "momentum", window, momentum_exposure(close, window))
        )

    for window in (20, 50, 100):
        configs.append(
            (
                f"DONCH{window}",
                "donchian",
                window,
                donchian_exposure(close, high, low, window),
            )
        )

    for lower, upper in ((30, 55), (25, 50), (35, 60)):
        configs.append(
            (
                f"RSI{lower}_{upper}",
                "rsi",
                f"{lower}/{upper}",
                rsi_exposure(close, lower, upper),
            )
        )

    for window, target in ((20, 0.20), (30, 0.20), (60, 0.20), (30, 0.30)):
        configs.append(
            (
                f"VT{window}_{int(target * 100)}",
                "voltarget",
                f"{window}/{int(target * 100)}%",
                voltarget_exposure(ret, window, target),
            )
        )

    sma50 = sma_exposure(close, 50)
    donch20 = donchian_exposure(close, high, low, 20)
    vt20 = voltarget_exposure(ret, 30, 0.20)
    configs.append(
        ("SMA50_VT20", "combo", "sma50/vt20", (sma50 * vt20).fillna(0.0))
    )
    configs.append(
        ("DONCH20_VT20", "combo", "donch20/vt20", (donch20 * vt20).fillna(0.0))
    )
    vt15 = voltarget_exposure(ret, 30, 0.15)
    vt10 = voltarget_exposure(ret, 30, 0.10)
    configs.append(
        ("SMA50_VT15", "combo", "sma50/vt15", (sma50 * vt15).fillna(0.0))
    )
    configs.append(
        ("SMA50_VT10", "combo", "sma50/vt10", (sma50 * vt10).fillna(0.0))
    )

    return ret, configs


def matrix(ret, configs, cost_bps):
    return [
        apply_costs_log(exposure, ret, cost_bps).to_numpy(dtype=float)
        for _, _, _, exposure in configs
    ]


def sharpe_from(n, total, total_sq):
    if n <= 1:
        return 0.0
    mean = total / n
    variance = (total_sq - n * mean * mean) / (n - 1)
    return mean / math.sqrt(variance) if variance > 0 else 0.0


def sharpe_pd(returns):
    sd = np.std(returns, ddof=1)
    return float(np.mean(returns) / sd) if sd > 0 else 0.0


def sharpe_ann(returns):
    return sharpe_pd(returns) * ANN


def max_drawdown(returns):
    equity = np.exp(np.cumsum(returns))
    peak = np.maximum.accumulate(equity)
    return float(np.min(equity / peak - 1.0))


def deflated_sharpe(returns, sharpe_variance, trials):
    n = len(returns)
    mean = float(np.mean(returns))
    sd = float(np.std(returns, ddof=1))
    sharpe = mean / sd if sd > 0 else 0.0
    m2 = float(np.mean((returns - mean) ** 2))
    m3 = float(np.mean((returns - mean) ** 3))
    m4 = float(np.mean((returns - mean) ** 4))
    skew = m3 / m2 ** 1.5 if m2 > 0 else 0.0
    kurtosis = m4 / m2 ** 2 if m2 > 0 else 3.0

    if trials < 2 or sharpe_variance <= 0:
        return float(ND.cdf(sharpe * math.sqrt(max(n - 1, 1)))), 0.0, sharpe

    sr0 = math.sqrt(sharpe_variance) * (
        (1 - EULER) * ND.inv_cdf(1 - 1.0 / trials)
        + EULER * ND.inv_cdf(1 - 1.0 / (trials * math.e))
    )
    variance_term = 1 - skew * sharpe + (kurtosis - 1) / 4 * sharpe ** 2
    if variance_term <= 0:
        variance_term = 1e-12
    z = (sharpe - sr0) * math.sqrt(n - 1) / math.sqrt(variance_term)
    return float(ND.cdf(z)), sr0, sharpe


def cscv_pbo(sample, splits):
    trials, length = sample.shape
    edges = [round(k * length / splits) for k in range(splits + 1)]
    blocks = np.zeros((trials, splits, 3))

    for trial in range(trials):
        for block in range(splits):
            segment = sample[trial, edges[block]:edges[block + 1]]
            blocks[trial, block] = (
                len(segment),
                segment.sum(),
                (segment ** 2).sum(),
            )

    totals = blocks.sum(axis=1)
    half = splits // 2
    overfit = 0
    combinations_count = 0

    for selected in combinations(range(splits), half):
        oos_sharpe = np.zeros(trials)
        is_sharpe = np.zeros(trials)

        for trial in range(trials):
            oos_n = sum(blocks[trial, block, 0] for block in selected)
            oos_s = sum(blocks[trial, block, 1] for block in selected)
            oos_ss = sum(blocks[trial, block, 2] for block in selected)
            is_n = totals[trial, 0] - oos_n
            is_s = totals[trial, 1] - oos_s
            is_ss = totals[trial, 2] - oos_ss
            is_sharpe[trial] = sharpe_from(is_n, is_s, is_ss)
            oos_sharpe[trial] = sharpe_from(oos_n, oos_s, oos_ss)

        best = int(np.argmax(is_sharpe))
        rank = int(np.sum(oos_sharpe < oos_sharpe[best]))
        probability = (rank + 1) / (trials + 1)
        probability = min(max(probability, 1e-9), 1 - 1e-9)
        if math.log(probability / (1 - probability)) <= 0:
            overfit += 1
        combinations_count += 1

    return overfit / combinations_count, combinations_count


def walk_forward(sample, names, dates, folds):
    length = sample.shape[1]
    edges = [round(k * length / folds) for k in range(folds + 1)]
    rows = []

    for fold in range(1, folds):
        start, end = edges[fold], edges[fold + 1]
        if start <= 0 or end <= start:
            continue
        best = max(range(sample.shape[0]), key=lambda k: sharpe_pd(sample[k, :start]))
        rows.append(
            {
                "fold": fold,
                "is_end": str(dates.iloc[start - 1].date()),
                "oos_start": str(dates.iloc[start].date()),
                "oos_end": str(dates.iloc[end - 1].date()),
                "selected": names[best],
                "is_sharpe": sharpe_ann(sample[best, :start]),
                "oos_sharpe": sharpe_ann(sample[best, start:end]),
            }
        )
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="user_data/data/binance")
    parser.add_argument("--pair", default="BTC_USDT")
    parser.add_argument("--timeframe", default="1d")
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--splits", type=int, default=8)
    parser.add_argument("--out-dir", default="research/out")
    args = parser.parse_args()

    if args.splits % 2:
        parser.error("--splits must be even")

    path = find_ohlcv(args.data_dir, args.pair, args.timeframe)
    df = load_ohlcv(path)
    ret, configs = family(df)
    names = [config[0] for config in configs]
    sample = np.vstack(matrix(ret, configs, args.cost_bps))

    sharpe_variance = float(np.var([sharpe_pd(row) for row in sample], ddof=1))
    pbo, combinations_count = cscv_pbo(sample, args.splits)
    hurdle = ND.inv_cdf(1 - 0.05 / (2 * len(configs)))
    length = sample.shape[1]
    holdout_start = int(length * 0.8)

    rows = []
    for index, (name, family_name, parameter, _) in enumerate(configs):
        returns = sample[index]
        dsr, _, _ = deflated_sharpe(returns, sharpe_variance, len(configs))
        sd = float(np.std(returns, ddof=1))
        t_stat = float(np.mean(returns) / (sd / math.sqrt(len(returns)))) if sd > 0 else 0.0
        verdict = (
            "ok"
            if dsr >= 0.95 and t_stat > hurdle
            else ("weak" if dsr >= 0.5 else "reject")
        )
        rows.append(
            {
                "strategy": name,
                "family": family_name,
                "param": str(parameter),
                "net_sharpe": sharpe_ann(returns),
                "ann_log": float(np.mean(returns) * 365),
                "max_dd": max_drawdown(returns),
                "t_stat": t_stat,
                "t_hurdle": hurdle,
                "dsr": dsr,
                "oos_last": sharpe_ann(returns[holdout_start:]),
                "pbo": pbo,
                "verdict": verdict,
            }
        )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = pd.DataFrame(rows).sort_values("net_sharpe", ascending=False)
    summary.to_csv(out_dir / "validation_summary.csv", index=False)

    walk = pd.DataFrame(walk_forward(sample, names, df["date"], args.folds))
    walk.to_csv(out_dir / "validation_walkforward.csv", index=False)

    print(f"data: {path}")
    print(f"days: {len(df)} {df['date'].iloc[0].date()} -> {df['date'].iloc[-1].date()}")
    print(
        f"configs: {len(configs)} | cost: {args.cost_bps} bps/side | "
        f"PBO: {pbo:.3f} ({combinations_count} combos) | t-hurdle: {hurdle:.2f}"
    )
    print(summary.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print()
    print(walk.to_string(index=False, float_format=lambda value: f"{value:.3f}"))
    print(f"-> {out_dir / 'validation_summary.csv'}")
    print(f"-> {out_dir / 'validation_walkforward.csv'}")


if __name__ == "__main__":
    main()
